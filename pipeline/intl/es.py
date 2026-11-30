"""Spain: official tap-water test results per distribution network and municipality.

Usage:  uv run python -m pipeline.intl.es [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: Ministerio de Sanidad, SINAC (Sistema de Información Nacional de Agua
de Consumo), "Información al ciudadano": one ZIP per data year holding
Microsoft Access databases with every analysis result reported to SINAC, per
distribution network. Reuse is allowed by the ministry's legal notice, citing
the source and the date of the last update (docs/intl/es.md). Municipality
codes and outlines come from IGN's INSPIRE administrative units (CC BY 4.0).
Postcode search uses CartoCiudad's postcode -> municipality pairs and address
counts (IGN/CNIG, CC BY 4.0).

The Access files are read with access-parser (pure Python, run through
`uv run --with access-parser`; mdbtools is not installed) by es_access.py into
gzipped CSVs next to the ZIPs. The 1-2 GB .accdb files are extracted one at a
time and deleted after the dump.
"""
from __future__ import annotations

import csv
import datetime as dt
import email.utils
import gzip
import json
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, write
from ..fetch import UA, snapshot

CC = "es"
RAW_ES = RAW / "intl" / CC
IGN_DIR = RAW_ES / "ign"
DB_ES = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_ES = OUT / "intl" / CC

PUB_PAGE = ("https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/"
            "aguasConsumoHumano/publicaciones/home.htm")
ZIP_URL = ("https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/"
           "aguasConsumoHumano/publicaciones/docs/INFORMACION_CIUDADANO_{year}.zip")
LEGAL = "https://www.sanidad.gob.es/avisoLegal/home.htm"
SINAC_CITIZEN = "https://sinac.sanidad.gob.es/CiudadanoWeb/ciudadano/informacionAbastecimientoActionEntrada.do"
RD_3_2023 = "https://www.boe.es/buscar/act.php?id=BOE-A-2023-628"
IGN_WFS = ("https://www.ign.es/wfs-inspire/unidades-administrativas?service=WFS&version=2.0.0"
           "&request=GetFeature&typeNames=au:AdministrativeUnit&count={count}&startIndex={start}"
           "&outputFormat=application/geo%2Bjson&srsName=http://www.opengis.net/def/crs/EPSG/0/4326")
IGN_PAGE = "https://www.idee.es/csw-inspire-idee/srv/spa/catalog.search#/metadata/spaignLLM"
IGN_PAGE_SIZE = 500
# CartoCiudad (IGN/CNIG, CC BY 4.0): postcode -> municipality pairs from the INSPIRE
# addresses WFS, and address counts per pair from the OGC API (postcode search only).
CC_DIR = RAW_ES / "cartociudad"
CC_WFS = ("https://www.cartociudad.es/wfs-inspire/direcciones?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
          "&typeNames={type}&count={count}&startIndex={start}")
CC_API = "https://api-features.idee.es/collections/address/items"
CC_PAGE = "https://www.cartociudad.es/web/portal/directorio-de-servicios/descarga"
CC_FAQ = "https://www.cartociudad.es/web/portal/faq"
CC_PAGE_SIZE = 5000
CC_THREADS = 4
CC_ZERO_ROUNDS = 12
NS = {"wfs": "http://www.opengis.net/wfs/2.0", "gml": "http://www.opengis.net/gml/3.2",
      "ad": "http://inspire.ec.europa.eu/schemas/ad/4.0", "gn": "http://inspire.ec.europa.eu/schemas/gn/4.0",
      "xlink": "http://www.w3.org/1999/xlink"}

YEARS = 2                    # the latest data year and the one before it
PRERENDER_MUNI = 700         # municipalities with the most networks/samples
PRERENDER_NET = 700          # networks with the most samples
MAX_FAILED = 60              # failed results listed per network page
SIMPLIFY = 0.002             # degrees (~150-200 m) for the map outlines


# ---------------------------------------------------------------- fetch

def _download(url: str, dest: Path, force: bool) -> bool:
    """Download with resume and a length check (the ministry's server drops long
    transfers). Returns False when the URL does not exist."""
    meta = dest.with_suffix(dest.suffix + ".meta.json")
    if dest.exists() and meta.exists() and not force:
        print(f"[skip] {dest.relative_to(RAW)} already present")
        return True
    head = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(head, timeout=60) as r:
            size = int(r.headers["Content-Length"])
            modified = r.headers.get("Last-Modified")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise
    print(f"[get ] {url} ({size / 1e6:.0f} MB)")
    tmp = dest.with_suffix(dest.suffix + ".part")
    if force:
        tmp.unlink(missing_ok=True)
    for _ in range(8):
        have = tmp.stat().st_size if tmp.exists() else 0
        if have >= size:
            break
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Range": f"bytes={have}-"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "ab") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
        except OSError as e:
            print(f"  [retry] {e}")
    if tmp.stat().st_size != size:
        sys.exit(f"{url}: got {tmp.stat().st_size} of {size} bytes")
    tmp.replace(dest)
    when = email.utils.parsedate_to_datetime(modified).date() if modified else dt.date.today()
    meta.write_text(json.dumps({"url": url, "vintage": when.isoformat(), "fetched": dt.date.today().isoformat()}))
    snapshot(f"intl-{CC}", dest, when.isoformat())
    return True


def _years_on_disk() -> list[int]:
    return sorted(int(p.stem.rsplit("_", 1)[1]) for p in RAW_ES.glob("INFORMACION_CIUDADANO_[0-9][0-9][0-9][0-9].zip"))


def fetch(refresh: bool = False) -> None:
    RAW_ES.mkdir(parents=True, exist_ok=True)
    # The newest file appears about a year after the data year (2024 data: January 2026).
    years = []
    for y in range(dt.date.today().year, dt.date.today().year - 5, -1):
        if _download(ZIP_URL.format(year=y), RAW_ES / f"INFORMACION_CIUDADANO_{y}.zip", refresh):
            years.append(y)
        if len(years) == YEARS:
            break
    for p in RAW_ES.glob("INFORMACION_CIUDADANO_*.zip"):
        if int(p.stem.rsplit("_", 1)[1]) < min(years):
            print(f"[drop] {p.name} (outside the window)")
            p.unlink()
    for y in years:
        _dump(y, refresh)
    _fetch_ign(refresh)
    _fetch_cartociudad(refresh)


def _dump(year: int, refresh: bool) -> None:
    """Access tables -> red-<year>-<n>.csv.gz, redone when the ZIP is newer."""
    z = RAW_ES / f"INFORMACION_CIUDADANO_{year}.zip"
    done = sorted(RAW_ES.glob(f"red-{year}-*.csv.gz"))
    if done and not refresh and all(p.stat().st_mtime >= z.stat().st_mtime for p in done):
        print(f"[skip] {year}: {len(done)} CSV dump(s) present")
        return
    for p in done:
        p.unlink()
    tmp = RAW_ES / "_extract"
    with zipfile.ZipFile(z) as zf:
        names = sorted(n for n in zf.namelist() if n.lower().endswith((".accdb", ".mdb")))
        for i, n in enumerate(names, 1):
            shutil.rmtree(tmp, ignore_errors=True)
            tmp.mkdir()
            src = Path(zf.extract(n, tmp))
            dest = RAW_ES / f"red-{year}-{i}.csv.gz"
            print(f"[dump] {n} -> {dest.name}", flush=True)
            subprocess.run(["uv", "run", "--with", "access-parser", "python", "-m", "pipeline.intl.es_access",
                            str(src), str(dest)], cwd=ROOT, check=True)
            shutil.rmtree(tmp)


def _fetch_ign(refresh: bool) -> None:
    """IGN administrative units (country, communities, provinces, municipalities), paged."""
    IGN_DIR.mkdir(parents=True, exist_ok=True)
    if refresh:
        for p in IGN_DIR.glob("au-*.geojson.gz"):
            p.unlink()
    start = 0
    while True:
        dest = IGN_DIR / f"au-{start:05d}.geojson.gz"
        if not dest.exists():
            print(f"[get ] IGN units from {start}")
            req = urllib.request.Request(IGN_WFS.format(count=IGN_PAGE_SIZE, start=start), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=600) as r:
                data = r.read()
            n = len(json.loads(data)["features"])
            if n == 0:
                break
            with gzip.open(dest.with_suffix(".part"), "wb", compresslevel=3) as f:
                f.write(data)
            dest.with_suffix(".part").replace(dest)
        else:
            with gzip.open(dest) as f:
                n = len(json.load(f)["features"])
        if n < IGN_PAGE_SIZE:
            break
        start += IGN_PAGE_SIZE
    meta = IGN_DIR / "meta.json"
    if refresh or not meta.exists():
        meta.write_text(json.dumps({"url": IGN_WFS.split("?")[0], "fetched": dt.date.today().isoformat()}))


def _wfs_pages(type_name: str):
    """Every member of a CartoCiudad WFS feature type, paged."""
    start = 0
    while True:
        print(f"[get ] CartoCiudad {type_name} from {start}", flush=True)
        req = urllib.request.Request(CC_WFS.format(type=type_name, count=CC_PAGE_SIZE, start=start),
                                     headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=600) as r:
            root = ET.fromstring(r.read())
        members = [m[0] for m in root.iter(f"{{{NS['wfs']}}}member")]
        yield from members
        if len(members) < CC_PAGE_SIZE:
            return
        start += CC_PAGE_SIZE


def _api_count(postcode: str, muni_name: str) -> int:
    """Address points with this postcode in this municipality. The API reads "+"
    literally (spaces must be %20). It also sometimes answers 0 (and no features)
    for a pair it counts correctly minutes later; _fetch_cartociudad asks zeros
    again in later rounds."""
    q = urllib.parse.urlencode({"f": "json", "limit": 1, "skipGeometry": "true",
                                "component_PostalDescriptor": postcode, "component_AdminUnitName_4": muni_name},
                               quote_via=urllib.parse.quote)
    for attempt in range(6):
        try:
            req = urllib.request.Request(f"{CC_API}?{q}", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return int(json.load(r)["numberMatched"])
        except (OSError, ValueError, KeyError) as e:
            if attempt == 5:
                raise
            print(f"  [retry] {postcode} {muni_name}: {e}")
            time.sleep(5 * (attempt + 1))
    raise AssertionError


def _fetch_cartociudad(refresh: bool) -> None:
    """Postcode search: CartoCiudad's postcode -> municipality pairs (WFS ad:PostalDescriptor),
    the municipality names it uses (ad:AdminUnitName), and, for postcodes that span more than
    one municipality, the number of address points per pair (OGC API, one count per pair)."""
    CC_DIR.mkdir(parents=True, exist_ok=True)
    pairs_f, names_f, counts_f, meta_f = (CC_DIR / f for f in
                                          ("postal_descriptor.csv", "muni_name.csv", "address_count.csv", "meta.json"))
    if refresh:
        for p in (pairs_f, names_f, counts_f, meta_f):
            p.unlink(missing_ok=True)
    if meta_f.exists():
        print(f"[skip] {CC_DIR.relative_to(RAW)} already present")
        return
    if not pairs_f.exists():
        out = []
        for m in _wfs_pages("ad:PostalDescriptor"):
            muni = [h for s in m.iter(f"{{{NS['ad']}}}situatedWithin")
                    if "_MUN_" in (h := s.get(f"{{{NS['xlink']}}}href", ""))]
            begin = m.findtext(f"{{{NS['ad']}}}beginLifespanVersion") or ""
            out.append((m.findtext(f"{{{NS['ad']}}}postCode"),
                        muni[0].rsplit("_MUN_", 1)[1][:11] if muni else "", begin[:10]))
        _write_csv(pairs_f, ("postcode", "muni_id", "begin"), out)
    if not names_f.exists():
        out = []
        for m in _wfs_pages("ad:AdminUnitName"):
            gid = m.get(f"{{{NS['gml']}}}id", "")
            if gid.startswith("AD_ADMINUNITNAME_MUN_"):
                out.append((gid.rsplit("_", 1)[1], m.findtext(f".//{{{NS['gn']}}}text")))
        _write_csv(names_f, ("muni_id", "name"), out)
    with open(pairs_f, newline="") as f:
        pairs = list(csv.DictReader(f))
    with open(names_f, newline="") as f:
        names = {r["muni_id"]: r["name"] for r in csv.DictReader(f)}
    by_pc: dict[str, set] = defaultdict(set)
    for r in pairs:
        by_pc[r["postcode"]].add(r["muni_id"])
    todo = sorted((pc, m) for pc, ms in by_pc.items() if len(ms) > 1 for m in ms if m in names)
    done = set()
    if counts_f.exists():
        with open(counts_f, newline="") as f:
            done = {(r["postcode"], r["muni_id"]) for r in csv.DictReader(f)}
    else:
        counts_f.write_text("postcode,muni_id,n\n")
    todo = [t for t in todo if t not in done]
    print(f"[get ] CartoCiudad address counts: {len(todo):,} postcode x municipality pairs to go", flush=True)
    with open(counts_f, "a", newline="") as f, ThreadPoolExecutor(CC_THREADS) as pool:
        w = csv.writer(f, lineterminator="\n")
        futures = {pool.submit(_api_count, pc, names[m]): (pc, m) for pc, m in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            w.writerow((*futures[fut], fut.result()))
            if i % 500 == 0:
                f.flush()
                print(f"  {i:,} / {len(todo):,}", flush=True)
    # A 0 is only kept if the API says 0 in every one of CC_ZERO_ROUNDS later rounds.
    with open(counts_f, newline="") as f:
        counts = list(csv.DictReader(f))
    for rnd in range(CC_ZERO_ROUNDS):
        zeros = [r for r in counts if r["n"] == "0"]
        if not zeros:
            break
        time.sleep(60)
        for r in zeros:
            if (n := _api_count(r["postcode"], names[r["muni_id"]])) > 0:
                r["n"] = str(n)
        print(f"  zero-count round {rnd + 1}: {len(zeros)} asked, "
              f"{sum(r['n'] == '0' for r in counts)} still 0", flush=True)
        _write_csv(counts_f, ("postcode", "muni_id", "n"), [(r["postcode"], r["muni_id"], r["n"]) for r in counts])
    vintage = max(r["begin"] for r in pairs) or dt.date.today().isoformat()
    for p in (pairs_f, names_f, counts_f):
        snapshot(f"intl-{CC}-cartociudad", p, vintage)
    meta_f.write_text(json.dumps({"url": CC_PAGE, "vintage": vintage, "fetched": dt.date.today().isoformat()}))


def _write_csv(path: Path, header: tuple, data: list) -> None:
    tmp = path.with_suffix(".part")
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(data)
    tmp.replace(path)
    print(f"  {path.name}: {len(data):,} rows")


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_ES.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_ES), read_only=read_only)
    con.execute("INSTALL spatial; LOAD spatial;")
    return con


def build() -> None:
    years = _years_on_disk()[-YEARS:]
    files = [str(p) for y in years for p in sorted(RAW_ES.glob(f"red-{y}-*.csv.gz"))]
    pages = sorted(IGN_DIR.glob("au-*.geojson.gz"))
    if not files or not pages or not (CC_DIR / "meta.json").exists():
        sys.exit("no raw files: run the fetch step first")
    DB_ES.unlink(missing_ok=True)
    con = connect()
    con.execute("SET preserve_insertion_order = false")
    # ST_Read does not glob: one IGN page at a time.
    con.execute("CREATE TABLE ign_unit (code VARCHAR, level VARCHAR, names VARCHAR[], geom GEOMETRY)")
    for p in pages:
        con.execute(f"""
            INSERT INTO ign_unit
            SELECT nationalCode, nationalLevelName->>'LocalisedCharacterString',
                   CASE WHEN json_type(name->'GeographicalName') = 'ARRAY'
                        THEN CAST(json_extract_string(name, '$.GeographicalName[*].spelling.SpellingOfName.text') AS VARCHAR[])
                        ELSE [name->'GeographicalName'->'spelling'->'SpellingOfName'->>'text'] END,
                   ST_SimplifyPreserveTopology(geom, {SIMPLIFY})
            FROM ST_Read('/vsigzip/{p}')""")
    zips = {y: json.loads((RAW_ES / f"INFORMACION_CIUDADANO_{y}.zip.meta.json").read_text()) for y in years}
    run(con, "intl/es/01_load", files=files, first_year=years[0], last_year=years[-1])
    run(con, "intl/es/02_places")
    run(con, "intl/es/03_results", built=dt.date.today().isoformat(),
        first_year=years[0], last_year=years[-1], vintage=zips[years[-1]]["vintage"])
    run(con, "intl/es/04_network_summary")
    run(con, "intl/es/05_muni_summary")
    run(con, "intl/es/06_postcodes", pairs=CC_DIR / "postal_descriptor.csv", counts=CC_DIR / "address_count.csv")
    # Staging: everything published is in the derived tables, and the CSV dumps
    # stay on disk for ad-hoc work.
    for tbl in ("raw", "result_place"):
        con.execute(f"DROP TABLE {tbl}")
    con.execute("CHECKPOINT")
    con.close()
    small = DB_ES.with_suffix(".tmp.duckdb")
    small.unlink(missing_ok=True)
    con = duckdb.connect()
    con.execute(f"ATTACH '{DB_ES}' AS a (READ_ONLY); ATTACH '{small}' AS b; COPY FROM DATABASE a TO b;")
    con.close()
    small.replace(DB_ES)


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("network id is unique", "SELECT count(*) - count(DISTINCT id) FROM network_summary", 0, 0),
    ("municipality code is unique", "SELECT count(*) - count(DISTINCT code) FROM muni_summary", 0, 0),
    ("network key (province, name) is unique", "SELECT count(*) - count(DISTINCT (prov, name)) FROM network", 0, 0),
    ("networks sampled in the latest year", "SELECT count(*) FROM network_summary WHERE current", 14000, 20000),
    ("municipalities in IGN's list", "SELECT count(*) FROM muni_summary", 8100, 8300),
    ("municipalities with a current network", "SELECT count(*) FROM muni_summary WHERE n_networks > 0", 6500, 8200),
    ("networks whose municipality has no INE code", "SELECT count(*) FROM network WHERE muni IS NULL", 0, 20),
    ("networks whose province has no code", "SELECT count(*) FROM network WHERE prov IS NULL", 0, 0),
    ("samples in the window (thousands)", "SELECT count(*) / 1e3 FROM sample", 300, INF),
    ("results in the window (millions)", "SELECT count(*) / 1e6 FROM result", 5, INF),
    ("health-based results compared with a limit (millions)",
     "SELECT count(*) / 1e6 FROM result WHERE compared AND kind = 'health'", 1.5, INF),
    ("data_through is the end of the latest data year",
     "SELECT date_diff('day', data_through, make_date(last_year, 12, 31)) FROM meta_window", 0, 10),
    ("status is one of act / watch / ok / unknown",
     "SELECT count(*) FROM network_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every network with an unresolved health failure is act",
     "SELECT count(*) FROM network_summary WHERE n_open > 0 AND status <> 'act'", 0, 0),
    ("act networks (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM network_summary WHERE current", 1, 20),
    ("ok networks (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM network_summary WHERE current", 40, 95),
    ("unknown networks (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM network_summary WHERE current", 0, 10),
    ("every limit in the parameter table is set", "SELECT count(*) FROM param WHERE lim IS NULL", 0, 0),
    # A new or renamed parameter in the ministry's files would show up here.
    ("results of parameters not in the limit table, other than the known ones", """
        SELECT count(*) FROM result WHERE kind IS NULL AND param NOT IN (
          'Color', 'Olor', 'Sabor', 'Calcio', 'Magnesio', 'Dureza Total (CaCO3)', 'Potasio', 'Indice de Langelier',
          'Actividad a total', 'Actividad b resto', 'Di estimada', 'Tritio', 'Radon',
          'Dosis Indicativa (Suma radionucleidos) DI')""", 0, 0),
    # Known places
    ("Madrid has its district networks", "SELECT n_networks FROM muni_summary WHERE code = '28079'", 15, 40),
    ("Barcelona's networks are run by Aigües de Barcelona",
     "SELECT count(*) FROM network_summary WHERE muni = '08019' AND operator ILIKE '%AIG%ES DE BARCELONA%'", 1, 20),
    ("Sevilla is EMASESA", "SELECT count(*) FROM network_summary WHERE muni = '41091' AND operator ILIKE '%EMASESA%'", 1, 10),
    ("networks with a lead result", "SELECT count(*) FROM network_card WHERE grp = 'lead'", 9000, INF),
    ("networks with a PFAS result", "SELECT count(*) FROM network_card WHERE grp = 'pfas'", 5000, INF),
    ("median nitrate is plausible (mg/L)", "SELECT median(value) FROM network_card WHERE grp = 'nitrate'", 1, 25),
    ("no result dated after data_through", "SELECT count(*) FROM sample WHERE date > (SELECT data_through FROM meta_window)", 0, 0),
    # Postcode search (06_postcodes.sql)
    ("postcodes with a municipality page", "SELECT count(DISTINCT postcode) FROM postcode", 10000, 12000),
    ("postcode -> municipality pairs", "SELECT count(*) FROM postcode", 14000, 17000),
    ("postcode pair is unique", "SELECT count(*) - count(DISTINCT (postcode, code)) FROM postcode", 0, 0),
    ("postcodes are five digits", "SELECT count(*) FROM postcode WHERE NOT regexp_full_match(postcode, '\\d{5}')", 0, 0),
    ("CartoCiudad postcodes with a municipality page (%)", """
        SELECT 100.0 * count(DISTINCT p.postcode) / count(DISTINCT r.postcode)
        FROM postcode_raw r LEFT JOIN postcode p USING (postcode)""", 99.5, 100),
    ("multi-municipality pairs with an address count (%)", """
        SELECT 100.0 * count(n) / count(*) FROM postcode
        WHERE postcode IN (SELECT postcode FROM postcode GROUP BY 1 HAVING count(*) > 1)""", 98, 100),
    ("address counts of 0 (API flakiness left over, %)",
     "SELECT 100.0 * count(*) FILTER (n = 0) / count(*) FROM postcode_count", 0, 3),
    ("28400 lists Collado Villalba before Galapagar", """
        SELECT count(*) FROM postcode WHERE postcode = '28400'
        AND ((code = '28047' AND rank = 1) OR (code = '28061' AND rank = 2))""", 2, 2),
    ("28013 leads to Madrid", "SELECT count(*) FROM postcode WHERE postcode = '28013' AND code = '28079' AND rank = 1", 1, 1),
    ("08001 leads to Barcelona", "SELECT count(*) FROM postcode WHERE postcode = '08001' AND code = '08019' AND rank = 1", 1, 1),
    ("41001 leads to Sevilla", "SELECT count(*) FROM postcode WHERE postcode = '41001' AND code = '41091' AND rank = 1", 1, 1),
    ("03001 leads to Alicante", "SELECT count(*) FROM postcode WHERE postcode = '03001' AND code = '03014' AND rank = 1", 1, 1),
    ("35001 leads to Las Palmas de Gran Canaria", "SELECT count(*) FROM postcode WHERE postcode = '35001' AND code = '35016' AND rank = 1", 1, 1),
]


def check() -> bool:
    con = connect(read_only=True)
    failed = 0
    for name, sql, lo, hi in CHECKS:
        try:
            v = con.execute(sql).fetchone()[0]
        except duckdb.Error as e:
            v, ok = f"error: {e}", False
        else:
            ok = v is not None and lo <= v <= hi
        failed += not ok
        print(f"  {'ok ' if ok else 'FAIL'} {name}: {v if not isinstance(v, float) else round(v, 3)}"
              + ("" if ok else f"  (expected {lo}..{hi})"))
    for r in rows(con, "SELECT status, count(*) n FROM network_summary WHERE current GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

def export_map(con) -> None:
    """map.geojson (or map.pmtiles, layer 'map', when large): municipality outlines with
    the most serious status among their current networks."""
    for f in ("map.geojson", "map.pmtiles"):
        (OUT_ES / f).unlink(missing_ok=True)
    feats = []
    for r in rows(con, """SELECT code, name, prov_name, worst, n_networks, n_act,
                                 ST_AsGeoJSON(ST_ReducePrecision(geom, 0.0001)) AS g
                          FROM muni_summary JOIN muni_ref USING (code, name, prov) ORDER BY code"""):
        props = clean({"id": r["code"], "name": r["name"], "status": r["worst"], "href": f"/es/municipio/{r['code']}",
                       "sub": r["prov_name"], "zones": r["n_networks"], "zones_act": r["n_act"]})
        feats.append({"type": "Feature", "properties": props, "geometry": json.loads(r["g"])})
    gj = OUT_ES / "map.geojson"
    write(gj, {"type": "FeatureCollection", "features": feats})
    size = gj.stat().st_size
    if size <= 3_000_000:
        print(f"  map: map.geojson, {len(feats):,} municipalities, {size / 1e6:.1f} MB")
        return
    dest = OUT_ES / "map.pmtiles"
    con.execute("SET geometry_always_xy = true;")
    con.execute(f"""
        COPY (SELECT * FROM ST_Read('{gj}'))
        TO '{dest}'
        WITH (FORMAT GDAL, DRIVER 'PMTiles', SRS 'EPSG:4326', LAYER_NAME 'map',
              DATASET_CREATION_OPTIONS ('MINZOOM=4', 'MAXZOOM=10', 'NAME=map', 'MAX_SIZE=4000000',
                                        'MAX_FEATURES=1000000', 'SIMPLIFICATION=1'))""")
    gj.unlink()
    print(f"  map: map.pmtiles (GeoJSON would be {size / 1e6:.1f} MB), {len(feats):,} municipalities, "
          f"{dest.stat().st_size / 1e6:.1f} MB")


def export_postcodes(con) -> None:
    """postcodes.json: código postal -> municipality pages, largest share of addresses first
    (docs/INTERNATIONAL.md, "Postcode search")."""
    codes: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT postcode, code, name, share FROM postcode ORDER BY postcode, rank"):
        t = [f"/es/municipio/{r['code']}", r["name"]]
        if r["share"]:
            pct = round(100 * r["share"])
            t.append(f"{pct}% of addresses" if pct >= 1 else "under 1% of addresses")
        codes[r["postcode"]].append(t)
    dest = OUT_ES / "postcodes.json"
    write(dest, {"name": "código postal", "pattern": "^\\d{5}$", "example": "50001",
                 "note": "Postcodes follow streets, not municipal borders: where one covers several municipalities "
                         "they are listed by their share of the postcode's addresses (CartoCiudad). Each municipality "
                         "page lists the distribution networks that serve it.",
                 "codes": codes})
    print(f"  postcodes: {len(codes):,} codes; {dest.stat().st_size / 1e6:.2f} MB")


def export() -> None:
    con = connect(read_only=True)
    w = rows(con, "SELECT * FROM meta_window")[0]
    if OUT_ES.exists():
        shutil.rmtree(OUT_ES)

    cards: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * FROM network_card ORDER BY id, grp_order"):
        r.pop("grp_order")
        cards[r.pop("id")].append(clean(r))
    failed: dict[str, list] = defaultdict(list)
    for r in rows(con, f"""
            SELECT id, date, en AS name, value, unit, lim, lim_alt, unfit, fail AS kind, open, punto AS point, grp
            FROM (SELECT *, row_number() OVER (PARTITION BY id, fail = 'indicator'
                                               ORDER BY date DESC, fail, en) rn FROM failure)
            WHERE rn <= {MAX_FAILED} ORDER BY id, date DESC, fail, en"""):
        failed[r.pop("id")].append(clean(r))
    open_params: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT id, any_value(en) AS name, max(value) AS value, any_value(unit) AS unit,
                                 any_value(coalesce(lim_alt, lim)) AS lim, max(date) AS date, any_value(grp) AS grp
                          FROM open_failure GROUP BY id, param ORDER BY id, date DESC, name"""):
        open_params[r.pop("id")].append(clean(r))
    net_munis: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT nm.id, nm.code, m.name FROM network_muni nm JOIN muni_summary m USING (code)
                          ORDER BY nm.id, m.name"""):
        net_munis[r.pop("id")].append(r)

    nets = rows(con, "SELECT * FROM network_summary")
    for n in nets:
        doc = clean({**{k: v for k, v in n.items() if k != "est_size"},
                     "munis": net_munis.get(n["id"]), "cards": cards.get(n["id"]),
                     "open": open_params.get(n["id"]), "failed": failed.get(n["id"])})
        write(OUT_ES / "red" / f"{n['id']}.json", doc)

    brief = {n["id"]: clean({"id": n["id"], "name": n["name"], "status": n["status"], "current": n["current"],
                             "operator": n["operator"], "last": n["last_sample"]}) for n in nets}
    links: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT nm.code, nm.id FROM network_muni nm JOIN network_summary s USING (id)
                          ORDER BY nm.code, s.current DESC, s.est_size DESC"""):
        links[r["code"]].append(brief[r["id"]])
    munis = rows(con, "SELECT * FROM muni_summary")
    for m in munis:
        write(OUT_ES / "municipio" / f"{m['code']}.json", clean({**m, "networks": links.get(m["code"])}))

    # Search: municipalities, then networks; matched in the browser only.
    search = [clean({"id": m["code"], "name": m["name"], "kind": "municipality", "sub": m["prov_name"]})
              for m in sorted(munis, key=lambda m: -m["n_samples"])]
    search += [clean({"id": n["id"], "name": n["name"], "kind": "network",
                      "sub": ", ".join(dict.fromkeys(p for p in (n["muni_name"], n["prov_name"]) if p))})
               for n in sorted(nets, key=lambda n: (not n["current"], -n["est_size"]))]
    write(OUT_ES / "search.json", search)

    pages = ["/es"]
    pages += [f"/es/municipio/{m['code']}" for m in sorted(munis, key=lambda m: -m["n_samples"])[:PRERENDER_MUNI]]
    pages += [f"/es/red/{n['id']}" for n in sorted((n for n in nets if n["current"]),
                                                    key=lambda n: -n["est_size"])[:PRERENDER_NET]]
    write(OUT_ES / "prerender.json", pages)
    export_map(con)
    export_postcodes(con)

    cur = [n for n in nets if n["current"]]
    status_n = defaultdict(int)
    for n in cur:
        status_n[n["status"]] += 1
    by_ccaa = rows(con, """SELECT ccaa AS name, count(*) networks,
            count(*) FILTER (status = 'act') act, count(*) FILTER (status = 'watch') watch,
            count(*) FILTER (status = 'ok') ok, count(*) FILTER (status = 'unknown') unknown
        FROM network_summary WHERE current GROUP BY ALL ORDER BY name""")
    act_drivers = rows(con, """SELECT en AS name, count(DISTINCT id) AS networks FROM open_failure
                               WHERE id IN (SELECT id FROM network_summary WHERE current)
                               GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 6""")
    counts = rows(con, """SELECT (SELECT count(*) FROM sample) AS samples, (SELECT count(*) FROM result) AS results,
                                 (SELECT count(*) FROM result WHERE compared AND kind = 'health') AS health_results""")[0]
    ign = json.loads((IGN_DIR / "meta.json").read_text())
    cc = json.loads((CC_DIR / "meta.json").read_text())
    years = list(range(w["first_year"], w["last_year"] + 1))
    zips = {y: json.loads((RAW_ES / f"INFORMACION_CIUDADANO_{y}.zip.meta.json").read_text()) for y in years}
    meta = {
        "country": CC, "name": "Spain", "built": w["built"].isoformat(),
        "data_through": w["data_through"].isoformat(), "window_start": w["window_start"].isoformat(),
        "recent_start": w["recent_start"].isoformat(),
        "unit": "distribution network", "units": "distribution networks",
        "status_rule": STATUS_RULE.format(first=w["first_year"], last=w["last_year"]),
        "sources": [
            {"name": "SINAC – Información al ciudadano (datos de calidad del agua de consumo por red de distribución, "
                     + ", ".join(str(y) for y in years) + ")",
             "publisher": "Ministerio de Sanidad (Spain), Sistema de Información Nacional de Agua de Consumo",
             "url": PUB_PAGE,
             "licence": "Reuse permitted with attribution (Ministerio de Sanidad legal notice)",
             "licence_url": LEGAL,
             "attribution": "Fuente: Ministerio de Sanidad – SINAC, Información al ciudadano "
                            + "; ".join(f"{y} (última actualización {zips[y]['vintage']})" for y in years),
             "retrieved": zips[years[-1]]["fetched"], "updated": zips[years[-1]]["vintage"]},
            {"name": "Unidades administrativas – municipios (map only; also used for municipality codes)",
             "publisher": "Instituto Geográfico Nacional (IGN), INSPIRE download service",
             "url": IGN_PAGE, "licence": "CC BY 4.0",
             "licence_url": "https://creativecommons.org/licenses/by/4.0/",
             "attribution": "CC BY 4.0 ign.es",
             "retrieved": ign["fetched"]},
            {"name": "CartoCiudad – códigos postales de las direcciones (postcode search only)",
             "publisher": "Instituto Geográfico Nacional / Centro Nacional de Información Geográfica (CNIG), CartoCiudad",
             "url": CC_PAGE, "licence": "CC BY 4.0",
             "licence_url": "https://creativecommons.org/licenses/by/4.0/",
             "attribution": "CC BY 4.0 scne.es/productos.html#CartoCiudad",
             "retrieved": cc["fetched"], "updated": cc["vintage"]},
        ],
        "counts": {"networks": len(cur), "networks_older": len(nets) - len(cur),
                   "municipalities": len(munis), "municipalities_with_networks": sum(1 for m in munis if m["n_networks"]),
                   "samples": counts["samples"], "results": counts["results"], "health_results": counts["health_results"],
                   **{f"status_{k}": v for k, v in sorted(status_n.items())}},
        "regions": [clean(r) for r in by_ccaa],
        "act_drivers": act_drivers,
    }
    write(OUT_ES / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_ES.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_ES.rglob("*.json")) / 1e6
    print(f"  wrote {n} files ({size:.0f} MB) to {OUT_ES.relative_to(ROOT)}; {len(pages)} pages to pre-render")


STATUS_RULE = (
    "The bottom line rests on the analysis results the operators and health authorities report to SINAC, the "
    "national drinking-water information system, not on legal decisions: the published files carry no verdict "
    "(apta / no apta) and no limits, so Water Atlas compares each result with the values in Real Decreto 3/2023. "
    "For each distribution network we look at every result from {first} and {last}. 'Needs attention' means that, "
    "for at least one health-based parameter (annex I parts A and B, such as E. coli, enterococci, nitrate, lead, "
    "arsenic, pesticides, PFAS or disinfection by-products), the most recent result is above its legal limit, i.e. "
    "it has not yet been followed by a passing result. 'Worth knowing' means a health-based limit was exceeded "
    "earlier and later results passed; boron or selenium was between the general limit and the higher value the "
    "decree allows only in some areas; a watch-list substance was over its reference value; or, in {last}, an "
    "indicator was above the level at which the decree calls water unfit (valor de no aptitud) or coliform "
    "bacteria or coliphages were found. Other indicators (free chlorine, turbidity, iron, sodium …) and chlorate "
    "or chlorite between 0.25 and 0.70 mg/L are listed on each page but do not change the bottom line. "
    "'No concerns on record' means the network had health-based results and none of that happened. 'No recent "
    "tests' means no health-based result in the window. A single result is a test result, not a legal violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== es {step}", flush=True)
        if step == "fetch":
            fetch(refresh)
        elif step == "build":
            build()
        elif step == "check":
            if not check():
                sys.exit("\ncheck failed; nothing was exported.")
        elif step == "export":
            export()
        else:
            sys.exit(f"unknown step {step}")


if __name__ == "__main__":
    main(sys.argv[1:])

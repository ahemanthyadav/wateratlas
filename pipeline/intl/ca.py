"""Canada (Ontario): drinking-water test results and enforcement per drinking-water system.

Usage:  uv run python -m pipeline.intl.ca [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: Ontario Ministry of the Environment, Conservation and Parks, "Drinking Water
Quality and Enforcement" (Ontario Data Catalogue, Open Government Licence – Ontario):
one ZIP per fiscal year (April–March) with every regulated test result (with the
standard and an exceedance flag), adverse water quality incidents (AWQIs, with the
municipality), inspections, orders, convictions and municipal lead control
strategies. The latest three fiscal years are used.

The test results carry no place. Systems are placed in a municipality from the
ministry's own files (inspection ratings, AWQIs and orders name the municipality;
municipal owners are named in the owner field), and municipalities are drawn from
Ontario's lower- and single-tier municipal boundaries (Land Information Ontario,
Open Government Licence – Ontario). Other provinces are not covered.

Postcode search uses Statistics Canada's 2021 census forward sortation area (FSA)
boundaries (Open Government Licence – Canada): each FSA leads to the municipalities it
overlaps, largest share of its land first. Full postal codes are Canada Post's and are
not used.

Raw ZIPs are kept in data/raw/intl/ca/ (with dated hard-linked snapshots); the
workbooks inside are extracted one year at a time, loaded, and deleted.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import sys
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, write
from ..fetch import UA, Source, fetch as fetch_source

CC = "ca"
RAW_CA = RAW / "intl" / CC
DB_CA = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_CA = OUT / "intl" / CC
PACKAGE_API = "https://data.ontario.ca/api/3/action/package_show?id=drinking-water-quality-and-enforcement"
DATASET_PAGE = "https://data.ontario.ca/dataset/drinking-water-quality-and-enforcement"
OGL_ON = "https://www.ontario.ca/page/open-government-licence-ontario"
# Lower- and single-tier municipal boundaries (LIO, OGL–Ontario), simplified by the
# server to ~300 m and rounded to 4 decimals; 'Water' extents are dropped at build.
MUNI_SERVICE = "https://ws.lioservices.lrc.gov.on.ca/arcgis2/rest/services/LIO_OPEN_DATA/LIO_Open03/MapServer/14"
MUNI_URL = (f"{MUNI_SERVICE}/query?where=1%3D1&outFields=MUNID,MUNICIPAL_NAME,MUNICIPAL_NAME_SHORTFORM,"
            "MUNICIPAL_TYPE,MUNICIPAL_AREA_EXTENT_TYPE,UPPER_TIER_MUNICIPALITY,ASSESSMENT_CODE"
            "&outSR=4326&maxAllowableOffset=0.003&geometryPrecision=4&f=geojson")
MUNI_PAGE = "https://geohub.lio.gov.on.ca/datasets/municipal-boundary-lower-and-single-tier"
# 2021 Census forward sortation area boundaries (Statistics Canada, cartographic file,
# Open Government Licence – Canada), Ontario only, simplified like the municipalities.
# Used for postcode search only; full postal codes (Canada Post) are not open data.
FSA_SERVICE = "https://geo.statcan.gc.ca/geo_wa/rest/services/2021/Cartographic_boundary_files/MapServer/14"
FSA_URL = (f"{FSA_SERVICE}/query?where=PRUID%3D%2735%27&outFields=CFSAUID,LANDAREA"
           "&outSR=4326&maxAllowableOffset=0.003&geometryPrecision=4&f=geojson")
FSA_PAGE = "https://open.canada.ca/data/en/dataset/ef70dc3b-1069-4037-9bce-61f47e628a1d"
OGL_CA = "https://open.canada.ca/en/open-government-licence-canada"

YEARS = 3                    # fiscal years in the window
PRERENDER_MAX_SYSTEMS = 800  # all municipal residential systems, then those with the most results
MAX_FAILED = 60              # exceedances listed per system page, newest first
MAX_POSTCODE_TARGETS = 8     # municipalities listed per forward sortation area

# Workbooks used from each yearly ZIP: kind -> file name pattern.
FILES = {
    "test": r"^Test Results \d{4}-\d{2} EN\s*\.xlsx$",
    "awqi": r"^AWQI Data .*\.xlsx$",
    "orders": r"^DWS Orders .*\.xlsx$",
    "convictions": r"^Convictions .*\.xlsx$",
    "inspections": r"^DWS Inspections .*\.xlsx$",
    "mrs": r"^MRS Inspection Rating .*\.xlsx$",
    "lead": r"^Lead\s?Control\s?Strategy .*\.xlsx$",
}
# Column headers -> our names (matched after trimming and folding spaces, case-insensitive).
COLUMNS = {
    "test": {"dws": r"^dws #$", "dws_name": r"^dws name$", "owner": r"^owner legal name$",
             "regulation": r"^regulation$", "category": r"^dws category$", "phu": r"^phu legal name$",
             "sample_date": r"^sample date$", "sample_type": r"^sample type name$",
             "location": r"^sample location$", "param": r"^parameter name$", "result": r"^result$",
             "unit": r"^result units$", "lim": r"^parameter limit$", "exceedance": r"^exceedance",
             "pgroup": r"^parameter group$", "record_id": r"^dwis result record id$", "qualifier": r"^qualifier$"},
    "awqi": {"category": r"^dws category$", "owner": r"^owner legal name$", "dws": r"^dws #$",
             "dws_name": r"^dws name$", "municipality": r"^municipality name$", "phu": r"^phu legal name$",
             "notification": r"^awqi notification", "incident_date": r"^awqi incident date$",
             "resolved_date": r"^awqi date resolved$", "param": r"parameter_name$", "pgroup": r"^parameter group$"},
    "orders": {"dws": r"^dws #$", "municipality": r"^municipality name$", "category": r"^dws category$",
               "dws_name": r"^dws name$", "owner": r"^owner legal name$",
               "operator": r"^operating authority legal name$", "summary": r"^order summary$",
               "order_type": r"^order type$", "status": r"^instrument status$",
               "directors": r"^director'?s order$", "issued": r"^date instrument issued$"},
    "convictions": {"system_name": r"^name of system", "category": r"^category$", "synopsis": r"^synopsis$",
                    "charged": r"^date charges laid", "convicted": r"^conviction date", "fine": r"^fine$"},
    "inspections": {"dws": r"^dws #$", "dws_name": r"^dws name$", "owner": r"^owner legal name$",
                    "operator": r"^operating authority legal name$", "category": r"^dws category$",
                    "insp_type": r"^inspection type$", "closed": r"^date inspection file closed$",
                    "rating": r"^final inspection rating$", "deficiencies": r"^number of confirmed deficienc"},
    "mrs": {"dws": r"^dws #$", "dws_name": r"^drinking water system name$",
            "municipality": r"^municipal location", "rating": r"^inspection rating \(%\) current"},
    "lead": {"municipality": r"^municipality$", "identified": r"^date municipality identified",
             "strategy": r"^lead control strategy$", "cc_status": r"^corrosion control status$",
             "lsl_status": r"^lead service line replacement status$"},
}


# ---------------------------------------------------------------- fetch

def _fy(label: str) -> int | None:
    """'2024-25' / '2024-2025' -> 2024 (the fiscal year starting 1 April 2024)."""
    m = re.match(r"^\s*(20\d\d)\s*[-–]\s*(\d{2,4})\s*$", label)
    return int(m[1]) if m else None


def _api_zips() -> dict[int, str]:
    req = urllib.request.Request(PACKAGE_API, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)["result"]["resources"]
    out = {}
    for x in res:
        y, url = _fy(x.get("name") or ""), x.get("url") or ""
        if y and url.lower().endswith(".zip") and re.search(r"[_-]EN(_new)?\.zip$", url, re.I):
            out[y] = url
    return out


def _zips_on_disk() -> dict[int, Path]:
    out = {}
    for meta in RAW_CA.glob("fy*.zip.meta.json"):
        out[int(meta.name[2:6])] = meta.with_name(meta.name.removesuffix(".meta.json"))
    return dict(sorted(out.items()))


def fetch(refresh: bool = False) -> None:
    RAW_CA.mkdir(parents=True, exist_ok=True)
    try:
        zips = _api_zips()
    except OSError as e:  # offline: reuse what is on disk
        if not _zips_on_disk():
            raise
        print(f"[warn] Ontario Data Catalogue unreachable ({e}); reusing raw files")
        zips = {}
    keep = sorted(zips)[-YEARS:] if zips else list(_zips_on_disk())[-YEARS:]
    for y in keep:
        if y not in zips:
            continue
        name = f"fy{y}-{(y + 1) % 100:02d}-EN.zip"
        meta = RAW_CA / f"{name}.meta.json"
        # A changed URL means the ministry replaced the file (it has re-issued years before).
        changed = meta.exists() and json.loads(meta.read_text()).get("url") != zips[y]
        fetch_source(Source(f"intl-{CC}", zips[y], f"intl/{CC}/{name}"), force=refresh or changed)
    for y, p in _zips_on_disk().items():
        if y < keep[0]:
            print(f"[drop] {p.name} (outside the window)")
            p.unlink(missing_ok=True)
            p.with_name(p.name + ".meta.json").unlink(missing_ok=True)
    fetch_source(Source(f"intl-{CC}", MUNI_URL, f"intl/{CC}/municipalities.geojson"), force=refresh)
    fetch_source(Source(f"intl-{CC}", FSA_URL, f"intl/{CC}/fsa.geojson"), force=refresh)


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_CA.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_CA), read_only=read_only)


def _q(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def _norm(h: str) -> str:
    return re.sub(r"\s+", " ", (h or "").replace("\xa0", " ")).strip().lower()


_SMALL = {"of", "the", "and", "at", "on", "in", "de", "du", "des", "la", "le", "for", "a"}
_KEEP = {"WTP", "WPCP", "DWS", "UV", "II", "III", "IV", "YMCA", "YWCA", "KOA", "RV", "OCWA", "PUC", "LTD", "INC"}


def title(s: str | None) -> str | None:
    """'TOWNSHIP OF ARMOUR' -> 'Township of Armour'; mixed-case text is left alone."""
    if s is None or s != s.upper():
        return s
    def word(w: str, first: bool) -> str:
        if w in _KEEP or re.fullmatch(r"[0-9A-Z]*[0-9][0-9A-Z]*", w):
            return {"LTD": "Ltd", "INC": "Inc"}.get(w, w)
        low = w.lower()
        if not first and low in _SMALL:
            return low
        out = re.sub(r"(^|[-/(.'’])([a-zà-ÿ])", lambda m: m[1] + m[2].upper(), low)
        return re.sub(r"^Mc([a-z])", lambda m: "Mc" + m[1].upper(), out)
    words = re.sub(r"\s+", " ", s.strip()).split(" ")
    return " ".join(word(w, i == 0) for i, w in enumerate(words))


def _titles(con, table: str, key: str, cols: dict[str, str]) -> None:
    """Fill title-cased copies of capitalised name columns (src -> dst)."""
    for dst in cols.values():
        con.execute(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {dst} VARCHAR")
    data = con.execute(f"SELECT {key}, {', '.join(cols)} FROM {table}").fetchall()
    con.execute(f"CREATE TEMP TABLE _t ({key} VARCHAR, {', '.join(f'{d} VARCHAR' for d in cols.values())})")
    con.executemany(f"INSERT INTO _t VALUES ({', '.join('?' * (len(cols) + 1))})",
                    [(r[0], *(title(v) for v in r[1:])) for r in data])
    sets = ", ".join(f"{d} = _t.{d}" for d in cols.values())
    con.execute(f"UPDATE {table} SET {sets} FROM _t WHERE {table}.{key} = _t.{key}; DROP TABLE _t;")


def _load(con, kind: str, path: Path, fy: int) -> int:
    """Append one workbook to the staging table <kind>_raw, columns renamed by header."""
    src = f"read_xlsx({_q(str(path))}, all_varchar = true)"
    cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM {src}").fetchall()]
    sel = []
    for std, pat in COLUMNS[kind].items():
        hit = [c for c in cols if re.search(pat, _norm(c))]
        if not hit:
            raise SystemExit(f"{path.name}: no column for {std!r} (headers: {cols})")
        sel.append(f'nullif(trim(replace("{hit[0]}", chr(160), \' \')), \'\') AS {std}')
    body = f"SELECT {fy} AS fy, {', '.join(sel)} FROM {src}"
    exists = con.execute(f"SELECT count(*) FROM duckdb_tables() WHERE table_name = '{kind}_raw'").fetchone()[0]
    con.execute(f"INSERT INTO {kind}_raw {body}" if exists else f"CREATE TABLE {kind}_raw AS {body}")
    return con.execute(f"SELECT count(*) FROM {kind}_raw WHERE fy = {fy}").fetchone()[0]


def build() -> None:
    zips = dict(list(_zips_on_disk().items())[-YEARS:])
    if len(zips) < YEARS:
        sys.exit("raw files missing: run the fetch step first")
    DB_CA.unlink(missing_ok=True)
    con = connect()
    con.execute("INSTALL excel; LOAD excel; INSTALL spatial; LOAD spatial;")
    con.execute("SET preserve_insertion_order = false")
    tmp = RAW_CA / "_extract"
    for fy, zp in zips.items():
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        with zipfile.ZipFile(zp) as z:
            members = {}
            for n in z.namelist():
                base = n.rsplit("/", 1)[-1]
                for kind, pat in FILES.items():
                    if re.search(pat, base, re.I):
                        members[kind] = n
            missing = set(FILES) - set(members)
            if missing:
                raise SystemExit(f"{zp.name}: no workbook for {sorted(missing)}")
            for kind, n in members.items():
                if kind == "lead" and fy != max(zips):
                    continue  # municipal lead strategies: latest year only
                target = tmp / f"{kind}.xlsx"
                with z.open(n) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                print(f"  {fy}-{(fy + 1) % 100:02d} {kind:<12} {_load(con, kind, target, fy):>8,} rows")
        shutil.rmtree(tmp)
    run(con, "intl/ca/01_prepare", built=dt.date.today().isoformat(), first_fy=min(zips), last_fy=max(zips),
        munis=RAW_CA / "municipalities.geojson")
    _titles(con, "municipality", "munid", {"short_raw": "name", "official_raw": "official", "upper_raw": "upper_tier"})
    run(con, "intl/ca/02_place")
    _titles(con, "system", "dws", {"name_caps": "name"})
    run(con, "intl/ca/03_results")
    run(con, "intl/ca/04_system_summary")
    run(con, "intl/ca/05_municipality_summary")
    run(con, "intl/ca/06_postcode", fsa=RAW_CA / "fsa.geojson")
    # Staging tables and the unfiltered result copy: everything published is in the
    # derived tables, and the raw ZIPs stay on disk for ad-hoc work.
    for t in ("test_raw", "awqi_raw", "orders_raw", "convictions_raw", "inspections_raw", "mrs_raw", "lead_raw",
              "result_all", "result_243"):
        con.execute(f"DROP TABLE {t}")
    con.execute("CHECKPOINT")
    con.close()
    small = DB_CA.with_suffix(".tmp.duckdb")
    small.unlink(missing_ok=True)
    con = duckdb.connect()
    con.execute(f"ATTACH '{DB_CA}' AS a (READ_ONLY); ATTACH '{small}' AS b; COPY FROM DATABASE a TO b;")
    con.close()
    small.replace(DB_CA)


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("system id is unique", "SELECT count(*) - count(DISTINCT id) FROM system_summary", 0, 0),
    ("municipality id is unique", "SELECT count(*) - count(DISTINCT munid) FROM municipality_summary", 0, 0),
    ("result record id is unique", "SELECT count(*) - count(DISTINCT record_id) FROM result", 0, 0),
    ("systems (Reg 170/03) with a page", "SELECT count(*) FROM system_summary", 2000, 3500),
    ("municipal residential systems", "SELECT count(*) FROM system_summary WHERE category IN ('LMRS', 'SMRS')", 550, 750),
    ("test results in the window (thousands)", "SELECT count(*) / 1e3 FROM result", 1500, INF),
    ("results flagged over a standard", "SELECT count(*) FROM result WHERE over", 1000, INF),
    ("municipalities in the boundary file", "SELECT count(*) FROM municipality", 400, 450),
    ("municipal residential systems placed in a municipality (%)",
     "SELECT 100.0 * count(*) FILTER (n_munis > 0) / count(*) FROM system_summary WHERE category IN ('LMRS', 'SMRS')", 95, 100),
    ("all systems placed in a municipality (%)",
     "SELECT 100.0 * count(*) FILTER (n_munis > 0) / count(*) FROM system_summary", 50, 100),
    ("place names that did not match a boundary", "SELECT count(*) FROM place_unmatched", 0, 25),
    ("data_through is the end of a fiscal year", "SELECT month(data_through) * 100 + day(data_through) FROM meta_window", 331, 331),
    ("no result dated outside the window",
     "SELECT count(*) FROM result, meta_window w WHERE sample_date NOT BETWEEN w.window_start AND w.data_through", 0, 0),
    ("status is one of act / watch / ok / unknown",
     "SELECT count(*) FROM system_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every system with an open health-based exceedance is act",
     "SELECT count(*) FROM system_summary WHERE n_open > 0 AND status <> 'act'", 0, 0),
    ("every system with an order in the latest year is act",
     "SELECT count(*) FROM system_summary WHERE n_orders_recent > 0 AND status <> 'act'", 0, 0),
    ("act systems (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM system_summary WHERE current", 0.5, 20),
    ("ok systems (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM system_summary WHERE current", 30, 95),
    ("unknown systems (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM system_summary WHERE current", 0, 10),
    # The parsed result must agree with the ministry's own exceedance flag.
    ("flagged results whose value is not above the standard (%)", """
        SELECT 100.0 * count(*) FILTER (value IS NOT NULL AND lim_value IS NOT NULL AND value_std <= lim_value) / count(*)
        FROM result WHERE over AND unit_kind = 'conc'""", 0, 5),
    # THMs are judged on a running annual average and "nitrate + nitrite" is not
    # flagged (nitrate and nitrite are, separately), so both are left out here.
    ("results above the standard that are flagged (%)", """
        SELECT 100.0 * count(*) FILTER (over) / greatest(count(*), 1) FROM result
        WHERE unit_kind = 'conc' AND value_std > lim_value AND qualifier IS NULL
          AND param NOT IN ('Trihalomethanes (total)', 'Nitrate + Nitrite (as nitrogen)')""", 97, 100),
    ("schools and child-care results kept apart", "SELECT count(*) FROM result WHERE regulation <> 'Reg 170/03'", 0, 0),
    ("school / child-care lead results counted", "SELECT n_243 FROM meta_counts", 30000, INF),
    # Known places
    ("Toronto has its municipal systems", "SELECT n_systems FROM municipality_summary WHERE name ILIKE 'Toronto'", 1, 10),
    ("Ottawa has the Britannia system",
     "SELECT count(*) FROM system_muni sm JOIN municipality m USING (munid) JOIN system_summary s ON s.id = sm.dws WHERE m.name = 'Ottawa' AND s.name ILIKE '%BRITANNIA%'", 1, 1),
    ("systems with a lead result", "SELECT count(*) FROM system_card WHERE grp = 'lead'", 300, INF),
    ("median nitrate is plausible (mg/L as N)", "SELECT median(value) FROM system_card WHERE grp = 'nitrate'", 0.05, 5),
    ("orders in the window", "SELECT count(*) FROM orders", 10, 200),
    ("convictions matched to a system (%)", "SELECT 100.0 * count(dws) / count(*) FROM convictions", 60, 100),
    # Postcode search (forward sortation areas)
    ("Ontario FSAs in the boundary file", "SELECT count(*) FROM fsa", 500, 540),
    ("FSAs matched to a municipality (%)",
     "SELECT 100.0 * count(DISTINCT fsa) FILTER (fsa IN (SELECT fsa FROM fsa_muni)) / count(DISTINCT fsa) FROM fsa", 95, 100),
    ("FSA -> municipality rows", "SELECT count(*) FROM fsa_muni", 600, 3000),
    ("FSA shapes that are empty after repair", "SELECT count(*) FROM fsa WHERE ST_IsEmpty(geom) OR ST_Area(geom) <= 0", 0, 0),
    # N4K is Owen Sound and the countryside around it, so by land area the city is not first.
    ("N4K includes Owen Sound",
     "SELECT count(*) FROM fsa_muni JOIN municipality USING (munid) WHERE fsa = 'N4K' AND name = 'Owen Sound'", 1, 1),
    ("Toronto FSAs (M) whose first match is not Toronto",
     "SELECT count(*) FROM fsa_muni JOIN municipality USING (munid) WHERE fsa LIKE 'M%' AND rank = 1 AND name <> 'Toronto'", 0, 0),
    ("K1A, K1P, K2P lead to Ottawa first",
     "SELECT count(*) FROM fsa_muni JOIN municipality USING (munid) WHERE fsa IN ('K1A','K1P','K2P') AND rank = 1 AND name = 'Ottawa'", 3, 3),
    ("L8P leads to Hamilton first",
     "SELECT count(*) FROM fsa_muni JOIN municipality USING (munid) WHERE fsa = 'L8P' AND rank = 1 AND official_raw = 'CITY OF HAMILTON'", 1, 1),
    ("N6A leads to London first",
     "SELECT count(*) FROM fsa_muni JOIN municipality USING (munid) WHERE fsa = 'N6A' AND rank = 1 AND name = 'London'", 1, 1),
    ("P3E leads to Greater Sudbury first",
     "SELECT count(*) FROM fsa_muni JOIN municipality USING (munid) WHERE fsa = 'P3E' AND rank = 1 AND name ILIKE '%Sudbury%'", 1, 1),
]


def check() -> bool:
    con = connect(read_only=True)
    con.execute("LOAD spatial")
    failed = 0
    for name, sql, lo, hi in CHECKS:
        try:
            v = con.execute(sql).fetchone()[0]
        except duckdb.Error as e:
            v, ok = f"error: {e}", False
        else:
            ok = v is not None and lo <= v <= hi
        failed += not ok
        print(f"  {'ok ' if ok else 'FAIL'} {name}: {v if not isinstance(v, float) else round(v, 2)}"
              + ("" if ok else f"  (expected {lo}..{hi})"))
    for r in rows(con, "SELECT status, count(*) n FROM system_summary WHERE current GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

def export_map(con) -> dict:
    """map.geojson: municipal outlines with the most serious status among the residential
    systems placed in each municipality; zones / zones_act count those systems."""
    feats = []
    for r in rows(con, """
            SELECT m.munid, m.name, m.upper_tier, s.map_status, s.n_res, s.n_res_act, s.n_systems,
                   ST_AsGeoJSON(m.geom) AS g
            FROM municipality m LEFT JOIN municipality_summary s USING (munid) ORDER BY m.munid"""):
        n_res = r["n_res"] or 0
        sub = r["upper_tier"] or "Ontario"
        if n_res:
            sub += f" · {n_res} residential system{'s' if n_res != 1 else ''}"
        elif r["n_systems"]:
            sub += " · no residential system on record"
        else:
            sub += " · no system on record"
        props = clean({"id": r["munid"], "name": r["name"], "status": r["map_status"] or "unknown",
                       "href": f"/ca/municipality/{r['munid']}", "sub": sub,
                       "zones": n_res, "zones_act": r["n_res_act"] or 0})
        feats.append({"type": "Feature", "properties": props, "geometry": json.loads(r["g"])})
    dest = OUT_CA / "map.geojson"
    write(dest, {"type": "FeatureCollection", "features": feats})
    size = dest.stat().st_size / 1e6
    print(f"  map: {len(feats)} municipalities, {size:.1f} MB")
    if size > 3.2:
        raise SystemExit("map.geojson is over ~3 MB: simplify more or switch to PMTiles")
    return {"features": len(feats), "mb": round(size, 2)}


def export_postcodes(con) -> dict:
    """postcodes.json: forward sortation area -> municipality pages, largest share of the FSA first."""
    codes: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT f.fsa, f.munid, m.name, f.share FROM fsa_muni f JOIN municipality m USING (munid)
                          ORDER BY f.fsa, f.rank"""):
        if len(codes[r["fsa"]]) < MAX_POSTCODE_TARGETS:
            pct = round(100 * r["share"])
            note = "most of this area" if pct >= 90 else f"about {pct}% of the area" if pct >= 1 else "a small part"
            codes[r["fsa"]].append([f"/ca/municipality/{r['munid']}", r["name"], note])
    n_fsa = con.execute("SELECT count(*) FROM fsa").fetchone()[0]
    dest = OUT_CA / "postcodes.json"
    write(dest, {"name": "postal code", "pattern": r"^[KLMNP]\d[A-Z]$", "prefix": 3, "example": "K1A 0B1",
                 "note": "Only the first three characters of a postal code (its forward sortation area) are used, "
                         "so this is approximate: the area shown can cover several municipalities, and the share "
                         "is of land area, not of people.",
                 "codes": dict(sorted(codes.items()))})
    kb = dest.stat().st_size / 1e3
    print(f"  postcodes: {len(codes)} of {n_fsa} FSAs matched, {kb:.0f} kB")
    return {"fsas": n_fsa, "matched": len(codes), "kb": round(kb)}


def export() -> None:
    con = connect(read_only=True)
    con.execute("LOAD spatial")
    w = rows(con, "SELECT * FROM meta_window")[0]
    counts = rows(con, "SELECT * FROM meta_counts")[0]
    if OUT_CA.exists():
        shutil.rmtree(OUT_CA)

    cards: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * FROM system_card ORDER BY id, grp_order"):
        r.pop("grp_order")
        cards[r.pop("id")].append(clean(r))
    failed: dict[str, list] = defaultdict(list)
    for r in rows(con, f"""
            SELECT dws AS id, sample_date AS date, param AS name, result_text AS rq, unit, lim, sample_type, health,
                   open, grp, plumbing
            FROM (SELECT *, row_number() OVER (PARTITION BY dws ORDER BY sample_date DESC, param) rn FROM failure)
            WHERE rn <= {MAX_FAILED} ORDER BY id, date DESC, name"""):
        failed[r.pop("id")].append(clean(r))
    open_params: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT dws AS id, param AS name, arg_max(result_text, value_std) AS rq, any_value(unit) AS unit,
                                 any_value(lim) AS lim, max(sample_date) AS date, any_value(grp) AS grp
                          FROM failure WHERE open GROUP BY dws, param ORDER BY id, date DESC, name"""):
        open_params[r.pop("id")].append(clean(r))
    plumbing: dict[str, dict] = {}
    for r in rows(con, "SELECT * FROM plumbing_lead"):
        plumbing[r.pop("dws")] = clean(r)
    by_sys = lambda sql: _group(con, sql)  # noqa: E731
    awqis = by_sys("""SELECT dws AS id, incident_date AS date, resolved_date AS resolved, param, bwa
                      FROM awqi ORDER BY id, date DESC""")
    orders = by_sys("""SELECT dws AS id, issued AS date, order_type AS type, status, directors, summary
                       FROM orders WHERE dws IS NOT NULL ORDER BY id, date DESC""")
    convictions = by_sys("""SELECT dws AS id, convicted AS date, charged, fine, synopsis
                            FROM convictions WHERE dws IS NOT NULL ORDER BY id, date DESC""")
    inspections = by_sys("""SELECT dws AS id, fy, closed AS date, insp_type AS type, rating, deficiencies
                            FROM inspection ORDER BY id, date DESC""")
    munis_of: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT sm.dws AS id, sm.munid, m.name, m.upper_tier, sm.how
                          FROM system_muni sm JOIN municipality m USING (munid) ORDER BY id, sm.rank, m.name"""):
        munis_of[r.pop("id")].append(clean(r))

    systems = rows(con, "SELECT * FROM system_summary")
    for s in systems:
        sid = s["id"]
        doc = clean({**{k: v for k, v in s.items() if k not in ("n_results_rank",)},
                     "municipalities": munis_of.get(sid), "cards": cards.get(sid), "open": open_params.get(sid),
                     "plumbing_lead": plumbing.get(sid), "failed": failed.get(sid), "awqis": awqis.get(sid),
                     "orders": orders.get(sid), "convictions": convictions.get(sid),
                     "inspections": inspections.get(sid)})
        write(OUT_CA / "system" / f"{sid}.json", doc)

    brief = {s["id"]: clean({"id": s["id"], "name": s["name"], "status": s["status"], "category": s["category"],
                             "residential": s["residential"], "current": s["current"], "owner": s["owner"],
                             "last": s["last_sample"]}) for s in systems}
    links: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT munid, dws, how FROM system_muni ORDER BY munid, dws"):
        links[r["munid"]].append(clean({**brief[r["dws"]], "how": r["how"]}))
    lead_strategy = {r.pop("munid"): clean(r) for r in rows(con, "SELECT * FROM lead_strategy WHERE munid IS NOT NULL")}
    munis = rows(con, "SELECT * FROM municipality_summary")
    for m in munis:
        write(OUT_CA / "municipality" / f"{m['munid']}.json",
              clean({**m, "systems": links.get(m["munid"]), "lead_strategy": lead_strategy.get(m["munid"])}))

    search = [clean({"id": m["munid"], "name": m["name"], "kind": "municipality", "sub": m["upper_tier"]})
              for m in sorted(munis, key=lambda m: (-(m["n_systems"] or 0), m["name"]))]
    def sys_sub(s):
        main = (munis_of.get(s["id"]) or [{}])[0].get("name")
        return ", ".join(p for p in (main, s["phu_short"]) if p)
    search += [clean({"id": s["id"], "name": s["display_name"], "kind": "system", "sub": sys_sub(s)})
               for s in sorted(systems, key=lambda s: s["n_results_rank"])]
    write(OUT_CA / "search.json", search)

    pages = ["/ca"]
    pages += [f"/ca/municipality/{m['munid']}" for m in munis]
    # Every municipal residential system, then the others with the most results.
    ranked = sorted(systems, key=lambda s: (s["category"] not in ("LMRS", "SMRS"), s["n_results_rank"]))
    pages += [f"/ca/system/{s['id']}" for s in ranked[:PRERENDER_MAX_SYSTEMS]]
    write(OUT_CA / "prerender.json", pages)
    mapinfo = export_map(con)
    postcodes = export_postcodes(con)

    status_n = {r["status"]: r["n"] for r in rows(con, "SELECT status, count(*) n FROM system_summary WHERE current GROUP BY 1")}
    by_category = rows(con, """SELECT category AS code, any_value(category_name) AS name, count(*) systems,
            count(*) FILTER (status = 'act') act, count(*) FILTER (status = 'watch') watch,
            count(*) FILTER (status = 'ok') ok, count(*) FILTER (status = 'unknown') unknown
        FROM system_summary WHERE current GROUP BY ALL ORDER BY min(category_order)""")
    act_drivers = rows(con, """SELECT reason AS name, count(*) AS systems FROM (
            SELECT DISTINCT f.dws, f.param AS reason FROM failure f JOIN system_summary s ON s.id = f.dws
            WHERE f.open AND s.current
            UNION ALL SELECT DISTINCT dws, 'Lead in household taps (more than 1 in 10 samples over)' FROM plumbing_lead
            WHERE act AND dws IN (SELECT id FROM system_summary WHERE current)
            UNION ALL SELECT DISTINCT dws, 'Ministry order in the latest year' FROM orders
            WHERE recent AND dws IN (SELECT id FROM system_summary WHERE current))
        GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 6""")
    match = rows(con, """SELECT count(*) AS systems, count(*) FILTER (n_munis > 0) AS placed,
            count(*) FILTER (residential) AS res, count(*) FILTER (residential AND n_munis > 0) AS res_placed,
            count(*) FILTER (category IN ('LMRS','SMRS')) AS mun, count(*) FILTER (category IN ('LMRS','SMRS') AND n_munis > 0) AS mun_placed
        FROM system_summary WHERE current""")[0]
    zmeta = {p.name[2:6]: json.loads(p.read_text()) for p in RAW_CA.glob("fy*.zip.meta.json")}
    latest = zmeta[max(zmeta)]
    gmeta = json.loads((RAW_CA / "municipalities.geojson.meta.json").read_text())
    fmeta = json.loads((RAW_CA / "fsa.geojson.meta.json").read_text())
    meta = {
        "country": CC, "name": "Canada (Ontario)", "built": w["built"].isoformat(),
        "data_through": w["data_through"].isoformat(), "window_start": w["window_start"].isoformat(),
        "recent_start": w["recent_start"].isoformat(),
        "fiscal_years": [f"{y}-{(y + 1) % 100:02d}" for y in range(w["first_fy"], w["last_fy"] + 1)],
        "unit": "drinking-water system", "units": "drinking-water systems",
        "scope": "Ontario only. Other provinces and territories are not covered yet.",
        "status_rule": STATUS_RULE.format(since=_fy_label(w["first_fy"]), latest=_fy_label(w["last_fy"])),
        "sources": [
            {"name": "Drinking Water Quality and Enforcement",
             "publisher": "Ontario Ministry of the Environment, Conservation and Parks, via the Ontario Data Catalogue",
             "url": DATASET_PAGE, "licence": "Open Government Licence – Ontario", "licence_url": OGL_ON,
             "attribution": "Contains information licensed under the Open Government Licence – Ontario. "
                            f"Source: Ministry of the Environment, Conservation and Parks, Drinking Water Quality and Enforcement, "
                            f"fiscal years {_fy_label(w['first_fy'])} to {_fy_label(w['last_fy'])}.",
             "retrieved": latest["fetched"]},
            {"name": "Municipal Boundary – Lower and Single Tier (map only)",
             "publisher": "Ontario Ministry of Natural Resources, Land Information Ontario (LIO)",
             "url": MUNI_PAGE, "licence": "Open Government Licence – Ontario", "licence_url": OGL_ON,
             "attribution": "Contains information licensed under the Open Government Licence – Ontario. "
                            "Source: Land Information Ontario, Municipal Boundary – Lower and Single Tier.",
             "retrieved": gmeta["fetched"]},
            {"name": "2021 Census Forward Sortation Area Boundary File, cartographic (postcode search only)",
             "publisher": "Statistics Canada",
             "url": FSA_PAGE, "licence": "Open Government Licence – Canada", "licence_url": OGL_CA,
             "attribution": "Adapted from Statistics Canada, 2021 Census Forward Sortation Area Boundary File, "
                            "2021. This does not constitute an endorsement by Statistics Canada of this product.",
             "retrieved": fmeta["fetched"]},
        ],
        "counts": {"systems": sum(1 for s in systems if s["current"]),
                   "systems_older": sum(1 for s in systems if not s["current"]),
                   "municipalities": len(munis), "municipalities_with_systems": sum(1 for m in munis if m["n_systems"]),
                   "results": counts["n_results"], "results_over": counts["n_over"],
                   "results_243": counts["n_243"], "facilities_243": counts["n_243_facilities"],
                   "facilities_243_lead_over": counts["n_243_lead_over"],
                   "awqis": counts["n_awqi"], "orders": counts["n_orders"], "convictions": counts["n_convictions"],
                   **{f"status_{k}": v for k, v in sorted(status_n.items())}},
        "match": match,
        "categories": [clean(r) for r in by_category],
        "act_drivers": act_drivers,
        "map": mapinfo,
        "postcodes": postcodes,
    }
    write(OUT_CA / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_CA.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_CA.rglob("*.json")) / 1e6
    print(f"  wrote {n} files ({size:.0f} MB) to {OUT_CA.relative_to(ROOT)}; {len(pages)} pages to pre-render")


def _group(con, sql: str) -> dict[str, list]:
    out: dict[str, list] = defaultdict(list)
    for r in rows(con, sql):
        out[r.pop("id")].append(clean(r))
    return out


def _fy_label(y: int) -> str:
    return f"{y}-{(y + 1) % 100:02d}"


STATUS_RULE = (
    "The bottom line rests on the ministry's own records for each drinking-water system: every regulated test "
    "result, the orders the ministry issued and the convictions in court, from fiscal year {since} (which starts "
    "1 April) to the end of {latest}. 'Needs attention' means one of three things. For at least one health-based "
    "standard (E. coli, or a chemical or radiological standard such as nitrate, arsenic or lead in the water the "
    "system supplies), the most recent result was over the standard and nothing has passed since. Or more than 1 in "
    "10 of the system's lead samples from household taps in its most recent year of tap sampling were over the "
    "10 µg/L standard. Or the ministry issued an order to the system in {latest}. 'Worth knowing' means a health-based "
    "standard was exceeded earlier and later results passed; a household-tap lead sample was over the standard; total "
    "coliform bacteria were found in {latest} (Ontario's standard for them is 'not detectable', but they are counted "
    "here as a warning sign, as in the EU rules used for other countries, not as a health-based standard); the system reported a "
    "boil-water advisory as an adverse water quality incident; the ministry issued an order earlier in the window; or "
    "someone was convicted over the system. 'No concerns on record' means the system was tested and none of that "
    "happened. 'No recent tests' means no result in the window. A single result is a test result, not a legal violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== ca {step}", flush=True)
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

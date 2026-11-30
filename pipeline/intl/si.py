"""Slovenia: national drinking-water monitoring results per supply zone (MPV).

Usage:  uv run python -m pipeline.intl.si [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: "Monitoring pitne vode" (MPV), the state drinking-water monitoring run by the
Nacionalni laboratorij za zdravje, okolje in hrano (NLZOH) for the Ministry of Health,
with the Nacionalni inštitut za javno zdravje (NIJZ). mpv.si/rezultati publishes one
spreadsheet per year (2013 to the current year): one row per sample with NLZOH's
verdict (Skladen / Neskladen), the supply-zone id (OO ID), zone name, operator, number
of users, sampling-point coordinates and one column per parameter.

mpv.si states no licence of its own; it is public-sector information from the
state monitoring programme, reusable with attribution under the Slovenian Access to
Public Information Act (ZDIJZ), and NIJZ publishes its drinking-water datasets on
podatki.gov.si under CC BY 4.0 (see docs/intl/si.md). Per-zone summaries: no sample rows,
no sampling-point names, addresses or coordinates. The map point of a zone is the
centroid of its sampling points, rounded to 0.01° (about 1 km).

Limits are quoted from the Uredba o pitni vodi (Uradni list RS, 61/23 and 192/26),
Priloga 1; see pipeline/sql/intl/si/02_params.sql.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
import shutil
import sys
import urllib.request
from collections import defaultdict

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, write
from ..fetch import UA, Source, fetch as fetch_source

CC = "si"
RAW_SI = RAW / "intl" / CC
DB_SI = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_SI = OUT / "intl" / CC
SITE = "https://mpv.si"
PAGE = f"{SITE}/rezultati"

WINDOW_YEARS = 3     # the bottom line looks at the 3 years ending at the latest sample
REGISTER_YEARS = 3   # plus 3 earlier yearly files, read only to list zones with no recent tests
PRERENDER_MAX = 1200  # zones serving the most users get a pre-rendered page
MAX_FAILED = 40      # failed results listed per zone page, newest first
MAP_DECIMALS = 2     # zone points rounded to 0.01° (sampling points are not published)

# Postcode search: GURS Register prostorskih enot (CC BY 4.0), read from the government's
# geohub.gov.si ArcGIS service (e-prostor's own WFS/JGP downloads refuse this client).
RPE = "https://geohub.gov.si/ags/rest/services/TEMELJNE_VSEBINE/GH_Prostorske_enote/MapServer"
RPE_QUERY = ("/query?where=1%3D1&outFields=SIFRA,NAZIV&returnGeometry=true&outSR=4326"
             "&geometryPrecision=5&maxAllowableOffset=0.0001&f=geojson")
RPE_LAYERS = {"postal": (1535, "rpe-postni-okolisi.geojson"), "municipalities": (1530, "rpe-obcine.geojson")}
RPE_OPSI = "https://podatki.gov.si/dataset/register-prostorskih-enot"
MIN_OB_SHARE = 0.2   # fallback: municipalities covering at least 20% of a postal area
NEARBY_KM = 8        # last resort: zones sampled within 8 km of a postal area that has none
MAX_NEARBY = 3
MAX_POSTCODE_ZONES = 12

# Columns describing the sample; every other header is a parameter.
META = {
    "Vzorec": "sid", "Skladnost": "verdict", "Vzorčenje": "date", "Vzorčenje dne": "date",
    "Regija": "region", "Zdravstvena regija": "region", "NUTS": "nuts", "Upravljavec": "operator",
    "Vodovod": "system", "OO ID": "zone", "Območje": "zone_name", "Uporabnikov": "users",
    "Izvor": "source", "Priprava": "treatment", "Ime mesta": "site", "Naslov mesta": "address",
    "Koordinate": "coords", "Opomba vzorca": "note_sample", "Opomba mesta": "note_site",
}
SAMPLE_COLS = ["year", "sid", "verdict", "date", "region", "nuts", "operator", "system", "zone",
               "zone_name", "users", "source", "treatment", "coords"]
SID = re.compile(r"^\d{2}/\d+")


# ---------------------------------------------------------------- fetch

def _listing() -> dict[int, tuple[str, str]]:
    """{year: (url, heading)} from the results page."""
    req = urllib.request.Request(PAGE, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        html = r.read().decode("utf-8")
    out: dict[int, tuple[str, str]] = {}
    for href, head in re.findall(r'href="([^"]+\.(?:xlsx|xls|csv))"[^>]*>.*?files-item__heading">([^<]+)</h3>', html, re.S):
        m = re.search(r"(20\d\d)", head)
        if m:
            out.setdefault(int(m.group(1)), (SITE + href if href.startswith("/") else href, head.strip()))
    return out


def _years_on_disk() -> list[int]:
    return sorted(int(p.stem.split("-")[1]) for p in RAW_SI.glob("mpv-[0-9][0-9][0-9][0-9].*") if not p.name.endswith(".json"))


def _raw_file(year: int):
    return next(p for p in RAW_SI.glob(f"mpv-{year}.*") if not p.name.endswith(".json"))


def fetch_rpe(refresh: bool = False) -> None:
    for layer, name in RPE_LAYERS.values():
        fetch_source(Source(f"intl-{CC}-rpe", f"{RPE}/{layer}{RPE_QUERY}", f"intl/{CC}/{name}"), force=refresh)
        d = json.loads((RAW_SI / name).read_text())
        if d.get("exceededTransferLimit") or not d.get("features") or any(f["geometry"] is None for f in d["features"]):
            sys.exit(f"{name}: incomplete download (paging or geometry missing)")


def fetch(refresh: bool = False) -> None:
    RAW_SI.mkdir(parents=True, exist_ok=True)
    fetch_rpe(refresh)
    try:
        listing = _listing()
    except OSError as e:
        if not _years_on_disk():
            raise
        print(f"[warn] mpv.si unreachable ({e}); reusing raw files")
        return
    last = max(listing)
    first = last - WINDOW_YEARS - REGISTER_YEARS
    for y in range(first, last + 1):
        if y not in listing:
            print(f"[warn] no results file for {y} on {PAGE}")
            continue
        url, head = listing[y]
        ext = url.rsplit(".", 1)[1].lower()
        dest = f"intl/{CC}/mpv-{y}.{ext}"
        meta = RAW / f"{dest}.meta.json"
        # The current year's file is replaced under a new name as months are added.
        changed = meta.exists() and json.loads(meta.read_text()).get("url") != url
        for old in RAW_SI.glob(f"mpv-{y}.*"):  # the year now comes in another format
            if not old.name.startswith(f"mpv-{y}.{ext}"):
                old.unlink()
        fetch_source(Source(f"intl-{CC}", url, dest), force=refresh or changed)
        m = json.loads(meta.read_text())
        if m.get("heading") != head:
            meta.write_text(json.dumps({**m, "heading": head}))
    for p in RAW_SI.glob("mpv-*.*"):
        if not p.name.endswith(".json") and int(p.stem.split("-")[1]) < first:
            print(f"[drop] {p.name} (older than needed)")
            p.unlink()


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_SI.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_SI), read_only=read_only)


def _read_rows(con, path) -> list[list]:
    if path.suffix == ".csv":
        with open(path, encoding="utf-8-sig", newline="") as f:
            return [r for r in csv.reader(f, delimiter=";")]
    if path.suffix == ".xls":
        sys.exit(f"{path.name}: old .xls format is not supported")
    return [list(r) for r in con.execute(
        "SELECT * FROM read_xlsx(?, header = false, all_varchar = true)", [str(path)]).fetchall()]


def _date(v: str) -> str:
    v = v.strip()
    if re.fullmatch(r"\d{5}(\.0+)?", v):  # Excel serial day
        return (dt.date(1899, 12, 30) + dt.timedelta(days=int(float(v)))).isoformat()
    for fmt in ("%d.%m.%Y", "%d. %m. %Y", "%Y-%m-%d", "%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(v, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"unreadable sample date {v!r}")


def _to_long(con, tmp) -> None:
    """Every yearly file -> samples.csv (one row per sample) and results.csv (one row per
    non-empty parameter value). Columns are found by header name: the layout changes."""
    with open(tmp / "samples.csv", "w", newline="") as fs, open(tmp / "results.csv", "w", newline="") as fr:
        ws, wr = csv.writer(fs), csv.writer(fr)
        ws.writerow(SAMPLE_COLS)
        wr.writerow(["sid", "param", "raw"])
        for y in _years_on_disk():
            data = _read_rows(con, _raw_file(y))
            head = [(h or "").replace("Â", "").strip() for h in data[0]]
            meta = {META[h]: i for i, h in enumerate(head) if h in META}
            missing = {"sid", "verdict", "date", "zone"} - set(meta)
            if missing:
                sys.exit(f"mpv-{y}: missing columns {missing}")
            params = [(i, h) for i, h in enumerate(head) if h and h not in META]
            n = undated = 0
            for r in data[1:]:
                r = list(r) + [None] * (len(head) - len(r))
                sid = (r[meta["sid"]] or "").strip()
                if not SID.match(sid):
                    continue  # unit and limit rows under the header
                get = lambda k: (r[meta[k]] or "").replace("Â", "").strip() if k in meta else ""
                if not get("date"):
                    undated += 1
                    continue
                ws.writerow([y, sid] + [_date(get("date")) if k == "date" else get(k) for k in SAMPLE_COLS[2:]])
                for i, h in params:
                    v = (r[i] or "").strip()
                    if v:
                        wr.writerow([sid, h, v])
                n += 1
            print(f"  mpv-{y}: {n:,} samples, {len(params)} parameter columns"
                  + (f"; {undated} rows without a sample date skipped" if undated else ""))


def build() -> None:
    if not _years_on_disk():
        sys.exit("no raw files: run the fetch step first")
    DB_SI.unlink(missing_ok=True)
    con = connect()
    con.execute("INSTALL excel; LOAD excel; INSTALL spatial; LOAD spatial;")
    tmp = RAW_SI / "_long"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    _to_long(con, tmp)
    run(con, "intl/si/01_load", samples=tmp / "samples.csv", results=tmp / "results.csv")
    shutil.rmtree(tmp)
    run(con, "intl/si/02_params")
    run(con, "intl/si/03_prepare", built=dt.date.today().isoformat(), window_years=WINDOW_YEARS)
    run(con, "intl/si/04_zone_summary")
    run(con, "intl/si/05_postcodes", min_ob_share=MIN_OB_SHARE, nearby_km=NEARBY_KM, max_nearby=MAX_NEARBY,
        **{k: RAW_SI / name for k, (_, name) in RPE_LAYERS.items()})
    for t in ("sample_raw", "result_raw"):
        con.execute(f"DROP TABLE {t}")
    con.execute("CHECKPOINT")
    con.close()


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("zone id is unique", "SELECT count(*) - count(DISTINCT id) FROM zone_summary", 0, 0),
    ("zone id is a number (page URLs rely on it)", "SELECT count(*) FROM zone_summary WHERE NOT regexp_full_match(id, '[0-9]{1,6}')", 0, 0),
    ("sample id is unique", "SELECT count(*) - count(DISTINCT sid) FROM sample", 0, 0),
    ("sample id prefix matches the file year", "SELECT count(*) FROM sample WHERE left(sid, 2) <> right(year::VARCHAR, 2)", 0, 0),
    ("one result per sample and parameter", "SELECT count(*) FROM (SELECT 1 FROM result WHERE key IS NOT NULL GROUP BY sid, key HAVING count(*) > 1)", 0, 0),
    ("every parameter name is in the parameter table", "SELECT count(DISTINCT param) FROM result WHERE key IS NULL", 0, 0),
    ("every value in the window is read as a number", "SELECT count(*) FROM result WHERE value IS NULL AND in_window", 0, 0),
    ("every verdict is Skladen / Neskladen / nedoločeno", "SELECT count(*) FROM sample WHERE verdict NOT IN ('Skladen', 'Neskladen', 'nedoločeno')", 0, 0),
    ("zones with a sample in the window", "SELECT count(*) FROM zone_summary WHERE status <> 'unknown'", 800, 1300),
    ("zones listed (renumbered ones left out)", "SELECT count(*) FROM zone_summary WHERE replaced_by IS NULL", 900, 1600),
    ("samples in the window", "SELECT count(*) FROM sample WHERE in_window", 7000, 15000),
    ("samples marked Neskladen in the window (%)", "SELECT 100.0 * count(*) FILTER (verdict = 'Neskladen') / count(*) FROM sample WHERE in_window", 3, 20),
    ("data_through is within 6 months of the build", "SELECT date_diff('day', data_through, built) FROM meta_window", 0, 185),
    ("no sample dated after data_through", "SELECT count(*) FROM sample WHERE date > (SELECT data_through FROM meta_window)", 0, 0),
    ("samples with coordinates (%)", "SELECT 100.0 * count(lon) / count(*) FROM sample WHERE in_window", 85, 100),
    ("sampling points inside Slovenia's bounding box (%)", "SELECT 100.0 * count(*) FILTER (lon BETWEEN 13.3 AND 16.7 AND lat BETWEEN 45.4 AND 46.95) / count(*) FROM sample WHERE lon IS NOT NULL", 99, 100),
    ("zones with a sample in the window and a map point (%)", "SELECT 100.0 * count(lon) / count(*) FROM zone_summary WHERE status <> 'unknown'", 85, 100),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM zone_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every zone with an unresolved health failure is act", "SELECT count(*) FROM zone_summary WHERE n_open > 0 AND status <> 'act'", 0, 0),
    ("act zones (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM zone_summary", 0.5, 20),
    ("ok zones (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM zone_summary", 30, 95),
    ("unknown zones (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM zone_summary WHERE replaced_by IS NULL", 0, 40),
    # Our limit test must agree with NLZOH's own per-sample verdict.
    ("Neskladen samples with a result over a limit found (%)", """
        SELECT 100.0 * count(*) FILTER (n_over > 0) / count(*) FROM sample
        WHERE verdict = 'Neskladen' AND in_window""", 80, 100),
    ("results over a limit in samples marked Skladen (%)", """
        SELECT 100.0 * count(*) FILTER (s.verdict = 'Skladen') / count(*)
        FROM result r JOIN sample s USING (sid) WHERE r.over AND s.in_window""", 0, 10),
    # Values on the expected scale (the unit row in the files is unreliable).
    ("median nitrate is plausible (mg/L)", "SELECT median(value) FROM result WHERE key = 'nitrate' AND qual = ''", 2, 25),
    ("median arsenic is plausible (µg/L)", "SELECT median(value) FROM result WHERE key = 'arsenic' AND qual = ''", 0.05, 5),
    ("median lead is plausible (µg/L)", "SELECT median(value) FROM result WHERE key = 'lead' AND qual = ''", 0.05, 5),
    ("median copper is plausible (mg/L)", "SELECT median(value) FROM result WHERE key = 'copper' AND qual = ''", 0.0005, 0.2),
    ("median boron is plausible (mg/L)", "SELECT median(value) FROM result WHERE key = 'boron' AND qual = ''", 0.001, 0.2),
    ("median iron is plausible (µg/L)", "SELECT median(value) FROM result WHERE key = 'iron' AND qual = ''", 2, 100),
    ("median manganese is plausible (µg/L)", "SELECT median(value) FROM result WHERE key = 'manganese' AND qual = ''", 0.05, 20),
    ("median sodium is plausible (mg/L)", "SELECT median(value) FROM result WHERE key = 'sodium' AND qual = ''", 1, 50),
    ("max PFAS sum is plausible (µg/L)", "SELECT max(value) FROM result WHERE key = 'pfas20'", 0.001, 1),
    ("zones with a lead result in the window", "SELECT count(DISTINCT zone) FROM result WHERE key = 'lead' AND in_window", 200, INF),
    ("zones with a PFAS-20 result in the window", "SELECT count(DISTINCT zone) FROM result WHERE key = 'pfas20' AND in_window", 40, INF),
    # Known places
    ("Ljubljana's central zone is served by JP VOKA SNAGA", "SELECT count(*) FROM zone_summary WHERE users > 100000 AND current AND operator ILIKE '%VOKA SNAGA%'", 1, 1),
    ("Ljubljana's old zone 164 points to its new id", "SELECT count(*) FROM zone_summary WHERE id = '164' AND replaced_by = '1701'", 1, 1),
    ("Rižanski vodovod Koper (172) is a zone", "SELECT count(*) FROM zone_summary WHERE id = '172' AND operator ILIKE '%Rižanski%'", 1, 1),
    # Postcode search
    ("postal areas (poštni okoliši)", "SELECT count(*) FROM postal_area", 440, 500),
    ("postal area code is unique and 4 digits", "SELECT count(*) - count(DISTINCT code) + count(*) FILTER (NOT regexp_full_match(code, '[0-9]{4}')) FROM postal_area", 0, 0),
    ("municipalities (občine)", "SELECT count(*) FROM municipality", 205, 220),
    ("postal areas leading to at least one zone (%)", "SELECT 100.0 * count(DISTINCT code) / (SELECT count(*) FROM postal_area) FROM postcode_zone", 97, 100),
    ("postal areas leading only to nearby zones (%)", "SELECT 100.0 * count(DISTINCT code) FILTER (how = 'nearby') / (SELECT count(*) FROM postal_area) FROM postcode_zone", 0, 8),
    ("postal areas with a sampling point inside (%)", "SELECT 100.0 * count(DISTINCT code) / (SELECT count(*) FROM postal_area) FROM postcode_zone WHERE how = 'in_area'", 70, 100),
    ("postcode targets are listed zones", "SELECT count(*) FROM postcode_zone p JOIN zone_summary z ON z.id = p.zone WHERE z.replaced_by IS NOT NULL", 0, 0),
    ("4000 Kranj leads first to zone 104 KRANJ", "SELECT count(*) FROM postcode_zone WHERE code = '4000' AND rank = 1 AND zone = '104'", 1, 1),
    ("6000 Koper leads to Rižanski vodovod (172)", "SELECT count(*) FROM postcode_zone WHERE code = '6000' AND zone = '172' AND rank <= 3", 1, 1),
    ("2000 Maribor leads first to zone 799 (Mariborski vodovod)", "SELECT count(*) FROM postcode_zone WHERE code = '2000' AND rank = 1 AND zone = '799'", 1, 1),
    ("1000 Ljubljana leads first to a JP VOKA SNAGA zone", "SELECT count(*) FROM postcode_zone p JOIN zone_summary z ON z.id = p.zone WHERE code = '1000' AND rank = 1 AND z.operator ILIKE '%VOKA SNAGA%'", 1, 1),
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
    for r in rows(con, "SELECT DISTINCT param FROM result WHERE key IS NULL ORDER BY 1 LIMIT 20"):
        print(f"       unmapped parameter: {r['param']}")
    for r in rows(con, "SELECT status, count(*) n FROM zone_summary GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

def export() -> None:
    con = connect(read_only=True)
    w = rows(con, "SELECT * FROM meta_window")[0]
    counts = rows(con, "SELECT * FROM meta_counts")[0]
    if OUT_SI.exists():
        shutil.rmtree(OUT_SI)

    cards: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * FROM zone_card ORDER BY id, card_order"):
        r.pop("card_order")
        cards[r.pop("id")].append(clean(r))
    failed: dict[str, list] = defaultdict(list)
    for r in rows(con, f"""
            SELECT zone AS id, date, en AS name, qual AS q, value, unit, lim_text AS lim, cls, card, open, accepted
            FROM (SELECT *, row_number() OVER (PARTITION BY zone ORDER BY date DESC, cls, en) rn
                  FROM result WHERE over AND in_window)
            WHERE rn <= {MAX_FAILED} ORDER BY id, date DESC, cls, name"""):
        failed[r.pop("id")].append(clean(r))
    n_failed = {r["zone"]: r["n"] for r in rows(con, "SELECT zone, count(*) n FROM result WHERE over AND in_window GROUP BY 1")}
    open_params: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT zone AS id, en AS name, qual AS q, value, unit, lim_text AS lim, date, card
                          FROM result WHERE open ORDER BY id, date DESC, name"""):
        open_params[r.pop("id")].append(clean(r))
    indicators: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT * FROM zone_indicator ORDER BY id, ord"""):
        r.pop("ord")
        indicators[r.pop("id")].append(clean(r))
    years: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT zone AS id, year, n, n_nesk FROM zone_year ORDER BY id, year"):
        years[r.pop("id")].append(clean(r))

    zones = rows(con, "SELECT * FROM zone_summary ORDER BY id")
    for z in zones:
        zid = z["id"]
        doc = clean({**{k: v for k, v in z.items() if k not in ("lon", "lat")},
                     "cards": cards.get(zid), "open": open_params.get(zid), "failed": failed.get(zid),
                     "n_failed": n_failed.get(zid), "indicators": indicators.get(zid), "years": years.get(zid)})
        write(OUT_SI / "zone" / f"{zid}.json", doc)

    # Renumbered zones keep their page (pointing to the new id) but are not listed.
    listed = [z for z in zones if not z["replaced_by"]]
    search = [clean({"id": z["id"], "name": z["name"], "kind": "zone",
                     "sub": ", ".join(p for p in (z["operator"], z["nuts_name"]) if p)})
              for z in sorted(listed, key=lambda z: (not z["current"], -(z["users"] or 0), z["name"]))]
    write(OUT_SI / "search.json", search)

    pages = ["/si"]
    big = sorted((z for z in listed if z["users"] and z["current"]), key=lambda z: -z["users"])[:PRERENDER_MAX]
    pages += [f"/si/zone/{z['id']}" for z in big]
    write(OUT_SI / "prerender.json", pages)

    # Map: one point per zone, the centroid of its sampling points (rounded).
    pts = [{"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [round(z["lon"], MAP_DECIMALS), round(z["lat"], MAP_DECIMALS)]},
            "properties": clean({"id": z["id"], "name": z["name"], "status": z["status"], "href": f"/si/zone/{z['id']}",
                                 "sub": z["operator"], "users": z["users"]})}
           for z in listed if z["lon"] is not None]
    write(OUT_SI / "map.geojson", {"type": "FeatureCollection", "features": pts})

    # Postcode search: poštna številka -> supply zones, best first (05_postcodes.sql).
    codes: dict[str, list] = defaultdict(list)
    for r in rows(con, f"SELECT * FROM postcode_zone WHERE rank <= {MAX_POSTCODE_ZONES} ORDER BY code, rank"):
        note = r["operator"] or ""
        if r["how"] == "municipality":
            note = ", ".join(p for p in (note, f"sampled elsewhere in Občina {r['ob_name']}") if p)
        elif r["how"] == "nearby":
            note = ", ".join(p for p in (note, "sampled " + (f"{r['km']:.0f} km" if r["km"] >= 1 else "under 1 km") + " outside this postal area") if p)
        codes[r["code"]].append([f"/si/zone/{r['zone']}", _zone_label(r["zone_name"]), note] if note
                                else [f"/si/zone/{r['zone']}", _zone_label(r["zone_name"])])
    write(OUT_SI / "postcodes.json", {
        "name": "poštna številka", "pattern": "^\\d{4}$", "example": "4000",
        "note": "Supply-zone boundaries are not published, so these are the zones with a state monitoring "
                "sampling point inside the postal area (GURS poštni okoliš), most users first; where there is "
                "none, the zones sampled in the same municipality or, failing that, the nearest ones. The zone that serves your street may be "
                "another one: your water operator or municipality can confirm.",
        "codes": dict(sorted(codes.items())),
    })
    rpe_meta = json.loads((RAW_SI / (RPE_LAYERS["postal"][1] + ".meta.json")).read_text())

    status_n = {r["status"]: r["n"] for r in rows(con, "SELECT status, count(*) n FROM zone_summary WHERE replaced_by IS NULL GROUP BY 1")}
    users_n = {r["status"]: r["u"] for r in rows(con, "SELECT status, sum(users)::BIGINT u FROM zone_summary WHERE current GROUP BY 1")}
    by_region = rows(con, """SELECT nuts AS code, nuts_name AS name, count(*) zones,
            count(*) FILTER (status = 'act') act, count(*) FILTER (status = 'watch') watch,
            count(*) FILTER (status = 'ok') ok, count(*) FILTER (status = 'unknown') unknown
        FROM zone_summary WHERE nuts IS NOT NULL AND replaced_by IS NULL GROUP BY ALL ORDER BY name""")
    act_drivers = rows(con, """SELECT en AS name, count(DISTINCT zone) AS zones FROM result WHERE open
                               GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 6""")
    files = []
    for y in _years_on_disk():
        m = json.loads(_raw_file(y).with_name(_raw_file(y).name + ".meta.json").read_text())
        files.append({"year": y, "heading": m.get("heading"), "url": m["url"], "vintage": m["vintage"], "fetched": m["fetched"]})
    latest = files[-1]
    meta = {
        "country": CC, "name": "Slovenia", "built": w["built"].isoformat(),
        "data_through": w["data_through"].isoformat(), "window_start": w["window_start"].isoformat(),
        "recent_start": w["recent_start"].isoformat(),
        "unit": "supply zone", "units": "supply zones",
        "status_rule": STATUS_RULE.format(since=w["window_start"].strftime("%-d %B %Y")),
        "sources": [
            {"name": "Monitoring pitne vode – rezultati (national drinking-water monitoring results, yearly files "
                     f"{files[0]['year']}–{latest['year']})",
             "publisher": "Nacionalni laboratorij za zdravje, okolje in hrano (NLZOH) and Nacionalni inštitut za javno "
                          "zdravje (NIJZ), for the Ministry of Health",
             "url": PAGE, "licence": "Reuse of public-sector information with attribution (ZDIJZ); NIJZ open data CC BY 4.0",
             "licence_url": "https://www.gov.si/teme/informacije-javnega-znacaja/",
             "attribution": f"Vir: NIJZ in NLZOH, Monitoring pitne vode (mpv.si); file “{latest['heading']}” of "
                            f"{latest['vintage']}. Water Atlas grouped the results per supply zone and added the status "
                            "rule; only these derived summaries are shown.",
             "retrieved": latest["fetched"]},
            {"name": "Same files: sampling-point coordinates, averaged to one rounded point per supply zone (map only)",
             "publisher": "NLZOH / NIJZ", "url": PAGE, "licence": "Reuse of public-sector information with attribution (ZDIJZ); NIJZ open data CC BY 4.0", "licence_url": "https://www.gov.si/teme/informacije-javnega-znacaja/",
             "attribution": "Vir: NIJZ in NLZOH, mpv.si. Individual sampling points are not published here.",
             "retrieved": latest["fetched"]},
            {"name": "Uredba o pitni vodi (Uradni list RS, št. 61/23 in 192/26), Priloga 1",
             "publisher": "Vlada Republike Slovenije, via PISRS",
             "url": "https://pisrs.si/pregledPredpisa?id=URED8706",
             "licence": "Public legal text", "licence_url": "https://pisrs.si/pregledPredpisa?id=URED8706",
             "attribution": "Limits quoted from Priloga 1, Deli A–C.", "retrieved": "2026-11-28"},
            {"name": "Register prostorskih enot: poštni okoliši and občine (postcode search only)",
             "publisher": "Geodetska uprava Republike Slovenije (GURS), via geohub.gov.si",
             "url": RPE_OPSI, "licence": "CC BY 4.0",
             "licence_url": "https://www.e-prostor.gov.si/en/access-to-geodetic-data/",
             "attribution": f"Geodetska uprava Republike Slovenije, Register prostorskih enot (poštni okoliši, občine), "
                            f"stanje {rpe_meta['vintage']}. Water Atlas matched postal areas to supply zones by "
                            "their sampling points.",
             "retrieved": rpe_meta["fetched"]},
        ],
        "files": files,
        "counts": {"zones": len(listed), "zones_tested": sum(1 for z in listed if z["current"]),
                   "zones_renumbered": len(zones) - len(listed),
                   "zones_no_point": sum(1 for z in listed if z["lon"] is None),
                   "samples": counts["n_samples"], "results": counts["n_results"],
                   "samples_nesk": counts["n_nesk"], "users_tested": counts["users_tested"],
                   **{f"status_{k}": v for k, v in sorted(status_n.items())},
                   **{f"users_{k}": v for k, v in sorted(users_n.items())}},
        "regions": [clean(r) for r in by_region],
        "act_drivers": act_drivers,
    }
    write(OUT_SI / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_SI.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_SI.rglob("*.json")) / 1e6
    print(f"  wrote {n} files ({size:.1f} MB) to {OUT_SI.relative_to(ROOT)}; {len(pages)} pages to pre-render; "
          f"map: {len(pts)} points, {(OUT_SI / 'map.geojson').stat().st_size / 1e3:.0f} kB")


def _zone_label(s: str) -> str:
    """Same as zoneName() in site/src/lib/intl/si.ts: title-case all-caps names."""
    if s != s.upper():
        return s
    return re.sub(r"(^|[\s\-/('’.,])([^\W\d_])", lambda m: m.group(1) + m.group(2).upper(), s.lower())


STATUS_RULE = (
    "The bottom line rests on the state monitoring results that NLZOH publishes for NIJZ, not on legal violations: "
    "Slovenia publishes no open register of those. Each sample carries NLZOH's verdict (compliant or not) and every "
    "measured value; we compare each value with its legal limit in the Drinking Water Decree (Uredba o pitni vodi, "
    "Annex 1) and look at every sample of the supply zone from {since} onwards (three years: small zones are sampled "
    "only once or twice a year). 'Needs attention' means that for at least one health-based parameter (Annex 1, "
    "parts A and B: E. coli, enterococci, nitrate, lead, arsenic, pesticides, PFAS and others) the zone's most recent "
    "result is above its legal limit, i.e. it has not yet been followed by a passing result. 'Worth knowing' means a "
    "health-based limit was exceeded earlier in the three years and later results passed, or a value was over a limit "
    "in a sample NLZOH still marked compliant (this happens for the herbicide breakdown product metolachlor ESA, "
    "probably under an official exemption the files do not record), or in the last 12 months "
    "indicator bacteria (coliforms, Clostridium perfringens, colony count at 36 °C) were found, or NLZOH marked a "
    "sample as non-compliant without a failing value we could identify. Other indicators (iron, manganese, pH, "
    "ammonium …) are listed on each page but do not change the bottom line. 'No concerns on record' means the zone "
    "was sampled in the three years and none of that happened. 'No recent tests' means no state monitoring sample "
    "in the three years. Limits that apply only from 1 January 2026 (PFAS, uranium, chlorate, chlorite, haloacetic "
    "acids, bisphenol A) are applied to samples from that date. A single sample is a test result, not a legal "
    "violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== si {step}", flush=True)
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

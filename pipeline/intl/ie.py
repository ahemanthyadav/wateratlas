"""Ireland: a report per public water supply zone.

Usage:  uv run python -m pipeline.intl.ie [--refresh]

fetch -> build -> check -> export, in one module (docs/INTERNATIONAL.md, docs/intl/ie.md).

Sources
  zones    Uisce Éireann "Water Supply Zones" workbook (CC BY 4.0), found on
           water.ie/open-data. 692 public zones with population.
  ral      EPA Remedial Action List, WFS layer EPA:DW_RAL (CC BY 4.0 on data.gov.ie),
           plus the EPA RAL page, read only for the date of the latest list.
  results  EPA yearly monitoring-results workbooks on SAFER-Data. These sit behind
           a CAPTCHA ("to prevent web-crawlers and web-bots from downloading"), so
           they are NOT downloaded here: save them by hand into
           data/raw/intl/ie/epa/ (any file name, .xlsx). Without them every zone
           not on the Remedial Action List is 'unknown'.

Published: site/static/v1/intl/ie/. The EPA's data usage policy
(https://gis.epa.ie/ContactUs/Policy) makes data produced by the EPA free to use
under CC BY 4.0 (checked 2026-11-28); results are shown as per-parameter summaries
per zone, and the sample-level data stays on SAFER-Data.
"""
from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, write
from ..fetch import UA, snapshot

CC = "ie"
RAW_IE = RAW / "intl" / CC
EPA_DIR = RAW_IE / "epa"
DB_IE = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_IE = OUT / "intl" / CC

OPEN_DATA_PAGE = "https://www.water.ie/open-data"
ZONES_FALLBACK = ("https://water.widen.net/content/use17tawmb/original/"
                  "Q1-2026-Public-Water-Supply-Zone-Information.xlsx")
RAL_WFS = ("https://gis.epa.ie/geoserver/EPA/ows?service=WFS&version=1.0.0&request=GetFeature"
           "&typeName=EPA:DW_RAL&outputFormat=application%2Fjson")
RAL_PAGE = "https://www.epa.ie/our-services/compliance--enforcement/drinking-water/remedial-action-list/"
RAL_DATASET = "https://data.gov.ie/dataset/environmental-protection-agency-remedial-action-list"
SAFER_LIST = ("https://eparesearch.epa.ie/safer/resourcelisting.jsp?oID=10206"
              "&username=EPA%20Drinking%20Water")
SAFER_2025 = "https://eparesearch.epa.ie/safer/iso19115/display?isoID=20267"
# Local authority boundaries for the map (Tailte Éireann, CC BY 4.0), generalised by the
# server (maxAllowableOffset, degrees) and paged: islands are separate features.
LA_LAYER = ("https://services-eu1.arcgis.com/FH5XCsx8rYXqnjF5/arcgis/rest/services/"
            "National_Statutory_Boundaries_-_Local_Authorities__Ungeneralised_-_2026/FeatureServer/3/query")
LA_DATASET = "https://data.gov.ie/dataset/local-authorities-national-statutory-boundaries-ungeneralised-20261"

WINDOW_YEARS = 3          # results window: the last three calendar years loaded
PUBLISH_VALUES = True     # publish the highest failing value per parameter (see docs/intl/ie.md)
ZONE_CODE = r"^[0-9]{4}PUB[0-9]{4}$"


# ---------------------------------------------------------------- fetch

def _get(url: str, dest: Path, force: bool) -> None:
    meta = dest.with_suffix(dest.suffix + ".meta.json")
    if dest.exists() and not force:
        print(f"[skip] {dest.relative_to(RAW)} already present")
    else:
        print(f"[get ] {url}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".part")
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
            modified = r.headers.get("Last-Modified")
            shutil.copyfileobj(r, f)
        tmp.replace(dest)  # new inode: earlier snapshots keep their bytes
        when = email.utils.parsedate_to_datetime(modified).date() if modified else dt.date.today()
        meta.write_text(json.dumps({"url": url, "vintage": when.isoformat(),
                                    "fetched": dt.date.today().isoformat()}))
    snapshot(f"intl-{CC}", dest, json.loads(meta.read_text())["vintage"])


def _get_la(dest: Path, force: bool) -> None:
    if dest.exists() and not force:
        print(f"[skip] {dest.relative_to(RAW)} already present")
    else:
        feats: list = []
        while True:
            q = urllib.parse.urlencode({"where": "1=1", "outFields": "ENG_NAME_VALUE", "outSR": 4326,
                                        "maxAllowableOffset": 0.002, "geometryPrecision": 5,
                                        "orderByFields": "OBJECTID", "resultOffset": len(feats), "f": "geojson"})
            page = json.loads(_page(f"{LA_LAYER}?{q}"))
            feats += page["features"]
            if not page.get("properties", {}).get("exceededTransferLimit") and not page.get("exceededTransferLimit"):
                break
        print(f"[get ] local authority boundaries: {len(feats):,} parts")
        tmp = dest.with_suffix(".part")
        tmp.write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
        tmp.replace(dest)
        dest.with_suffix(dest.suffix + ".meta.json").write_text(json.dumps(
            {"url": LA_LAYER, "vintage": dt.date.today().isoformat(), "fetched": dt.date.today().isoformat()}))
    snapshot(f"intl-{CC}", dest, json.loads(dest.with_suffix(dest.suffix + ".meta.json").read_text())["vintage"])


def _la_slug(council: str) -> str:
    """'CORK CITY COUNCIL' -> 'cork-city', 'LIMERICK CITY AND COUNTY COUNCIL' -> 'limerick',
    'DÚN LAOGHAIRE-RATHDOWN COUNTY COUNCIL' -> 'dun-laoghaire-rathdown' (the zone file's slugs)."""
    import unicodedata
    n = unicodedata.normalize("NFKD", council).encode("ascii", "ignore").decode().lower().strip()
    n = re.sub(r" city and county council$| county council$", "", n)
    n = re.sub(r" city council$", " city", n)
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")


def _page(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def fetch(force: bool = False) -> None:
    RAW_IE.mkdir(parents=True, exist_ok=True)
    zones = RAW_IE / "zones.xlsx"
    if force or not zones.exists():
        # The open-data page links a viewer URL; the file itself is under /content/<id>/original/.
        m = re.search(r"https://water\.widen\.net/view/pdf/(\w+)/([^\"?]*Supply-Zone[^\"?]*\.xlsx)",
                      _page(OPEN_DATA_PAGE))
        url = f"https://water.widen.net/content/{m[1]}/original/{m[2]}" if m else ZONES_FALLBACK
        _get(url, zones, True)
    else:
        _get(ZONES_FALLBACK, zones, False)
    _get(RAL_WFS, RAW_IE / "ral.json", force)
    _get_la(RAW_IE / "la_boundaries.geojson", force)

    ral_list = RAW_IE / "ral_list.json"
    if force or not ral_list.exists():
        m = re.search(r"remedial-action-list-(q[1-4])-of-(\d{4})", _page(RAL_PAGE), re.I)
        ral_list.write_text(json.dumps({"list": f"{m[1].upper()} {m[2]}" if m else None,
                                        "checked": dt.date.today().isoformat()}))

    files = sorted(EPA_DIR.glob("*.xlsx"))
    for f in files:
        vintage = dt.date.fromtimestamp(f.stat().st_mtime).isoformat()
        snapshot(f"intl-{CC}", f, vintage)
    if not files:
        print(f"\n  EPA results not found in {EPA_DIR.relative_to(ROOT)}/.\n"
              f"  They are behind a CAPTCHA, so download them by hand from {SAFER_LIST}\n"
              "  (one .xlsx per year, the last three years) and run again. Until then every\n"
              "  zone not on the Remedial Action List is 'unknown'.\n")


# ---------------------------------------------------------------- results workbooks

def _sheets(path: Path) -> dict[str, str]:
    """Sheet name -> its used range ("A1:Q52000"). read_xlsx would otherwise take the
    width from the first row, which in these workbooks can be a one-cell title."""
    out = {}
    with zipfile.ZipFile(path) as z:
        wb = z.read("xl/workbook.xml").decode("utf-8")
        rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8")
        targets = {m[1]: m[2] for m in re.finditer(r'<Relationship\b[^>]*?Id="([^"]+)"[^>]*?Target="([^"]+)"', rels)}
        targets |= {m[2]: m[1] for m in re.finditer(r'<Relationship\b[^>]*?Target="([^"]+)"[^>]*?Id="([^"]+)"', rels)}
        for tag in re.findall(r"<sheet\b[^>]*>", wb):
            name = html.unescape(re.search(r'\bname="([^"]+)"', tag)[1])
            rid = re.search(r'\br:id="([^"]+)"', tag)
            target = targets.get(rid[1], "") if rid else ""
            member = target.lstrip("/") if target.startswith("/") else "xl/" + target
            ref = None
            if member in z.namelist():
                with z.open(member) as f:
                    m = re.search(rb'<dimension ref="([A-Z]+[0-9]+:[A-Z]+[0-9]+)"', f.read(8192))
                    ref = m[1].decode() if m else None
            out[name] = ref or "A1:AZ1048576"
    return out


def _q(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def _pick(headers: dict[str, str], include: str, exclude: str = r"$^", used=()) -> str | None:
    for col, h in headers.items():
        if col not in used and re.search(include, h, re.I) and not re.search(exclude, h, re.I):
            return col
    return None


def _date_sql(col: str) -> str:
    c = f'trim("{col}")'
    return (f"coalesce(TRY_CAST({c} AS DATE), TRY_CAST(TRY_CAST({c} AS TIMESTAMP) AS DATE), "
            f"TRY_STRPTIME({c}, '%d/%m/%Y')::DATE, TRY_STRPTIME({c}, '%d/%m/%Y %H:%M:%S')::DATE, "
            f"TRY_STRPTIME({c}, '%d/%m/%Y %H:%M')::DATE, TRY_STRPTIME({c}, '%d-%b-%Y')::DATE, "
            f"DATE '1899-12-30' + TRY_CAST(floor(TRY_CAST({c} AS DOUBLE)) AS INTEGER))")


def _num_sql(col: str | None) -> str:
    if not col:
        return "NULL::DOUBLE"
    return f"""TRY_CAST(replace(trim("{col}"), ',', '') AS DOUBLE)"""


def _unit_sql(col: str | None) -> str:
    """The EPA files mix 'ug/l', 'µg/l' and a mis-encoded 'Âµg/l', and write bacterial
    counts as a bare '100ml' (meaning per 100 ml)."""
    if not col:
        return "NULL"
    u = f"""nullif(replace(trim("{col}"), 'Â', ''), '')"""
    return (f"CASE {u} WHEN 'ug/l' THEN 'µg/l' WHEN '100ml' THEN 'per 100 ml' "
            f"WHEN '1ml' THEN 'per ml' ELSE {u} END")


def _load_sheet(con, path: Path, sheet: str, ref: str) -> int:
    """Insert one sheet's public-zone result lines into ie_sample. Returns the row count,
    or -1 when the sheet does not look like a results or exceedance sheet."""
    if ref.split(":")[0] != "A1":
        ref = "A1:" + ref.split(":")[1]
    src = (f"read_xlsx({_q(str(path))}, sheet = {_q(sheet)}, header = false, all_varchar = true, "
           f"range = {_q(ref)}, stop_at_empty = false)")
    try:
        rel = con.sql(f"SELECT * FROM {src} LIMIT 400")
    except duckdb.Error as e:
        print(f"    skip sheet {sheet!r}: {e}")
        return -1
    cols, top = rel.columns, rel.fetchall()

    # The header is the first row with at least three header-like cells.
    hdr = next((r for r in top[:40] if sum(bool(v and re.search(
        r"parameter|result|date|code|unit|supply|scheme|zone", v, re.I)) for v in r) >= 3), None)
    if hdr is None:
        return -1
    headers = {c: (v or "").strip() for c, v in zip(cols, hdr)}
    # The zone code column is found from its values, whatever its header says. Private
    # supplies (…PRI…) count here because the 2025 file lists them first; only public
    # zones are inserted below.
    any_code = ZONE_CODE.replace("PUB", "(PUB|PRI)")
    codes = {c: sum(bool(r[i] and re.match(any_code, r[i].strip())) for r in top) for i, c in enumerate(cols)}
    code = max(codes, key=codes.get)
    if codes[code] == 0:
        return -1
    used = {code}
    param = _pick(headers, r"parameter|determinand|analyte", r"unit|value|type|group|code|limit|parametric", used)
    used.add(param)
    date = _pick(headers, r"sample.*date|date.*sample", used=used) or _pick(headers, r"date", used=used)
    used.add(date)
    value = (_pick(headers, r"result", r"unit|parametric|limit|date|exceed|complian", used)
             or _pick(headers, r"value", r"unit|parametric|limit|date|pv", used))
    used.add(value)
    unit = _pick(headers, r"unit", used=used)
    used.add(unit)
    limit = _pick(headers, r"parametric|limit|^pv\b|standard", r"exceed", used)
    used.add(limit)
    flag = _pick(headers, r"exceed|complian|pass|fail|breach", used=used)
    if not (param and date and value):
        print(f"    skip sheet {sheet!r}: no parameter/date/result columns in {list(headers.values())}")
        return -1
    role = "exceedances" if re.search(r"exceed", sheet, re.I) else "results"
    if role == "results" and re.search(r"summary|invalid|type|scheme", sheet, re.I):
        return -1

    if role == "exceedances":
        over = "TRUE"
    else:
        cmp = f"{_num_sql(value)} > {_num_sql(limit)}" if limit else "NULL"
        over = (f"""CASE WHEN lower(trim("{flag}")) IN ('yes','y','true','1','fail','failed','exceed','exceeded',
                           'exceedance','non-compliant','noncompliant','non compliant','x','breach') THEN TRUE
                         WHEN lower(trim("{flag}")) IN ('no','n','false','0','pass','passed','compliant','ok') THEN FALSE
                         ELSE {cmp} END""" if flag else cmp)
    con.execute(f"""
        INSERT INTO ie_sample
        SELECT trim("{code}"), {_date_sql(date)}, replace(trim("{param}"), 'Â', ''), {_num_sql(value)}, trim("{value}"),
               {_unit_sql(unit)}, {_num_sql(limit)}, {over},
               {_q(role)}, {_q(path.name)}
        FROM {src}
        WHERE regexp_matches(trim("{code}"), {_q(ZONE_CODE)}) AND "{param}" IS NOT NULL""")
    n = con.execute(f"SELECT count(*) FROM ie_sample WHERE file = {_q(path.name)} AND source = {_q(role)}").fetchall()[0][0]
    print(f"    {path.name} / {sheet}: {role}, columns code={headers[code]!r} parameter={headers[param]!r} "
          f"date={headers[date]!r} result={headers[value]!r} unit={headers.get(unit)!r} "
          f"limit={headers.get(limit)!r} flag={headers.get(flag)!r}")
    return n


def load_results(con) -> list[str]:
    files = sorted(EPA_DIR.glob("*.xlsx"))
    for f in files:
        loaded = [s for s, ref in _sheets(f).items() if _load_sheet(con, f, s, ref) >= 0]
        if not loaded:
            raise SystemExit(f"No results or exceedance sheet recognised in {f}. "
                             "Add its column names to _load_sheet in pipeline/intl/ie.py.")
    if files and not con.execute("SELECT count(*) FROM ie_sample WHERE sample_date IS NOT NULL").fetchall()[0][0]:
        raise SystemExit("EPA workbooks found but no dated public-zone results were read; check the date column.")
    return [f.name for f in files]


# ---------------------------------------------------------------- build

def connect(read_only: bool = False):
    DB_IE.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_IE), read_only=read_only)
    con.execute("INSTALL excel; LOAD excel;")
    return con


def build() -> None:
    if DB_IE.exists():
        DB_IE.unlink()
    con = connect()
    zones = RAW_IE / "zones.xlsx"
    run(con, "intl/ie/01_zone", zones=zones)
    run(con, "intl/ie/02_ral", ral=RAW_IE / "ral.json")
    run(con, "intl/ie/03_sample")
    files = load_results(con)

    last = con.execute("SELECT max(sample_date) FROM ie_sample WHERE sample_date <= current_date").fetchall()[0][0]
    if last:
        window_start = dt.date(last.year - WINDOW_YEARS + 1, 1, 1)
        recent_start = last - dt.timedelta(days=365)
    else:  # no results: empty window
        last = window_start = recent_start = dt.date(1900, 1, 1)
    params = dict(window_start=window_start, recent_start=recent_start, data_through=last)
    run(con, "intl/ie/04_param", **params)
    run(con, "intl/ie/05_zone_summary", **params)

    pop_col = next(c for c in con.sql(f"SELECT * FROM read_xlsx({_q(str(zones))}, all_varchar = true) LIMIT 0").columns
                   if c.lower().startswith("population"))
    m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", pop_col)
    ral_list = json.loads((RAW_IE / "ral_list.json").read_text()) if (RAW_IE / "ral_list.json").exists() else {}
    meta = {
        "results_loaded": str(bool(files)),
        "results_files": ", ".join(files),
        "window_start": window_start.isoformat() if files else "",
        "recent_start": recent_start.isoformat() if files else "",
        "data_through": last.isoformat() if files else "",
        "pop_asof": f"{m[3]}-{m[2]}-{m[1]}" if m else "",
        "ral_list": ral_list.get("list") or "",
        "zones_vintage": json.loads((RAW_IE / "zones.xlsx.meta.json").read_text())["vintage"],
        "ral_vintage": json.loads((RAW_IE / "ral.json.meta.json").read_text())["fetched"],
    }
    con.execute("CREATE OR REPLACE TABLE meta (key VARCHAR PRIMARY KEY, value VARCHAR)")
    con.executemany("INSERT INTO meta VALUES (?, ?)", list(meta.items()))
    con.close()


# ---------------------------------------------------------------- checks

INF = float("inf")
CHECKS = [
    ("zone code is unique", "SELECT count(*) - count(DISTINCT code) FROM ie_zone", 0, 0),
    ("zone codes look like EDEN public codes", f"SELECT count(*) FROM ie_zone WHERE NOT regexp_matches(code, '{ZONE_CODE}')", 0, 0),
    ("public supply zones loaded", "SELECT count(*) FROM ie_zone", 650, 750),
    ("people on public supplies (millions)", "SELECT sum(pop) / 1e6 FROM ie_zone", 3.5, 4.6),
    ("zones with a population", "SELECT 100.0 * count(pop) / count(*) FROM ie_zone", 99, 100),
    ("local authority areas", "SELECT count(DISTINCT la) FROM ie_zone", 31, 31),
    ("Dublin City zone 1 (Ballymore) is present", "SELECT count(*) FROM ie_zone WHERE code = '0700PUB1001'", 1, 1),
    ("Remedial Action List entries", "SELECT count(*) FROM ie_ral", 10, 120),
    ("every RAL entry matches a zone", "SELECT count(*) FROM ie_ral WHERE code NOT IN (SELECT code FROM ie_zone)", 0, 0),
    ("every RAL entry has a reason", "SELECT count(*) FROM ie_ral WHERE len(reasons) = 0", 0, 0),
    ("summary covers every zone", "SELECT (SELECT count(*) FROM ie_zone) - (SELECT count(*) FROM ie_zone_summary)", 0, 0),
    ("status is act / watch / ok / unknown", "SELECT count(*) FROM ie_zone_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every RAL zone is act", "SELECT count(*) FROM ie_zone_summary WHERE on_ral AND status <> 'act'", 0, 0),
    ("no zone with results is unknown", "SELECT count(*) FROM ie_zone_summary WHERE n_days > 0 AND status = 'unknown'", 0, 0),
    ("unknown means no results", "SELECT count(*) FROM ie_zone_summary WHERE n_days = 0 AND status NOT IN ('unknown', 'act')", 0, 0),
]
# Only when the EPA workbooks are loaded.
RESULT_CHECKS = [
    ("results dated in the window", "SELECT count(*) FROM ie_result WHERE sample_date > current_date", 0, 0),
    ("zones with results in the window (%)", "SELECT 100.0 * count(*) FILTER (n_days > 0) / count(*) FROM ie_zone_summary", 90, 100),
    ("Dublin City zone 1 has results", "SELECT n_days FROM ie_zone_summary WHERE code = '0700PUB1001'", 1, INF),
    ("lead and E. coli both recognised", "SELECT count(DISTINCT grp) FROM ie_param_class WHERE grp IN ('lead', 'microbes')", 2, 2),
    # EPA 2025 report, Appendix B: lead failed in 27 of 690 monitored zones in 2025.
    ("zones with a lead failure in the latest year (EPA: 27 in 2025)",
     "SELECT count(DISTINCT code) FROM ie_result WHERE grp = 'lead' AND over AND year(sample_date) = (SELECT max(year(sample_date)) FROM ie_result)", 10, 60),
    ("zones needing attention (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM ie_zone_summary", 3, 35),
    ("zones with no concerns (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM ie_zone_summary", 20, 97),
]


def check() -> bool:
    con = connect(read_only=True)
    loaded = con.execute("SELECT value FROM meta WHERE key = 'results_loaded'").fetchall()[0][0] == "True"
    checks = CHECKS + (RESULT_CHECKS if loaded else [
        ("without EPA results only RAL zones have a status",
         "SELECT count(*) FROM ie_zone_summary WHERE status NOT IN ('unknown', 'act') OR (status = 'act') <> on_ral", 0, 0)])
    failed = 0
    for name, sql, lo, hi in checks:
        v = con.execute(sql).fetchall()[0][0]
        ok = v is not None and lo <= v <= hi
        failed += not ok
        shown = f"{v:,.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else v
        print(f"  {'ok  ' if ok else 'FAIL'} {name}: {shown}" + ("" if ok else f"  (expected {lo}..{hi})"))
    if not loaded:
        print("  (EPA results not loaded: result checks skipped)")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

STATUS_RULE = (
    "The bottom line for each public supply zone rests on two EPA records. “Needs attention”: the zone is on the "
    "EPA’s current Remedial Action List, which means the EPA requires Uisce Éireann to fix a problem with it, or a "
    "health-based parameter (such as E. coli, lead, trihalomethanes, nitrate or a pesticide) failed its legal limit "
    "in the last 12 months of EPA results and no later test of that parameter in the zone passed. “Worth knowing”: "
    "a health-based failure earlier in the last three years of results, or one since followed by a passing test, or "
    "a failure of an indicator parameter only (such as colour, turbidity or aluminium), which is a quality check, "
    "not a health limit. “No concerns on record”: tested in the window and nothing above. “No recent tests”: no "
    "EPA result for the zone in the window, or the results are not in this build; this is never shown as no "
    "concerns. A failed test is a finding, not a legal violation."
)

GROUP_ORDER = ["microbes", "lead", "dbp", "nitrate", "pfas", "pesticides", "chemical", "indicator"]


def _export_map(las: dict[str, dict]) -> None:
    """map.geojson: one feature per local authority, with the share of people on public
    supplies whose zone needs attention."""
    src = RAW_IE / "la_boundaries.geojson"
    if not src.exists():
        print("  [warn] no local authority boundaries; map.geojson not written")
        return
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    parts = con.execute(f"""SELECT ENG_NAME_VALUE, ST_AsGeoJSON(ST_Union_Agg(ST_MakeValid(geom)))
                            FROM ST_Read('{src}') GROUP BY 1""").fetchall()
    feats, missing = [], []
    for council, geom in parts:
        la = las.get(_la_slug(council))
        if not la:
            missing.append(council)
            continue
        act = la["people"].get("act", 0)
        feats.append({"type": "Feature", "geometry": json.loads(geom), "properties": clean({
            "id": la["slug"], "name": la["name"], "pop": la["pop"], "zones": len(la["zones"]),
            "zones_act": la["n"].get("act", 0),
            "act_pct": round(100 * act / la["pop"], 1) if la["pop"] else None})})
    if missing or len(feats) != len(las):
        raise SystemExit(f"map: boundaries not matched to local authorities: {missing}; "
                         f"{len(feats)} of {len(las)} matched")
    write(OUT_IE / "map.geojson", {"type": "FeatureCollection", "features": feats})


def export() -> None:
    con = connect(read_only=True)
    meta_kv = dict(con.execute("SELECT key, value FROM meta").fetchall())
    loaded = meta_kv["results_loaded"] == "True"
    if OUT_IE.exists():
        shutil.rmtree(OUT_IE)

    zones = rows(con, "SELECT * FROM ie_zone_summary ORDER BY code")
    params: dict[str, list] = {}
    for r in rows(con, f"""SELECT * FROM ie_zone_param
            ORDER BY code, array_position({GROUP_ORDER}, grp), CASE state WHEN 'act' THEN 0 WHEN 'watch' THEN 1 ELSE 2 END,
                     parameter"""):
        params.setdefault(r["code"], []).append(clean({
            "parameter": r["parameter"], "group": r["grp"], "health": r["health"],
            "n": r["n_days"], "n_over": r["n_over"], "first": r["first_date"], "last": r["last_date"],
            "last_over": r["last_over"], "last_pass": r["last_pass"],
            "worst": r["worst"] if PUBLISH_VALUES else None,
            "worst_date": r["worst_date"] if PUBLISH_VALUES else None,
            "unit": r["unit"], "limit": r["limit_value"], "resolved": r["n_over"] > 0 and not r["unresolved"],
            "state": r["state"],
        }))

    def ral(z: dict) -> dict | None:
        if not z["on_ral"]:
            return None
        return clean({"name": z["ral_name"], "reasons": z["ral_reasons"], "action": z["ral_action"],
                      "due": z["ral_due"], "pop": z["ral_pop"]})

    def head(z: dict) -> dict:
        return clean({"code": z["code"], "name": z["name"], "pop": z["pop"], "status": z["status"],
                      "ral": bool(z["on_ral"]), "act_groups": z["act_groups"]})

    for z in zones:
        write(OUT_IE / "zone" / f"{z['code']}.json", clean({
            "code": z["code"], "name": z["name"], "la": z["la"], "la_slug": z["la_slug"], "county": z["county"],
            "wrz": z["wrz"], "pop": z["pop"], "status": z["status"], "ral": ral(z),
            "n_days": z["n_days"], "first": z["first_date"], "last": z["last_date"],
            "act_groups": z["act_groups"], "health_over_groups": z["health_over_groups"],
            "n_indicator_over": z["n_indicator_over"],
            "params": params.get(z["code"]),
        }))

    las: dict[str, dict] = {}
    for z in zones:
        la = las.setdefault(z["la_slug"], {"slug": z["la_slug"], "name": z["la"], "county": z["county"],
                                          "zones": [], "pop": 0, "n": {}, "people": {}})
        la["zones"].append(head(z))
        la["pop"] += z["pop"] or 0
        la["n"][z["status"]] = la["n"].get(z["status"], 0) + 1
        la["people"][z["status"]] = la["people"].get(z["status"], 0) + (z["pop"] or 0)
    for la in las.values():
        la["zones"].sort(key=lambda x: -(x.get("pop") or 0))
        write(OUT_IE / "county" / f"{la['slug']}.json", la)

    _export_map(las)

    write(OUT_IE / "overview.json", {
        "las": sorted(({k: v for k, v in la.items() if k != "zones"} for la in las.values()), key=lambda x: x["name"]),
        "ral": [dict(head(z), la=z["la"], reasons=z["ral_reasons"], due=z["ral_due"])
                for z in sorted(zones, key=lambda x: -(x["pop"] or 0)) if z["on_ral"]],
    })

    write(OUT_IE / "search.json",
          [{"id": z["code"], "name": z["name"], "kind": "zone", "sub": z["la"]} for z in zones]
          + [{"id": la["slug"], "name": la["name"], "kind": "county", "sub": "Local authority area"}
             for la in sorted(las.values(), key=lambda x: x["name"])])
    write(OUT_IE / "prerender.json",
          ["/ie"] + [f"/ie/county/{s}" for s in sorted(las)] + [f"/ie/zone/{z['code']}" for z in zones])

    counts = con.execute("""SELECT count(*), sum(pop), count(*) FILTER (on_ral),
            count(*) FILTER (status='act'), count(*) FILTER (status='watch'), count(*) FILTER (status='ok'),
            count(*) FILTER (status='unknown'),
            sum(pop) FILTER (status='act'), sum(pop) FILTER (status='watch'), sum(pop) FILTER (status='ok'),
            sum(pop) FILTER (status='unknown'), count(*) FILTER (n_days > 0) FROM ie_zone_summary""").fetchall()[0]
    keys = ["zones", "people", "ral", "act", "watch", "ok", "unknown",
            "people_act", "people_watch", "people_ok", "people_unknown", "zones_tested"]
    n_results = con.execute("SELECT count(*) FROM ie_result").fetchall()[0][0]
    today = dt.date.today().isoformat()
    sources = [
        {"name": "Water Supply Zones", "publisher": "Uisce Éireann", "url": OPEN_DATA_PAGE,
         "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
         "attribution": "Copyright Uisce Éireann. Source: water.ie. This data is published under a Creative Commons "
                        "Attribution 4.0 International (CC BY 4.0). Uisce Éireann does not accept any liability "
                        "whatsoever for any error or omission in the data, their availability, or for any loss or "
                        "damage arising from their use. Modified: converted to JSON and joined with EPA records.",
         "retrieved": meta_kv["zones_vintage"]},
        {"name": "Remedial Action List" + (f" ({meta_kv['ral_list']})" if meta_kv["ral_list"] else ""),
         "publisher": "Environmental Protection Agency (EPA)", "url": RAL_PAGE,
         "licence": "CC BY 4.0", "licence_url": RAL_DATASET,
         "attribution": "Contains EPA Remedial Action List data (EPA:DW_RAL), Environmental Protection Agency, "
                        "licensed under CC BY 4.0.",
         "retrieved": meta_kv["ral_vintage"]},
        {"name": "Local Authorities – National Statutory Boundaries 2026 (map only)",
         "publisher": "Tailte Éireann", "url": LA_DATASET,
         "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
         "attribution": "© Tailte Éireann. Generalised for the map.", "retrieved": today},
        {"name": "Drinking Water Monitoring Results and Water Supply Details for Ireland",
         "publisher": "Environmental Protection Agency (EPA), SAFER-Data", "url": SAFER_LIST,
         "licence": "CC BY 4.0 (EPA data usage policy: data produced by the EPA is free to use under CC BY 4.0)", "licence_url": "https://gis.epa.ie/ContactUs/Policy",
         "attribution": "Water_Team, E. “Drinking Water Monitoring Results and Water Supply Details for Ireland”. "
                        "Secure Archive For Environmental Research Data (SAFER), Environmental Protection Agency "
                        "Ireland. Water Atlas publishes only per-parameter summaries derived from these results.",
         "retrieved": meta_kv["results_files"] or "not loaded in this build"},
    ]
    write(OUT_IE / "meta.json", clean({
        "country": CC, "name": "Ireland", "built": today,
        "data_through": meta_kv["data_through"][:7] if loaded else meta_kv["ral_list"],
        "unit": "public supply zone", "units": "public supply zones",
        "status_rule": STATUS_RULE,
        "results_loaded": loaded,
        "window_start": meta_kv["window_start"], "recent_start": meta_kv["recent_start"],
        "results_through": meta_kv["data_through"],
        "pop_asof": meta_kv["pop_asof"], "ral_list": meta_kv["ral_list"],
        "groups": GROUP_ORDER,
        "sources": sources,
        "counts": dict(zip(keys, counts)) | {"result_days": n_results},
    }) | {"counts": dict(zip(keys, (c or 0 for c in counts))) | {"result_days": n_results}})
    con.close()
    print(f"  wrote {len(zones)} zones, {len(las)} local authorities -> {OUT_IE}")


def main(argv: list[str]) -> None:
    steps = [("fetch", lambda: fetch("--refresh" in argv)), ("build", build), ("check", check), ("export", export)]
    for name, fn in steps:
        print(f"\n== ie: {name}", flush=True)
        if fn() is False:
            sys.exit(f"\n{name} failed; nothing was exported.")


if __name__ == "__main__":
    main(sys.argv[1:])

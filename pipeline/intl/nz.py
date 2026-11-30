"""New Zealand: a report per registered drinking-water supply, from the regulator's
compliance records.

Usage:  uv run python -m pipeline.intl.nz [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Sources (docs/intl/nz.md)
  dwrr     Water Services Authority – Taumata Arowai, "Drinking Water Regulation
           Report 2025" unit-record data on data.govt.nz (CC BY 4.0): the CSV zip
           with the supply summary (all 1,595 registered supplies) and the DWQAR
           rules performance (council and government supplies). data.govt.nz sits
           behind a bot check (Imperva) that answers scripted requests with an
           HTML page, so the fetch step tries the download and, when it gets HTML,
           keeps the copy already in data/raw/intl/nz/ or explains how to save it
           by hand from a browser.
  regions  Stats NZ Regional Council 2025 boundaries (CC BY 4.0), from Stats NZ's
           ArcGIS feature service, generalised by the server. Map only. These are
           the legal boundaries, which run 12 nautical miles out to sea; the
           coast-clipped version is on Stats NZ Datafinder, which needs an account
           (docs/intl/nz.md, owner actions).

There are no test results: the bottom line rests on the regulator's records
(advisories, notifications, treatment barriers, rules performance). The rule is
in pipeline/sql/intl/nz/03_supply_summary.sql.
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, round_coords, write
from ..fetch import UA, snapshot

CC = "nz"
YEAR = 2025                                   # DWRR reporting year (calendar year)
RAW_NZ = RAW / "intl" / CC
DB_NZ = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_NZ = OUT / "intl" / CC

DATASET_PAGE = f"https://catalogue.data.govt.nz/dataset/drinking-water-regulation-report-{YEAR}"
PACKAGE_API = f"https://catalogue.data.govt.nz/api/3/action/package_show?id=drinking-water-regulation-report-{YEAR}"
CSV_ZIP_URL = ("https://catalogue.data.govt.nz/dataset/5278bdbb-c9c0-49de-9b85-0a65e82ec795/resource/"
               "7a34e341-49bf-448e-94fb-d7eeb458881a/download/dwrr-2025-csv-files.zip")
CSV_ZIP = RAW_NZ / f"dwrr-{YEAR}-csv-files.zip"
PACKAGE = RAW_NZ / f"dwrr-{YEAR}-package.json"
REPORT_PAGE = "https://www.taumataarowai.govt.nz/about-us/reports-and-publications/water-services-insights-and-performance"
REPORT_PDF = ("https://www.taumataarowai.govt.nz/assets/Uploads/Network-Performance/"
              f"Drinking-Water-Regulation-Report-{YEAR}.pdf")

STATSNZ = "https://services2.arcgis.com/vKb0s8tBIA3bdocZ/arcgis/rest/services"
REGIONS_LAYER = f"{STATSNZ}/Regional_Council_2025/FeatureServer/0/query"
REGIONS_PAGE = "https://maps-by-statsnz.hub.arcgis.com/datasets/e83157765acf4fca90a255888a368182"

SUPPLY_ID = r"^[A-Z0-9]{3,4}[0-9]{3}$"  # e.g. AUC003, WC00512, 6TO001


# ---------------------------------------------------------------- fetch

def _download(url: str) -> tuple[bytes, str | None]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read(), r.headers.get("Content-Type")


def _save(dest: Path, data: bytes, url: str, vintage: str) -> None:
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.write_bytes(data)
    tmp.replace(dest)  # new inode: earlier snapshots keep their bytes
    dest.with_suffix(dest.suffix + ".meta.json").write_text(json.dumps(
        {"url": url, "vintage": vintage, "fetched": dt.date.today().isoformat()}))


def _meta(dest: Path) -> dict:
    return json.loads(dest.with_suffix(dest.suffix + ".meta.json").read_text())


def _fetch_dwrr(force: bool) -> None:
    if CSV_ZIP.exists() and not force:
        print(f"[skip] {CSV_ZIP.relative_to(RAW)} already present")
    else:
        print(f"[get ] {CSV_ZIP_URL}")
        vintage = dt.date.today().isoformat()
        try:
            pkg, _ = _download(PACKAGE_API)
            res = json.loads(pkg)["result"]
            PACKAGE.write_bytes(pkg)
            zipped = next(r for r in res["resources"] if r["url"].endswith(".zip"))
            url, vintage = zipped["url"], (zipped.get("last_modified") or zipped["created"])[:10]
            data, _ = _download(url)
        except (OSError, ValueError, StopIteration, KeyError) as e:
            data, url = b"", CSV_ZIP_URL
            print(f"  data.govt.nz did not answer with data ({type(e).__name__}: {e})")
        if data[:2] == b"PK":
            _save(CSV_ZIP, data, url, vintage)
        elif CSV_ZIP.exists():
            print("  data.govt.nz returned its bot-check page instead of the file; keeping the copy on disk.")
        else:
            sys.exit(
                f"\n  data.govt.nz returned its bot-check page instead of the file.\n"
                f"  Open {DATASET_PAGE} in a browser, download 'DWRR {YEAR} CSV files' (.zip)\n"
                f"  and save it as {CSV_ZIP.relative_to(ROOT)}, then run again.\n")
    if not CSV_ZIP.with_suffix(".zip.meta.json").exists():
        vintage = dt.date.fromtimestamp(CSV_ZIP.stat().st_mtime).isoformat()
        CSV_ZIP.with_suffix(".zip.meta.json").write_text(json.dumps(
            {"url": CSV_ZIP_URL, "vintage": vintage, "fetched": vintage}))
    snapshot(f"intl-{CC}", CSV_ZIP, _meta(CSV_ZIP)["vintage"])


def _fetch_layer(layer: str, fields: str, dest: Path, force: bool) -> None:
    if dest.exists() and not force:
        print(f"[skip] {dest.relative_to(RAW)} already present")
    else:
        q = urllib.parse.urlencode({"where": "1=1", "outFields": fields, "outSR": 4326,
                                    "maxAllowableOffset": 0.004, "geometryPrecision": 5,
                                    "returnExceededLimitFeatures": "true", "f": "geojson"})
        print(f"[get ] {layer}")
        data, _ = _download(f"{layer}?{q}")
        d = json.loads(data)
        if d.get("exceededTransferLimit") or d.get("properties", {}).get("exceededTransferLimit"):
            raise SystemExit(f"{layer}: transfer limit exceeded; page the query")
        _save(dest, data, layer, dt.date.today().isoformat())
    snapshot(f"intl-{CC}", dest, _meta(dest)["vintage"])


def fetch(refresh: bool = False) -> None:
    RAW_NZ.mkdir(parents=True, exist_ok=True)
    _fetch_dwrr(refresh)
    _fetch_layer(REGIONS_LAYER, "REGC2025_V1_00,REGC2025_V1_00_NAME", RAW_NZ / "regions.geojson", refresh)


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_NZ.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_NZ), read_only=read_only)


def build() -> None:
    if not CSV_ZIP.exists():
        sys.exit("no raw files: run the fetch step first")
    tmp = RAW_NZ / "_extract"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    with zipfile.ZipFile(CSV_ZIP) as z:
        names = {n.rsplit("/", 1)[-1]: n for n in z.namelist() if n.endswith(".csv")}
        summary = next(n for n in names if "Supply Summary" in n and "release data" in n)
        rules = next(n for n in names if "Detailed Data" in n and "release data" in n)
        for n in (summary, rules):
            target = (tmp / n).resolve()
            target.write_bytes(z.read(names[n]))
    DB_NZ.unlink(missing_ok=True)
    con = connect()
    run(con, "intl/nz/01_load", year=YEAR, summary=tmp / summary, rules=tmp / rules)
    run(con, "intl/nz/02_supply")
    run(con, "intl/nz/03_supply_summary", year=YEAR)
    con.execute("DROP TABLE supply_raw; DROP TABLE rules_raw;")
    con.close()
    shutil.rmtree(tmp)


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("supply id is unique", "SELECT count(*) - count(DISTINCT id) FROM supply_summary", 0, 0),
    ("supply ids look like register ids", f"SELECT count(*) FROM supply_summary WHERE NOT regexp_matches(id, '{SUPPLY_ID}')", 0, 0),
    # DWRR 2025: "575 suppliers that own and operate 1,595 drinking water supplies".
    ("registered supplies (DWRR 2025: 1,595)", "SELECT count(*) FROM supply_summary", 1500, 1700),
    ("suppliers (DWRR 2025: 575)", "SELECT count(DISTINCT supplier) FROM supply_summary", 500, 650),
    ("supplies in the rules file (DWRR 2025: 1,020)", "SELECT count(*) FROM supply_summary WHERE in_rules", 900, 1100),
    ("private and community supplies are not in the rules file", "SELECT count(*) FROM supply_summary WHERE private AND in_rules", 0, 0),
    ("every supply has a region", "SELECT count(*) FROM supply_summary WHERE region IS NULL", 0, 0),
    ("regions with supplies", "SELECT count(DISTINCT region) FROM supply_summary", 16, 17),
    ("people served (millions; DWRR 2025: about 4.5)", "SELECT sum(pop) / 1e6 FROM supply_summary", 4.0, 5.0),
    ("rules verdict wording all recognised", "SELECT count(*) FROM rules_unrecognised", 0, 0),
    ("register flags all recognised",
     "SELECT count(*) FROM supply_summary WHERE protozoa_barrier IS NULL OR bacteria_barrier IS NULL OR residual_barrier IS NULL OR dwsp IS NULL", 0, 0),
    # DWRR 2025, Tables 8 and 10: 221 laboratory E. coli notifications; 296 chemical MAV notifications.
    ("laboratory E. coli notifications (DWRR 2025: 221)", "SELECT sum(n_lab_ecoli) FROM supply_summary", 221, 221),
    ("laboratory chemical MAV notifications (DWRR 2025: 296)", "SELECT sum(n_lab_chem) FROM supply_summary", 296, 296),
    ("supplies whose named chemical counts exceed the total (2025: 3)", "SELECT count(*) FROM supply_summary WHERE chem_overlap", 0, 10),
    # DWRR 2025, p. 35 and Table 14.
    ("Norsewood (NOR002): 16 manganese notifications", "SELECT n_manganese FROM supply_summary WHERE id = 'NOR002'", 16, 16),
    ("Milton (MIL001): 18 manganese notifications", "SELECT n_manganese FROM supply_summary WHERE id = 'MIL001'", 18, 18),
    ("Gore (GOR001): nitrate exceedance and a do-not-drink notice",
     "SELECT n_nitrate + tmp_dnd FROM supply_summary WHERE id = 'GOR001'", 2, INF),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM supply_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every long-term boil-water notice in force at year end is act",
     "SELECT count(*) FROM supply_summary WHERE lt_end > lt_info AND lt_boil > 0 AND status <> 'act'", 0, 0),
    ("every missing germ barrier is act", "SELECT count(*) FROM supply_summary WHERE (bacteria_barrier = 'no' OR protozoa_barrier = 'no') AND status <> 'act'", 0, 0),
    ("ok only with a rules report", "SELECT count(*) FROM supply_summary WHERE status = 'ok' AND n_rules_verdicts = 0", 0, 0),
    ("no private supply is ok (they do not report against the Rules here)", "SELECT count(*) FROM supply_summary WHERE status = 'ok' AND private", 0, 0),
    ("unknown has nothing on record", "SELECT count(*) FROM supply_summary WHERE status = 'unknown' AND (len(act_why) > 0 OR len(watch_why) > 0)", 0, 0),
    ("act supplies (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM supply_summary", 3, 25),
    ("ok supplies (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM supply_summary", 3, 60),
    ("unknown supplies (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM supply_summary", 5, 50),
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
        print(f"  {'ok ' if ok else 'FAIL'} {name}: {v if not isinstance(v, float) else round(v, 2)}"
              + ("" if ok else f"  (expected {lo}..{hi})"))
    for r in rows(con, "SELECT status, count(*) n, sum(pop) pop FROM supply_summary GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']} supplies, {r['pop'] or 0:,} people")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

STATUS_RULE = (
    "New Zealand publishes no test results per supply, so the bottom line rests on the water regulator’s own records "
    "for {year} (the Drinking Water Regulation Report data). “Needs attention”: a long-term boil-water, do-not-drink "
    "or do-not-use notice was still in force at the end of {year}; or the register says a required treatment barrier "
    "against bacteria or protozoa is missing; or a council or government supplier reported meeting under 95% of the "
    "germ treatment rules (bacterial, protozoa, or small and medium supply treatment). “Worth knowing”: a temporary "
    "notice during the year; a laboratory found E. coli or a chemical above its maximum acceptable value; the supplier "
    "told the regulator the water was or may have been unsafe; any other rule not fully met or not validly reported; "
    "residual disinfection missing where required; or a required drinking water safety plan not lodged. “No concerns "
    "on record”: the supplier reported against the rules, met every applicable one, and none of the above happened. "
    "“No compliance reports”: nothing above, but no rules report either; this covers every private and community "
    "supply, because the regulator publishes rules performance for council and government supplies only. These are "
    "compliance records, not test results, and none of them on its own means the water was unsafe."
)

SUPPLY_FIELDS = [
    "id", "name", "supply_type", "supplier", "category", "council", "private", "pop", "region", "region_name",
    "region_slug", "pathway", "protozoa_barrier", "bacteria_barrier", "residual_barrier", "dwsp",
    "n_sup_unsafe", "n_sup_mav", "n_lab_ecoli", "n_lab_chem", "n_aluminium", "n_arsenic", "n_lead", "n_manganese",
    "n_chlorine", "n_nitrate", "n_dbp", "n_other_chem",
    "tmp_n", "tmp_boil", "tmp_dnd", "tmp_dnu", "tmp_info", "lt_n", "lt_boil", "lt_dnd", "lt_dnu", "lt_info", "lt_end",
    "advisory_days", "in_rules",
    "r_source", "r_cyano", "r_bacteria", "r_protozoa", "r_small", "r_treat_chem", "r_dz_chem", "r_dz_micro",
    "r_dz_safety", "r_residual",
    "cyano_low", "cyano_medium", "cyano_high", "cyano_none", "sources_continuous",
    "src_ecoli_nd", "src_ecoli_1_10", "src_ecoli_11_100", "src_ecoli_100", "src_ecoli_n",
    "src_as_nd", "src_as_lt10", "src_as_10_50", "src_as_50_100", "src_as_over", "src_as_n",
    "src_no3_nd", "src_no3_lt10", "src_no3_10_50", "src_no3_50_100", "src_no3_over", "src_no3_n",
    "status", "act_why", "watch_why", "germ_failed", "rules_short", "rules_unreported",
]


def _export_map(regions: list[dict]) -> int:
    """map.geojson: one polygon per region with supply counts. Stats NZ's code 99,
    "Area Outside Region", is the Chatham Islands plus a few uninhabited islands; only
    the Chatham Islands part (east of the antimeridian) is kept."""
    reg = RAW_NZ / "regions.geojson"
    if not reg.exists():
        print("  [warn] no region boundaries; map.geojson not written")
        return 0
    g = duckdb.connect()
    g.execute("INSTALL spatial; LOAD spatial;")
    parts = g.execute(f"""
        SELECT REGC2025_V1_00 AS code,
               ST_AsGeoJSON(ST_CollectionExtract(ST_SimplifyPreserveTopology(
                   CASE WHEN REGC2025_V1_00 = '99'
                        THEN ST_Intersection(ST_MakeValid(geom), ST_MakeEnvelope(-180, -50, -170, -40))
                        ELSE ST_MakeValid(geom) END, 0.002), 3))
        FROM ST_Read('{reg}')""").fetchall()
    g.close()
    by_code = {r["code"]: r for r in regions}
    feats, missing = [], []
    for code, geom in parts:
        r = by_code.get(code)
        if not r or not r["supplies"]:
            missing.append(code)
            continue
        feats.append({"type": "Feature", "geometry": round_coords(json.loads(geom), 4), "properties": clean({
            "id": r["slug"], "name": r["name"], "status": r["worst"], "href": f"/nz/region/{r['slug']}",
            "sub": f"{r['supplies']} registered supplies, {r['act']} needing attention",
            "zones": r["supplies"], "zones_act": r["act"]})})
    if missing or len(feats) != sum(1 for r in regions if r["supplies"]):
        raise SystemExit(f"map: regions not matched: {missing}")
    write(OUT_NZ / "map.geojson", {"type": "FeatureCollection", "features": feats})
    return len(feats)


def export() -> None:
    con = connect(read_only=True)
    if OUT_NZ.exists():
        shutil.rmtree(OUT_NZ)

    supplies = rows(con, f"SELECT {', '.join(SUPPLY_FIELDS)} FROM supply_summary ORDER BY id")
    for s in supplies:
        write(OUT_NZ / "supply" / f"{s['id']}.json", clean(s))

    def brief(s: dict) -> dict:
        return clean({k: s[k] for k in ("id", "name", "supplier", "supply_type", "pop", "status")})

    regions = rows(con, "SELECT * FROM region_summary ORDER BY name")
    for r in regions:
        members = sorted((s for s in supplies if s["region"] == r["code"]),
                         key=lambda s: (-(s["pop"] or 0), s["name"]))
        write(OUT_NZ / "region" / f"{r['slug']}.json", clean({**r, "list": [brief(s) for s in members]}))

    n_map = _export_map(regions)

    write(OUT_NZ / "search.json",
          [clean({"id": s["id"], "name": s["name"], "kind": "supply", "sub": f"{s['supplier']} · {s['region_name']}"})
           for s in sorted(supplies, key=lambda s: -(s["pop"] or 0))]
          + [{"id": r["slug"], "name": r["name"], "kind": "region", "sub": "Region"} for r in regions if r["supplies"]])

    pages = ["/nz"] + [f"/nz/region/{r['slug']}" for r in regions if r["supplies"]]
    pages += [f"/nz/supply/{s['id']}" for s in supplies if s["pop"]]
    write(OUT_NZ / "prerender.json", pages)

    c = rows(con, """SELECT count(*) supplies, count(DISTINCT supplier) suppliers, sum(pop) people,
            count(*) FILTER (in_rules) in_rules, count(*) FILTER (private) private, count(*) FILTER (pop IS NULL) no_pop,
            count(*) FILTER (status = 'act') status_act, count(*) FILTER (status = 'watch') status_watch,
            count(*) FILTER (status = 'ok') status_ok, count(*) FILTER (status = 'unknown') status_unknown,
            sum(pop) FILTER (status = 'act') people_act, sum(pop) FILTER (status = 'watch') people_watch,
            sum(pop) FILTER (status = 'ok') people_ok, sum(pop) FILTER (status = 'unknown') people_unknown,
            count(*) FILTER (act_advisory) lt_advisory_end, count(*) FILTER (act_barrier) barrier_missing,
            count(*) FILTER (act_rules) germ_rules_failed, count(*) FILTER (n_lab_ecoli > 0) with_ecoli,
            count(*) FILTER (n_lab_chem > 0) with_chem, count(*) FILTER (tmp_n > 0) with_temporary,
            sum(n_lab_ecoli) lab_ecoli, sum(n_lab_chem) lab_chem
        FROM supply_summary""")[0]
    vint = _meta(CSV_ZIP)
    sources = [
        {"name": f"Drinking Water Regulation Report {YEAR} – unit record data (CSV files)",
         "publisher": "Water Services Authority – Taumata Arowai, via data.govt.nz",
         "url": DATASET_PAGE, "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
         "attribution": f"Source: Water Services Authority – Taumata Arowai, Drinking Water Regulation Report {YEAR} "
                        "unit record data (data.govt.nz), licensed under CC BY 4.0. Summarised and re-worded by "
                        "Water Atlas; the bottom line is Water Atlas’s reading of these records, not the regulator’s.",
         "retrieved": vint["fetched"]},
        {"name": "Regional Council 2025 (map only)", "publisher": "Stats NZ – Tatauranga Aotearoa",
         "url": REGIONS_PAGE, "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
         "attribution": "Source: Stats NZ – Tatauranga Aotearoa, Regional Council 2025, licensed under CC BY 4.0. "
                        "Generalised for the map.",
         "retrieved": _meta(RAW_NZ / "regions.geojson")["fetched"]},
    ]
    meta = {
        "country": CC, "name": "New Zealand", "built": dt.date.today().isoformat(),
        "data_through": f"{YEAR}-12", "year": YEAR, "published": vint["vintage"],
        "unit": "registered supply", "units": "registered supplies",
        "status_rule": STATUS_RULE.format(year=YEAR),
        "report_url": REPORT_PDF, "report_page": REPORT_PAGE,
        "sources": sources,
        "counts": {k: (v or 0) for k, v in c.items()},
        "regions": [clean({k: r[k] for k in ("code", "name", "slug", "supplies", "act", "watch", "ok", "unknown", "pop")})
                    for r in regions if r["supplies"]],
        "by_category": rows(con, """SELECT category, count(*) supplies, sum(pop) people,
                count(*) FILTER (status = 'act') act, count(*) FILTER (status = 'watch') watch,
                count(*) FILTER (status = 'ok') ok, count(*) FILTER (status = 'unknown') unknown
            FROM supply_summary GROUP BY 1 ORDER BY 2 DESC"""),
    }
    write(OUT_NZ / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_NZ.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_NZ.rglob("*.json")) / 1e6
    mp = OUT_NZ / "map.geojson"
    print(f"  wrote {n} files ({size:.1f} MB) to {OUT_NZ.relative_to(ROOT)}; {len(pages)} pages to pre-render; "
          f"map: {n_map} regions, {mp.stat().st_size / 1e3:.0f} kB" if mp.exists() else "")


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== nz {step}", flush=True)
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

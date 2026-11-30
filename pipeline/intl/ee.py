"""Estonia: Health Board (Terviseamet) drinking-water test results per water system.

Usage:  uv run python -m pipeline.intl.ee [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Sources (all open data):
- Terviseamet, vee terviseohutuse infosüsteem (vtiav.sm.ee), "Veevärkide veeproovid":
  one XML file per year with every published sampling of a water system under the
  Health Board's supervision; each result carries the inspector's verdict
  ("vastab nõuetele" / "ei vasta nõuetele"). CC BY-SA 3.0.
- Terviseamet, "Veevärgid": the register of water systems (operator, consumers,
  area served, a point in L-EST97, the inspector's latest overall rating). CC BY-SA 3.0.
- Maa- ja Ruumiamet, "Haldus- ja asustusjaotus" (settlement units, EHAK): used only
  to place systems that have no coordinate in the register (map only; open data,
  attribution required).

Share-alike: everything published from this module is derived from CC BY-SA 3.0
data, so site/static/v1/intl/ee/ carries CC BY-SA 3.0 (see docs/intl/ee.md). It is
never merged into a CC BY download.

The XML files are flattened to CSV in a temporary folder, loaded, and deleted.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import shutil
import sys
import urllib.error
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, write
from ..fetch import Source, fetch as fetch_source

CC = "ee"
RAW_EE = RAW / "intl" / CC
DB_EE = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_EE = OUT / "intl" / CC
OPENDATA = "https://vtiav.sm.ee/index.php/opendata"
OPENDATA_PAGE = "https://vtiav.sm.ee/?active_tab_id=A"
PORTAL_SAMPLES = "https://andmed.eesti.ee/datasets/joogivee-proovid"
PORTAL_REGISTER = "https://andmed.eesti.ee/datasets/veevargid"
SETTLEMENTS = "https://s3.pilw.io/rp-kemit-kataster/EHAK/asustusyksus_shp.zip"
SETTLEMENTS_PAGE = "https://geoportaal.maaamet.ee/est/ruumiandmed/haldus-ja-asustusjaotus-p119.html"
CC_BY_SA = "https://creativecommons.org/licenses/by-sa/3.0/"
POSTCODES = "https://geoportaal.maaruum.ee/docs/aadress/sihtnumbrid.zip"
POSTCODES_PAGE = "https://geoportaal.maaamet.ee/est/ruumiandmed/aadressiandmed/aadressid-ja-posti-sihtnumbrid-p582.html"
CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"

WINDOW_YEARS = 4     # current year + the 3 before it (see 03_system_summary.sql)
MAX_FAILED = 60      # failed results listed per system page, newest first
MAX_POSTCODE_TARGETS = 6  # water systems listed per postcode, best first
MAX_POSTCODE_FALLBACK = 3  # ... when none names the postcode's settlements (largest in the municipality)


# ---------------------------------------------------------------- fetch

def _years_on_disk() -> list[int]:
    return sorted(int(p.stem.rsplit("_", 1)[1]) for p in RAW_EE.glob("veevargi_veeproovid_[0-9][0-9][0-9][0-9].xml"))


def fetch(refresh: bool = False) -> None:
    RAW_EE.mkdir(parents=True, exist_ok=True)
    this_year = dt.date.today().year
    fetch_source(Source(f"intl-{CC}", f"{OPENDATA}/veevargid.xml", f"intl/{CC}/veevargid.xml"), force=refresh)
    for y in range(this_year - WINDOW_YEARS + 1, this_year + 1):
        name = f"veevargi_veeproovid_{y}.xml"
        try:
            # The current year's file grows daily: always take a fresh copy on --refresh.
            fetch_source(Source(f"intl-{CC}", f"{OPENDATA}/{name}", f"intl/{CC}/{name}"), force=refresh)
        except urllib.error.HTTPError as e:
            if y == this_year and e.code == 404:  # early January: no file for the new year yet
                print(f"[warn] {name}: not published yet")
                continue
            raise
    for p in RAW_EE.glob("veevargi_veeproovid_*.xml"):
        if int(p.stem.rsplit("_", 1)[1]) < this_year - WINDOW_YEARS + 1:
            print(f"[drop] {p.name} (outside the window)")
            p.unlink()
    fetch_source(Source(f"intl-{CC}", SETTLEMENTS, f"intl/{CC}/asustusyksus_shp.zip"), force=refresh)
    fetch_source(Source(f"intl-{CC}", POSTCODES, f"intl/{CC}/sihtnumbrid.zip"), force=refresh)


# ---------------------------------------------------------------- flatten

def _t(el, path: str) -> str:
    v = el.findtext(path)
    return v.strip() if v else ""


def _date(s: str) -> str:
    """d.m.Y [H:i] -> ISO date (time dropped)."""
    if not s:
        return ""
    d = s.split()[0]
    try:
        return dt.datetime.strptime(d, "%d.%m.%Y").date().isoformat()
    except ValueError:
        return ""


def flatten_samples(src: Path, samples: csv.writer, results: csv.writer) -> int:
    n = 0
    for _, el in ET.iterparse(src, events=("end",)):
        if el.tag != "proovivott":
            continue
        sid = _t(el, "id")
        samples.writerow([sid, _t(el, "veevark_id"), _t(el, "veevark"), _t(el, "veeliik"),
                          _date(_t(el, "proovivotu_aeg")), _t(el, "proovivotu_eesmark"),
                          _t(el, "proovivotukoht/id"), _t(el, "proovivotukoht/nimetus")])
        for k, p in enumerate(el.findall("katseprotokollid/katseprotokoll")):
            rep = _t(p, "katseprotokolli_number")
            rv = _t(p, "hinnang")
            for r in p.findall("naitajad/naitaja"):
                results.writerow([sid, k, rep, rv, _t(r, "id"), " ".join(_t(r, "nimetus").split()),
                                  _t(r, "sisaldus"), _t(r, "yhik"), _t(r, "hinnang")])
        n += 1
        el.clear()
    return n


def flatten_register(src: Path, out: csv.writer) -> int:
    n = 0
    for v in ET.parse(src).getroot():
        xy = [(float(_t(c, "x")), float(_t(c, "y"))) for c in v.findall("koordinaadid/koordinaat")
              if _t(c, "x") and _t(c, "y")]
        sp = [(float(_t(c, "x")), float(_t(c, "y"))) for c in v.findall("proovivotukohad/proovivotukoht/koordinaadid/koordinaat")
              if _t(c, "x") and _t(c, "y")]
        avg = lambda pts, i: sum(p[i] for p in pts) / len(pts) if pts else ""
        out.writerow([
            _t(v, "id"), _t(v, "nimetus"), _t(v, "kaitleja_id"), _t(v, "kaitleja_nimi"),
            _t(v, "tarbijate_arv"), _t(v, "joogivee_hulk"), _t(v, "aastane_veekogus"),
            "\n".join(_t(p, ".") for p in v.findall("piirkonnad/piirkond") if _t(p, ".")),
            # L-EST97: x is the northing, y the easting.
            xy[0][0] if xy else "", xy[0][1] if xy else "", avg(sp, 0), avg(sp, 1),
            "; ".join(_t(t, ".") for t in v.findall("tyybid/tyyp")),
            _date(_t(v, "viimane_inspekteerimine")), _t(v, "hinnang"), _date(_t(v, "hinnangu_kuupaev")),
            _t(v, "inspektori_markused"), len(v.findall("proovivotukohad/proovivotukoht")),
            _t(v, "kontrolli_kava_olemas"), _date(_t(v, "kontrolli_kava_kuni")),
        ])
        n += 1
    return n


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_EE.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_EE), read_only=read_only)


def build() -> None:
    years = _years_on_disk()[-WINDOW_YEARS:]
    if not years or not (RAW_EE / "veevargid.xml").exists():
        sys.exit("no raw files: run the fetch step first")
    tmp = RAW_EE / "_flat"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    with open(tmp / "samples.csv", "w", newline="") as fs, open(tmp / "results.csv", "w", newline="") as fr:
        ws, wr = csv.writer(fs), csv.writer(fr)
        for y in years:
            n = flatten_samples(RAW_EE / f"veevargi_veeproovid_{y}.xml", ws, wr)
            print(f"  flattened {y}: {n:,} samplings")
    with open(tmp / "systems.csv", "w", newline="") as f:
        n = flatten_register(RAW_EE / "veevargid.xml", csv.writer(f))
        print(f"  flattened register: {n:,} systems")

    DB_EE.unlink(missing_ok=True)
    con = connect()
    con.execute("INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;")
    reg_meta = json.loads((RAW_EE / "veevargid.xml.meta.json").read_text())
    run(con, "intl/ee/01_load", samples=tmp / "samples.csv", results=tmp / "results.csv",
        systems=tmp / "systems.csv", settlements=f"/vsizip/{RAW_EE / 'asustusyksus_shp.zip'}/asustusyksus.shp")
    run(con, "intl/ee/02_prepare", built=dt.date.today().isoformat(), first_year=years[0],
        fetched=reg_meta["fetched"])
    run(con, "intl/ee/03_system_summary")
    if (RAW_EE / "sihtnumbrid.zip").exists():
        with zipfile.ZipFile(RAW_EE / "sihtnumbrid.zip") as z:
            z.extract("sihtnumbrid.csv", tmp)
        run(con, "intl/ee/04_postcode", postcodes=tmp / "sihtnumbrid.csv",
            max_targets=MAX_POSTCODE_TARGETS, max_fallback=MAX_POSTCODE_FALLBACK,
            settlements=f"/vsizip/{RAW_EE / 'asustusyksus_shp.zip'}/asustusyksus.shp")
    else:
        print("  [warn] sihtnumbrid.zip missing: run the fetch step; no postcode search")
    con.execute("DROP TABLE result_raw; DROP TABLE sample_raw; CHECKPOINT")
    con.close()
    shutil.rmtree(tmp)


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("system id is unique", "SELECT count(*) - count(DISTINCT id) FROM system_summary", 0, 0),
    ("sample id is unique", "SELECT count(*) - count(DISTINCT sample_id) FROM sample", 0, 0),
    ("systems in the register", "SELECT count(*) FROM system_summary WHERE in_register", 800, 1200),
    ("systems only in samples (%)", "SELECT 100.0 * count(*) FILTER (NOT in_register) / count(*) FROM system_summary", 0, 15),
    ("consumers on register systems (millions)", "SELECT sum(consumers) / 1e6 FROM system_summary WHERE in_register", 0.9, 1.4),
    ("samplings in the window (thousands)", "SELECT count(*) / 1e3 FROM sample", 8, INF),
    ("results in the window (thousands)", "SELECT count(*) / 1e3 FROM result", 80, INF),
    ("results with a verdict (%)", "SELECT 100.0 * count(*) FILTER (verdict IN ('pass', 'fail')) / count(*) FROM result", 99, 100),
    ("failed results (%)", "SELECT 100.0 * count(*) FILTER (verdict = 'fail') / count(*) FROM result", 0.1, 3),
    ("results with a parameter key (%)", "SELECT 100.0 * count(pkey) / count(*) FROM result", 100, 100),
    ("failed results not classified as health, indicator or radiological", """
        SELECT count(*) FROM result WHERE verdict = 'fail' AND kind NOT IN ('health', 'indicator', 'radio')""", 0, 0),
    ("data_through is within 6 months of the build", "SELECT date_diff('day', data_through, built) FROM meta_window", 0, 185),
    ("no sample dated after data_through or before the window",
     "SELECT count(*) FROM sample WHERE sampled > (SELECT data_through FROM meta_window) OR sampled < (SELECT window_start FROM meta_window)", 0, 0),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM system_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every system with an unresolved health failure is act", "SELECT count(*) FROM system_summary WHERE n_open > 0 AND status <> 'act'", 0, 0),
    ("act systems (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM system_summary WHERE in_register", 0.5, 20),
    ("ok systems (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM system_summary WHERE in_register", 30, 95),
    ("unknown register systems (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM system_summary WHERE in_register", 0, 25),
    ("register systems placed on the map (%)", "SELECT 100.0 * count(lon) / count(*) FROM system_summary WHERE in_register", 90, 100),
    ("map points inside Estonia's bounding box", """
        SELECT count(*) FROM system_summary WHERE lon IS NOT NULL
          AND NOT (lon BETWEEN 21.5 AND 28.3 AND lat BETWEEN 57.4 AND 59.8)""", 0, 0),
    # The per-sample verdict must agree with the per-result verdicts.
    ("failed reports with a failing result (%)", """
        SELECT 100.0 * count(*) FILTER (n_fail > 0) / count(*) FROM (
          SELECT sample_id, report, count(*) FILTER (verdict = 'fail') n_fail FROM result
          WHERE report_verdict = 'fail' GROUP BY 1, 2)""", 85, 100),
    # Known places
    ("Tallinn's surface-water system (AS Tallinna Vesi) has >300k consumers",
     "SELECT count(*) FROM system_summary WHERE name ILIKE 'Tallinna pinnavee%' AND operator ILIKE '%TALLINNA VESI%' AND consumers > 300000", 1, 1),
    ("Tartu city system exists", "SELECT count(*) FROM system_summary WHERE name ILIKE 'Tartu linna%'", 1, 3),
    ("systems with a lead result", "SELECT count(*) FROM system_card WHERE grp = 'lead'", 150, INF),
    ("systems with a PFAS sum result", "SELECT count(*) FROM system_card WHERE grp = 'pfas'", 5, INF),
    ("median nitrate is plausible (mg/l)", "SELECT median(value) FROM system_card WHERE grp = 'nitrate' AND unit = 'mg/l'", 0.2, 25),
]
# Postcode search (04_postcode.sql); only run when the postcode extract was built.
POSTCODE_CHECKS = [
    ("postcodes in the address extract", "SELECT n_codes FROM postcode_meta", 4500, 6500),
    ("addresses in the extract (millions)", "SELECT n_addr / 1e6 FROM postcode_meta", 1.0, 2.0),
    ("addresses placed in a settlement unit (%)", "SELECT 100.0 * n_placed / n_addr FROM postcode_meta", 99, 100),
    ("postcodes with at least one water system (%)",
     "SELECT 100.0 * (SELECT count(DISTINCT code) FROM postcode_target) / n_codes FROM postcode_meta", 95, 100),
    ("postcodes matched through a named settlement or municipality (%)",
     "SELECT 100.0 * (SELECT count(DISTINCT code) FROM postcode_target WHERE kind <> 'fallback') / n_codes FROM postcode_meta", 25, 70),
    ("postcode targets that are not register systems",
     "SELECT count(*) FROM postcode_target WHERE id NOT IN (SELECT id FROM system_summary WHERE in_register)", 0, 0),
    ("most systems listed for one postcode", "SELECT max(ord) FROM postcode_target", 1, MAX_POSTCODE_TARGETS),
    # Known places: the town's main system comes first.
    ("51007 (Tartu) -> Tartu linna ühisveevärk first",
     "SELECT count(*) FROM postcode_target WHERE code = '51007' AND ord = 1 AND name ILIKE 'Tartu linna%'", 1, 1),
    ("80010 (Pärnu) -> Pärnu ühisveevärk first",
     "SELECT count(*) FROM postcode_target WHERE code = '80010' AND ord = 1 AND name ILIKE 'Pärnu%'", 1, 1),
    ("93819 (Kuressaare) -> Kuressaare Veevärk first",
     "SELECT count(*) FROM postcode_target WHERE code = '93819' AND ord = 1 AND name ILIKE 'Kuressaare%'", 1, 1),
    ("10621 (Tallinn, Mustamäe tee 51) -> Tallinn's surface-water system first",
     "SELECT count(*) FROM postcode_target WHERE code = '10621' AND ord = 1 AND name ILIKE 'Tallinna pinnavee%'", 1, 1),
    ("45201 (Kadrina) -> Kadrina aleviku veevärk first",
     "SELECT count(*) FROM postcode_target WHERE code = '45201' AND ord = 1 AND name ILIKE 'Kadrina%'", 1, 1),
]


def check() -> bool:
    con = connect(read_only=True)
    failed = 0
    has_postcodes = con.execute(
        "SELECT count(*) FROM information_schema.tables WHERE table_name = 'postcode_target'").fetchone()[0]
    for name, sql, lo, hi in CHECKS + (POSTCODE_CHECKS if has_postcodes else []):
        try:
            v = con.execute(sql).fetchone()[0]
        except duckdb.Error as e:
            v, ok = f"error: {e}", False
        else:
            ok = v is not None and lo <= v <= hi
        failed += not ok
        print(f"  {'ok ' if ok else 'FAIL'} {name}: {v if not isinstance(v, float) else round(v, 2)}"
              + ("" if ok else f"  (expected {lo}..{hi})"))
    for r in rows(con, "SELECT status, count(*) n FROM system_summary WHERE in_register GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

def export() -> None:
    con = connect(read_only=True)
    w = rows(con, "SELECT * FROM meta_window")[0]
    if OUT_EE.exists():
        shutil.rmtree(OUT_EE)

    cards: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * FROM system_card ORDER BY id, grp_order"):
        r.pop("grp_order")
        cards[str(r.pop("id"))].append(clean(r))
    failed: dict[str, list] = defaultdict(list)
    for r in rows(con, f"""
            SELECT system_id AS id, sampled AS date, name, rq, unit, kind, grp, lim, open, purpose, point
            FROM (SELECT *, row_number() OVER (PARTITION BY system_id ORDER BY sampled DESC, kind, name) rn FROM failure)
            WHERE rn <= {MAX_FAILED} ORDER BY id, date DESC, kind, name"""):
        failed[str(r.pop("id"))].append(clean(r))
    open_params: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT system_id AS id, arg_max(name, value) AS name, arg_max(rq, value) AS rq,
                                 arg_max(unit, value) AS unit, any_value(lim) AS lim, max(sampled) AS date,
                                 any_value(grp) AS grp, arg_max(point, value) AS point
                          FROM failure WHERE open GROUP BY system_id, pkey ORDER BY id, date DESC, name"""):
        open_params[str(r.pop("id"))].append(clean(r))
    purposes: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT system_id AS id, purpose, count(*) AS n FROM sample
                          GROUP BY ALL ORDER BY id, n DESC"""):
        purposes[str(r.pop("id"))].append(clean(r))

    systems = rows(con, "SELECT * FROM system_summary")
    for s in systems:
        sid = str(s["id"])
        doc = clean({**{k: v for k, v in s.items() if k not in ("lon", "lat")}, "id": sid,
                     "loc": [round(s["lon"], 5), round(s["lat"], 5)] if s["lon"] is not None else None,
                     "cards": cards.get(sid), "open": open_params.get(sid), "failed": failed.get(sid),
                     "purposes": purposes.get(sid)})
        write(OUT_EE / "system" / f"{sid}.json", doc)

    def sub(s):
        return ", ".join(p for p in (s["municipality"], s["county"]) if p)
    search = [clean({"id": str(s["id"]), "name": s["name"], "kind": "system", "sub": sub(s),
                     # extra words matched by the local search: places served and the operator
                     "k": " ".join(dict.fromkeys(p for p in (s["places"] or []) + [s["operator"] or ""] if p))})
              for s in sorted(systems, key=lambda s: (not s["in_register"], -(s["consumers"] or 0), s["name"]))]
    write(OUT_EE / "search.json", search)

    pages = ["/ee"] + [f"/ee/system/{s['id']}" for s in sorted(systems, key=lambda s: -(s["consumers"] or 0))]
    write(OUT_EE / "prerender.json", pages[:1500])

    features = [{"type": "Feature",
                 "geometry": {"type": "Point", "coordinates": [round(s["lon"], 5), round(s["lat"], 5)]},
                 "properties": clean({"id": str(s["id"]), "name": s["name"], "status": s["status"],
                                      "href": f"/ee/system/{s['id']}",
                                      "sub": sub(s) + (" (approximate location)" if s["loc_kind"] == "settlement" else "")})}
                for s in systems if s["lon"] is not None and s["in_register"]]
    write(OUT_EE / "map.geojson", {"type": "FeatureCollection", "features": features})

    pc_sources = []
    if (RAW_EE / "sihtnumbrid.zip.meta.json").exists() and con.execute(
            "SELECT count(*) FROM information_schema.tables WHERE table_name = 'postcode_target'").fetchone()[0]:
        codes: dict[str, list] = defaultdict(list)
        for r in rows(con, "SELECT * FROM postcode_target ORDER BY code, ord"):
            where = f"serves {r['place']}" if r["kind"] != "fallback" else f"in {r['place']}; area not matched"
            people = f" · {r['consumers']:,} people" if r["consumers"] else ""
            codes[r["code"]].append([f"/ee/system/{r['id']}", r["name"], where + people])
        for code in rows(con, "SELECT DISTINCT code FROM postcode_area"):
            codes.setdefault(code["code"], [])
        write(OUT_EE / "postcodes.json", {
            "name": "sihtnumber", "pattern": "^\\d{5}$", "example": "51007",
            "note": "Matched through the towns and villages in each postcode area (Land Board address data) "
                    "and the areas each water system says it serves. Where no system names them, the largest "
                    "systems in the same municipality are shown; they may not reach your address. Homes on "
                    "private wells are not in the register.",
            "codes": dict(sorted(codes.items()))})
        pc_meta = json.loads((RAW_EE / "sihtnumbrid.zip.meta.json").read_text())
        pc_sources.append({
            "name": "Aadressid ja posti sihtnumbrid – addresses with postcodes (postcode search only)",
            "publisher": "Maa- ja Ruumiamet (Land and Spatial Development Board), aadressiandmete süsteem (ADS); "
                         "postcodes assigned by Omniva",
            "url": POSTCODES_PAGE, "licence": "CC0 1.0", "licence_url": CC0,
            "attribution": f"Aadressiandmete süsteem: Maa- ja Ruumiamet {pc_meta['vintage']}",
            "retrieved": pc_meta["fetched"]})
        print(f"  postcodes.json: {len(codes):,} postcodes, {(OUT_EE / 'postcodes.json').stat().st_size / 1e3:.0f} kB")

    status_n = {r["status"]: r for r in rows(con, """SELECT status, count(*) n, sum(consumers) people
                                                    FROM system_summary WHERE in_register GROUP BY 1""")}
    by_county = rows(con, """SELECT coalesce(county, 'Not stated') AS name, count(*) systems, sum(consumers) people,
            count(*) FILTER (status = 'act') act, count(*) FILTER (status = 'watch') watch,
            count(*) FILTER (status = 'ok') ok, count(*) FILTER (status = 'unknown') unknown
        FROM system_summary WHERE in_register GROUP BY ALL ORDER BY name""")
    act_drivers = rows(con, """SELECT name, count(DISTINCT system_id) AS systems FROM failure
                               WHERE open AND system_id IN (SELECT id FROM system_summary WHERE in_register)
                               GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 6""")
    counts = rows(con, "SELECT * FROM meta_counts")[0]
    loc = {r["loc_kind"]: r["n"] for r in rows(con, "SELECT loc_kind, count(*) n FROM system_summary WHERE in_register GROUP BY 1")}
    reg_meta = json.loads((RAW_EE / "veevargid.xml.meta.json").read_text())
    smp_meta = json.loads(sorted(RAW_EE.glob("veevargi_veeproovid_*.xml.meta.json"))[-1].read_text())
    shp_meta = json.loads((RAW_EE / "asustusyksus_shp.zip.meta.json").read_text())
    reg = [r for r in systems if r["in_register"]]
    meta = {
        "country": CC, "name": "Estonia", "built": w["built"].isoformat(),
        "data_through": w["data_through"].isoformat(), "window_start": w["window_start"].isoformat(),
        "unit": "water system", "units": "water systems",
        "status_rule": STATUS_RULE.format(since=w["window_start"].year),
        "data_licence": {
            "licence": "CC BY-SA 3.0", "licence_url": CC_BY_SA, "share_alike": True,
            "note": "The files in /v1/intl/ee/ are adapted from the Health Board's open data (CC BY-SA 3.0) and are "
                    "published under the same licence, CC BY-SA 3.0. Credit: Terviseamet (Estonian Health Board), "
                    "vee terviseohutuse infosüsteem; adapted by Water Atlas. They are not part of any CC BY download."},
        "sources": [
            {"name": "Veevärkide veeproovid (drinking-water samples of water systems)",
             "publisher": "Terviseamet (Health Board), vee terviseohutuse infosüsteem", "url": OPENDATA_PAGE,
             "licence": "CC BY-SA 3.0", "licence_url": CC_BY_SA,
             "attribution": "Terviseamet – vee terviseohutuse infosüsteem, veevärkide veeproovid "
                            f"(vtiav.sm.ee, files of {smp_meta['vintage']})",
             "retrieved": smp_meta["fetched"], "portal": PORTAL_SAMPLES},
            {"name": "Veevärgid (register of water systems)",
             "publisher": "Terviseamet (Health Board), vee terviseohutuse infosüsteem", "url": OPENDATA_PAGE,
             "licence": "CC BY-SA 3.0", "licence_url": CC_BY_SA,
             "attribution": f"Terviseamet – vee terviseohutuse infosüsteem, veevärgid (vtiav.sm.ee, {reg_meta['vintage']})",
             "retrieved": reg_meta["fetched"], "portal": PORTAL_REGISTER},
            {"name": "Haldus- ja asustusjaotus – asustusüksused (settlement units; map only)",
             "publisher": "Maa- ja Ruumiamet (Land and Spatial Development Board)", "url": SETTLEMENTS_PAGE,
             "licence": "Maa- ja Ruumiamet open data (free use with attribution)",
             "licence_url": "https://kataster.ee/sites/default/files/documents/2024-03/MTP_andmeteenuste_kasutustingimused.pdf",
             "attribution": f"Haldus- ja asustusjaotus: Maa- ja Ruumiamet {shp_meta['vintage']}",
             "retrieved": shp_meta["fetched"]},
            *pc_sources,
        ],
        "counts": {"systems": len(reg), "systems_older": len(systems) - len(reg),
                   "consumers": sum(s["consumers"] or 0 for s in reg),
                   "samples": counts["n_samples"], "results": counts["n_results"],
                   "results_failed": counts["n_failed"], "samples_other_water": counts["n_other_water"],
                   "map_points": len(features), "map_register": loc.get("register", 0),
                   "map_points_sampling": loc.get("sampling_points", 0),
                   "map_settlement": loc.get("settlement", 0) + loc.get("municipality", 0),
                   "rated_noncompliant": sum(1 for s in reg if s["rating"] == "mittevastav"),
                   **{f"status_{k}": v["n"] for k, v in sorted(status_n.items())},
                   **{f"people_{k}": v["people"] or 0 for k, v in sorted(status_n.items())}},
        "purposes": rows(con, "SELECT purpose, count(*) n FROM sample GROUP BY 1 ORDER BY 2 DESC"),
        "counties": [clean(r) for r in by_county],
        "act_drivers": act_drivers,
    }
    write(OUT_EE / "meta.json", meta)
    (OUT_EE / "LICENCE.txt").write_text(
        "Files in this folder (/v1/intl/ee/) are adapted by Water Atlas from the open data of the Estonian\n"
        "Health Board (Terviseamet), vee terviseohutuse infosüsteem, https://vtiav.sm.ee/?active_tab_id=A,\n"
        "published under the Creative Commons Attribution-ShareAlike 3.0 licence (CC BY-SA 3.0).\n\n"
        "These adapted files are licensed under CC BY-SA 3.0: https://creativecommons.org/licenses/by-sa/3.0/\n"
        "Credit: Terviseamet – vee terviseohutuse infosüsteem; adapted by Water Atlas.\n\n"
        "Map positions for systems without a coordinate in the register are settlement centres from\n"
        "Maa- ja Ruumiamet, Haldus- ja asustusjaotus (open data, attribution required).\n"
        "postcodes.json combines that register with the Land Board's address data system (ADS) extract of\n"
        "addresses with postcodes (Maa- ja Ruumiamet, CC0 1.0; postcodes assigned by Omniva).\n")
    con.close()
    n = sum(1 for _ in OUT_EE.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_EE.rglob("*.json")) / 1e6
    print(f"  wrote {n} files ({size:.1f} MB) to {OUT_EE.relative_to(ROOT)}; {len(pages[:1500])} pages to pre-render; "
          f"map.geojson {len(features)} points, {(OUT_EE / 'map.geojson').stat().st_size / 1e3:.0f} kB")


STATUS_RULE = (
    "The bottom line rests on the drinking-water test results the Health Board (Terviseamet) publishes, with the "
    "inspector's verdict on every result; it is not a register of legal violations. For each water system we look "
    "at every published sample from {since} onwards. 'Needs attention' means that, for at least one health-based "
    "parameter (a chemical or microbiological limit of the drinking-water regulation, such as E. coli, enterococci, "
    "lead, nitrate, fluoride, arsenic, boron, pesticides or PFAS), the most recent result failed, i.e. it has not "
    "yet been followed by a passing result. 'Worth knowing' means a health-based result failed earlier in the window "
    "and later results passed; or coliform bacteria or Clostridium perfringens (indicator bacteria) were found in the "
    "last 12 months; or a radiological screening value was exceeded; or the inspector marked a sample as failing "
    "without a failing result being published; or the Health Board's latest overall rating of the system is "
    "'does not comply' (mittevastav). Other indicators (iron, manganese, sodium, chloride, turbidity, colour, odour …) "
    "are listed on each page but do not change the bottom line. 'No concerns on record' means the system was tested "
    "and none of that happened. 'No recent tests' means no published sample in the window. A single result is a test "
    "result, not a legal violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== ee {step}", flush=True)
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

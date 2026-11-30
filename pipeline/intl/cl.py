"""Chile: monthly drinking-water compliance per urban service area (SISS).

Usage:  uv run python -m pipeline.intl.cl [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: Superintendencia de Servicios Sanitarios (SISS), "Datos abiertos ->
Parámetros calidad del agua": one XLSX per month, "Detalle por servicios", with one
row per concessionaire x service (localidad) x NCh409/1 parameter: limit, unit,
monthly average and SISS's verdict (Cumple / No Cumple / No Informado / ...).
Urban concessionaires only; rural systems (APR / SSR) are not in these files.
SISS publishes its datasets on datos.gob.cl under Creative Commons Attribution;
the monthly files are treated the same, with attribution (see
docs/intl/cl.md and the owner action there).

Geography (none in the SISS files): each service name is matched to a populated
place in GeoNames (CC BY 4.0) inside the company's regions, and the place's point
is located in a comuna outline from OCHA ROLAC / BCN (HDX COD-AB, CC BY 3.0 IGO,
via geoBoundaries' simplified copy). Hand-checked exceptions are in
pipeline/sql/intl/cl/service_place.csv.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import sys
import urllib.request
from collections import defaultdict

import duckdb

from ..config import OUT, RAW, ROOT, SQL
from ..db import rows, run
from ..export import clean, round_coords, write
from ..fetch import UA, Source, fetch as fetch_source

CC = "cl"
RAW_CL = RAW / "intl" / CC
DB_CL = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_CL = OUT / "intl" / CC
SQL_CL = SQL / "intl" / CC

SISS_PAGE = "https://www.siss.gob.cl/589/w3-propertyvalue-8974.html"
SISS_BASE = "https://www.siss.gob.cl/589/"
GEONAMES = "https://download.geonames.org/export/dump/CL.zip"
# Comuna outlines: OCHA ROLAC from BCN, published on HDX as COD-AB (CC BY 3.0 IGO);
# geoBoundaries' simplified copy of the same file keeps the download at ~11 MB.
GB_API = "https://www.geoboundaries.org/api/current/gbOpen/CHL/ADM3/"
HDX_PAGE = "https://data.humdata.org/dataset/cod-ab-chl"
HDX_TABLE = ("https://data.humdata.org/dataset/70ca85b0-336a-407e-b9e5-f32a7e4840d0/resource/"
             "b00cff31-41ec-4cf3-a15c-ef901e786b80/download/chl_admin_boundaries.xlsx")

WINDOW_MONTHS = 24        # files kept and loaded; the status uses the last 12 (see 03_service_summary.sql)


# ---------------------------------------------------------------- fetch

def _month_links() -> dict[str, str]:
    """{'202606': absolute URL} for every 'Detalle por servicios' file on the SISS page."""
    req = urllib.request.Request(SISS_PAGE, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        html = r.read().decode("utf-8", "replace")
    out = {}
    for m in re.finditer(r'href="(articles-\d+_recurso_(\d{6})\.xlsx)(\?ts=\d+)?"', html):
        path, ym, ts = m.groups()
        # The 2020 block lists a stray "202212" file; a month is trusted only under its own year's article.
        out.setdefault(ym, SISS_BASE + path + (ts or ""))
    return out


def _months_on_disk() -> list[str]:
    return sorted(p.stem for p in RAW_CL.glob("[0-9][0-9][0-9][0-9][0-9][0-9].xlsx"))


def fetch(refresh: bool = False) -> None:
    RAW_CL.mkdir(parents=True, exist_ok=True)
    try:
        links = _month_links()
    except OSError as e:
        if not _months_on_disk():
            raise
        print(f"[warn] SISS page unreachable ({e}); reusing raw files")
        links = {}
    months = sorted(links)[-WINDOW_MONTHS:] or _months_on_disk()
    for ym in months:
        if ym not in links:
            continue
        # SISS changes the ?ts= stamp when it replaces a file.
        meta = RAW_CL / f"{ym}.xlsx.meta.json"
        changed = meta.exists() and json.loads(meta.read_text()).get("url") != links[ym]
        fetch_source(Source(f"intl-{CC}", links[ym], f"intl/{CC}/{ym}.xlsx"), force=refresh or changed)
    for p in RAW_CL.glob("[0-9][0-9][0-9][0-9][0-9][0-9].xlsx"):
        if p.stem < months[0]:
            print(f"[drop] {p.name} (outside the window)")
            p.unlink()
            p.with_suffix(".xlsx.meta.json").unlink(missing_ok=True)
    fetch_source(Source(f"intl-{CC}", GEONAMES, f"intl/{CC}/geonames-CL.zip", unzip=True), force=refresh)
    fetch_source(Source(f"intl-{CC}", HDX_TABLE, f"intl/{CC}/chl_admin_boundaries.xlsx"), force=refresh)
    gb = RAW_CL / "comunas.geojson"
    if refresh or not gb.exists():
        req = urllib.request.Request(GB_API, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            info = json.load(r)
        (RAW_CL / "geoboundaries.json").write_text(json.dumps(info))
        fetch_source(Source(f"intl-{CC}", info["simplifiedGeometryGeoJSON"], f"intl/{CC}/comunas.geojson"), force=True)
    else:
        fetch_source(Source(f"intl-{CC}", "", f"intl/{CC}/comunas.geojson"))


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_CL.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_CL), read_only=read_only)
    con.execute("INSTALL excel; LOAD excel; INSTALL spatial; LOAD spatial;")
    return con


def build() -> None:
    months = _months_on_disk()[-WINDOW_MONTHS:]
    if not months:
        sys.exit("no raw files: run the fetch step first")
    DB_CL.unlink(missing_ok=True)
    con = connect()
    for ym in months:
        run(con, "intl/cl/01_load", ym=ym, file=RAW_CL / f"{ym}.xlsx")
    run(con, "intl/cl/02_geo", admin=RAW_CL / "chl_admin_boundaries.xlsx", outlines=RAW_CL / "comunas.geojson",
        geonames=RAW_CL / "CL.txt", manual=SQL_CL / "service_place.csv")
    run(con, "intl/cl/03_result", built=dt.date.today().isoformat())
    run(con, "intl/cl/04_service_summary")
    run(con, "intl/cl/05_comuna_summary")
    con.execute("DROP TABLE place_name; DROP TABLE place; CHECKPOINT")
    con.close()


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("service id is unique", "SELECT count(*) - count(DISTINCT id) FROM service_summary", 0, 0),
    ("comuna code is unique", "SELECT count(*) - count(DISTINCT code) FROM comuna_summary", 0, 0),
    ("one row per service x parameter x month", "SELECT count(*) FROM (SELECT 1 FROM result GROUP BY id, param, month HAVING count(*) > 1)", 0, 0),
    ("months loaded", "SELECT count(DISTINCT month) FROM result", 20, WINDOW_MONTHS),
    ("services in the latest file", "SELECT count(*) FROM service_summary", 380, 440),
    ("companies in the latest file", "SELECT count(DISTINCT company) FROM service_summary", 35, 48),
    ("parameters per service in the latest file", "SELECT count(DISTINCT param) FROM result WHERE month = (SELECT data_through FROM meta_window)", 43, 43),
    ("raw rows with a known parameter (%)", "SELECT 100.0 * (SELECT count(*) FROM result) / count(*) FROM raw_row", 99.5, 100),
    ("raw rows matched to a current service (%)", "SELECT 100.0 * count(id) / count(*) FROM raw_row LEFT JOIN service_alias USING (company, service)", 99, 100),
    ("verdicts recognised", "SELECT count(*) FROM result WHERE verdict IS NULL", 0, 0),
    ("comunas in the outline table", "SELECT count(*) FROM comuna", 345, 346),
    ("comuna 01401 is Pozo Almonte", "SELECT count(*) FROM comuna WHERE code = '01401' AND name = 'Pozo Almonte'", 1, 1),
    ("manual places all resolve to a comuna", """
        SELECT count(*) FROM service_place_csv m, unnest(string_split(m.comunas, ';')) u(c)
        WHERE trim(u.c) <> '' AND norm(u.c) NOT IN (SELECT norm(name) FROM comuna)""", 0, 0),
    ("manual places name a current service", "SELECT count(*) FROM service_place_csv ANTI JOIN service USING (company, service)", 0, 0),
    ("services placed in a comuna (%)", "SELECT 100.0 * count(comunas) / count(*) FROM service_summary", 90, 100),
    ("data_through is within 200 days of the build (SISS publishes ~2 months late)", "SELECT date_diff('day', data_through, built) FROM meta_window", 0, 200),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM service_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every service with an open health failure is act", "SELECT count(*) FROM service_summary WHERE n_open > 0 AND status <> 'act'", 0, 0),
    ("act services (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM service_summary", 0.2, 10),
    ("ok services (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM service_summary", 60, 98),
    ("unknown services (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM service_summary", 0, 3),
    ("failures in the window agree with SISS's own count of 'No Cumple' rows",
     "SELECT count(*) FROM result WHERE verdict = 'fail' AND verdict_raw NOT LIKE 'No Cumple%'", 0, 0),
    # Known places
    ("Arica is tested for arsenic every month of the window", "SELECT n_tests FROM service_card WHERE id = 'aguas-del-altiplano-arica' AND grp = 'arsenic'", 12, 12),
    ("Gran Santiago (Maipo – Laguna Negra) is in 28 comunas", "SELECT len(comunas) FROM service_summary WHERE id = 'aguas-andinas-maipo-laguna-negra'", 28, 28),
    ("Valle Escondido (Lo Barnechea) failed arsenic in June 2026 (0.0166 mg/L)",
     "SELECT count(*) FROM result WHERE id = 'sacyr-aguas-metropolitana-valle-escondido' AND param = 'ARSÉNICO' AND month = DATE '2026-06-01' AND verdict = 'fail' AND round(value, 4) = 0.0166", 1, 1),
    ("services with a lead test in the window", "SELECT count(*) FROM service_card WHERE grp = 'lead' AND n_tests > 0", 350, INF),
    ("median latest arsenic is plausible (mg/L)", "SELECT median(value) FROM service_card WHERE grp = 'arsenic'", 0.0005, 0.01),
]


def check() -> bool:
    con = connect(read_only=True)
    con.execute("CREATE TEMP MACRO norm(s) AS trim(regexp_replace(regexp_replace(upper(strip_accents(s)), '[^A-Z0-9]+', ' ', 'g'), ' +', ' ', 'g'))")
    failed = 0
    for name, sql, lo, hi in CHECKS:
        try:
            v = con.execute(sql).fetchone()[0]
        except duckdb.Error as e:
            v, ok = f"error: {e}", False
        else:
            ok = v is not None and lo <= v <= hi
        failed += not ok
        print(f"  {'ok ' if ok else 'FAIL'} {name}: {v if not isinstance(v, float) else round(v, 4)}"
              + ("" if ok else f"  (expected {lo}..{hi})"))
    for r in rows(con, "SELECT status, count(*) n FROM service_summary GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

SMALL_WORDS = {"de", "del", "la", "las", "los", "y", "el"}
KEEP_UPPER = {"RM", "IV", "V", "VI", "VIII", "BCC", "ESSBIO", "ESVAL", "SMAPA", "ASP", "ESSA", "SASIPA", "SELAR",
              "EMAPAL", "SEPRA", "COSSBO", "ESSSI", "ESETO", "COOPAGUA", "K", "G", "H", "J", "A1", "C1", "C2",
              "D1", "D2", "G2", "G3", "G4", "E", "F", "I", "II"}


def title(s: str) -> str:
    """'PUERTO MONTT D1 - D2' -> 'Puerto Montt D1 - D2'; keeps acronyms and Roman numerals."""
    def word(w: str, first: bool) -> str:
        core = w.strip("()")
        if core in KEEP_UPPER or core.upper() in KEEP_UPPER and core.isupper() and len(core) <= 4 and not core.isalpha():
            return w
        if core in KEEP_UPPER:
            return w
        low = w.lower()
        if not first and low in SMALL_WORDS:
            return low
        return "-".join(p[:1].upper() + p[1:] for p in low.split("-"))
    parts = s.split()
    return " ".join(word(w, i == 0) for i, w in enumerate(parts))


def num(v):
    """Decimal-comma text from SISS -> float rounded to 4 significant digits, else None."""
    if v is None:
        return None
    try:
        x = float(str(v).replace(",", "."))
    except ValueError:
        return None
    return float(f"{x:.4g}")


def value_fields(raw, value) -> dict:
    """{'value': 0.0068} for numbers, {'text': 'Ausencia'} for SISS's words."""
    if raw is None:
        return {}
    x = num(raw) if value is not None else None
    return {"value": x} if x is not None else {"text": raw}


def export_map(con) -> int:
    """map.geojson: comunas with at least one placed service; status = the most serious
    service status, zones / zones_act = services and those that need attention."""
    feats = []
    for r in rows(con, """
            SELECT c.code, c.name, c.region_name, s.worst, s.n_services, s.n_act,
                   ST_AsGeoJSON(ST_SimplifyPreserveTopology(c.geom, 0.002)) AS g
            FROM comuna c JOIN comuna_summary s USING (code) ORDER BY c.code"""):
        geom = json.loads(r["g"])
        geom["coordinates"] = round_coords(geom["coordinates"], 3)
        feats.append({"type": "Feature", "geometry": geom, "properties": clean({
            "id": r["code"], "name": r["name"], "status": r["worst"], "href": f"/cl/comuna/{r['code']}",
            "sub": f"{r['region_name']} · {r['n_services']} service area{'s' if r['n_services'] != 1 else ''}",
            "zones": r["n_services"], "zones_act": r["n_act"]})})
    write(OUT_CL / "map.geojson", {"type": "FeatureCollection", "features": feats})
    size = (OUT_CL / "map.geojson").stat().st_size
    print(f"  map: {len(feats)} comunas, {size / 1e6:.2f} MB")
    if size > 3_000_000:
        raise SystemExit("map.geojson is over 3 MB: simplify more or switch to PMTiles")
    return len(feats)


def export() -> None:
    con = connect(read_only=True)
    w = rows(con, "SELECT * FROM meta_window")[0]
    if OUT_CL.exists():
        shutil.rmtree(OUT_CL)

    comuna_name = {r["code"]: r for r in rows(con, "SELECT code, name, region, region_name FROM comuna")}
    region_name = {r["code"]: r["name"] for r in rows(con, "SELECT code, name FROM region")}
    notes = {r["company"] + "|" + r["service"]: r["note"]
             for r in rows(con, "SELECT company, service, note FROM service_place_csv WHERE note IS NOT NULL")}

    cards: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * FROM service_card ORDER BY id, grp_order"):
        sid = r.pop("id")
        r.pop("grp_order")
        raw, val = r.pop("value_raw"), r.pop("value")
        cards[sid].append(clean({**r, **value_fields(raw, val)}))
    params: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT id, param AS code, name, grp, nch_type AS type, health, n_tests, n_fail, n_not_reported,
                                 n_pending, last_test AS month, last_verdict AS verdict, last_value_raw, last_value,
                                 unit, lim, open
                          FROM param_window ORDER BY id, grp_order, name"""):
        sid = r.pop("id")
        raw, val = r.pop("last_value_raw"), r.pop("last_value")
        params[sid].append(clean({**r, **value_fields(raw, val)}))
    failures: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT id, month, name, grp, health, value_raw, value, unit, lim, note
                          FROM result WHERE verdict = 'fail' ORDER BY id, month DESC, grp_order, name"""):
        sid = r.pop("id")
        raw, val = r.pop("value_raw"), r.pop("value")
        failures[sid].append(clean({**r, **value_fields(raw, val)}))

    services = rows(con, "SELECT * FROM service_summary ORDER BY id")
    for s in services:
        sid = s["id"]
        comunas = [clean({"code": c, "name": comuna_name[c]["name"]}) for c in (s["comunas"] or [])]
        doc = clean({
            **{k: v for k, v in s.items() if k not in ("comunas", "name", "company")},
            "name": title(s["name"]), "name_siss": s["name"], "company": s["company"],
            "region_name": region_name.get(s["region"]) if s["region"] else None,
            "comunas": comunas, "loc_note": notes.get(f"{s['company']}|{s['name']}"),
            "cards": cards.get(sid), "params": params.get(sid), "failures": failures.get(sid),
        })
        write(OUT_CL / "service" / f"{sid}.json", doc)

    brief = {s["id"]: clean({"id": s["id"], "name": title(s["name"]), "company": s["company_short"],
                             "status": s["status"], "open_names": s["open_names"], "n_comunas": len(s["comunas"] or [])})
             for s in services}
    links: dict[str, list] = defaultdict(list)
    for s in services:
        for c in s["comunas"] or []:
            links[c].append(brief[s["id"]])
    comunas = rows(con, "SELECT * FROM comuna_summary ORDER BY code")
    order = {"act": 0, "watch": 1, "ok": 2, "unknown": 3}
    for c in comunas:
        svc = sorted(links[c["code"]], key=lambda b: (order[b["status"]], b["name"]))
        write(OUT_CL / "comuna" / f"{c['code']}.json", clean({**c, "services": svc}))

    # Search: comunas and service areas, matched in the browser only.
    search = [clean({"id": c["code"], "name": c["name"], "kind": "comuna", "sub": c["region_name"]})
              for c in sorted(comunas, key=lambda c: c["name"])]
    for s in services:
        where = ", ".join(comuna_name[c]["name"] for c in (s["comunas"] or [])[:2])
        if s["comunas"] and len(s["comunas"]) > 2:
            where += f" +{len(s['comunas']) - 2}"
        search.append(clean({"id": s["id"], "name": title(s["name"]), "kind": "service",
                             "sub": " · ".join(p for p in (s["company_short"], where) if p)}))
    write(OUT_CL / "search.json", search)

    pages = ["/cl"] + [f"/cl/comuna/{c['code']}" for c in comunas] + [f"/cl/service/{s['id']}" for s in services]
    write(OUT_CL / "prerender.json", pages)
    n_map = export_map(con)

    status_n = {r["status"]: r["n"] for r in rows(con, "SELECT status, count(*) n FROM service_summary GROUP BY 1")}
    by_region = rows(con, """SELECT s.region AS code, r.name, count(*) services,
            count(*) FILTER (status = 'act') act, count(*) FILTER (status = 'watch') watch,
            count(*) FILTER (status = 'ok') ok, count(*) FILTER (status = 'unknown') unknown
        FROM service_summary s LEFT JOIN region r ON r.code = s.region GROUP BY s.region, r.name
        ORDER BY s.region IS NULL, s.region""")
    act_drivers = rows(con, """SELECT name, count(DISTINCT id) AS services FROM param_window WHERE open
                               GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 6""")
    companies = rows(con, """SELECT company AS name, company_short AS short, count(*) services,
            count(*) FILTER (status = 'act') act, count(*) FILTER (status = 'watch') watch
        FROM service_summary GROUP BY ALL ORDER BY services DESC, name""")
    latest_notes = [r["note"] for r in rows(con, """SELECT note FROM raw_note
        WHERE ym = (SELECT max(ym) FROM raw_note) ORDER BY note""")]
    counts = rows(con, """SELECT count(*) FILTER (measured AND month >= (SELECT window_start FROM meta_window)) AS tests,
                                 count(*) FILTER (verdict = 'fail' AND month >= (SELECT window_start FROM meta_window)) AS failures,
                                 count(*) FILTER (verdict = 'fail') AS failures_history
                          FROM result""")[0]
    first, last = _months_on_disk()[-WINDOW_MONTHS:][0], _months_on_disk()[-1]
    siss_meta = json.loads((RAW_CL / f"{last}.xlsx.meta.json").read_text())
    gn_meta = json.loads((RAW_CL / "geonames-CL.zip.meta.json").read_text())
    gb_meta = json.loads((RAW_CL / "comunas.geojson.meta.json").read_text())
    hdx_meta = json.loads((RAW_CL / "chl_admin_boundaries.xlsx.meta.json").read_text())
    meta = {
        "country": CC, "name": "Chile", "built": w["built"].isoformat(),
        "data_through": w["data_through"].strftime("%Y-%m"), "window_start": w["window_start"].strftime("%Y-%m"),
        "history_start": w["history_start"].strftime("%Y-%m"),
        "unit": "service area", "units": "service areas",
        "status_rule": STATUS_RULE.format(start=w["window_start"].strftime("%B %Y"), end=w["data_through"].strftime("%B %Y")),
        "sources": [
            {"name": "Parámetros calidad del agua – Detalle por servicios (monthly files)",
             "publisher": "Superintendencia de Servicios Sanitarios (SISS)", "url": SISS_PAGE,
             "licence": "Creative Commons Attribution (as SISS publishes its datasets on datos.gob.cl)",
             "attribution": f"SISS – Detalle por servicios, {_ym_text(first)} to {_ym_text(last)}; "
                            "results of the companies' own monitoring (autocontrol), evaluated by SISS against NCh409/1",
             "retrieved": siss_meta["fetched"]},
            {"name": "Chile – Subnational Administrative Boundaries, comunas (map only)",
             "publisher": "Biblioteca del Congreso Nacional de Chile (BCN), via OCHA ROLAC (HDX COD-AB); simplified copy from geoBoundaries",
             "url": HDX_PAGE, "licence": "CC BY 3.0 IGO",
             "licence_url": "https://creativecommons.org/licenses/by/3.0/igo/legalcode",
             "attribution": "BCN; OCHA ROLAC – COD-AB Chile; geoBoundaries (Runfola et al.)",
             "retrieved": gb_meta["fetched"]},
            {"name": "GeoNames – populated places in Chile (used only to place service areas in a comuna)",
             "publisher": "GeoNames", "url": "https://www.geonames.org/", "licence": "CC BY 4.0",
             "licence_url": "https://creativecommons.org/licenses/by/4.0/",
             "attribution": "GeoNames (geonames.org)", "retrieved": gn_meta["fetched"]},
        ],
        "counts": {"services": len(services), "companies": len(companies), "comunas": len(comunas),
                   "map_comunas": n_map, "services_unplaced": sum(1 for s in services if not s["comunas"]),
                   "tests": counts["tests"], "failures": counts["failures"], "failures_history": counts["failures_history"],
                   **{f"status_{k}": v for k, v in sorted(status_n.items())}},
        "regions": [clean(r) for r in by_region],
        "companies": [clean(r) for r in companies],
        "act_drivers": act_drivers,
        "siss_notes": latest_notes,
        "boundaries_vintage": hdx_meta["vintage"],
    }
    write(OUT_CL / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_CL.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_CL.rglob("*.json")) / 1e6
    print(f"  wrote {n} files ({size:.1f} MB) to {OUT_CL.relative_to(ROOT)}; {len(pages)} pages to pre-render")


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]


def _ym_text(ym: str) -> str:
    return f"{MONTHS[int(ym[4:]) - 1]} {ym[:4]}"


STATUS_RULE = (
    "The bottom line rests on the monthly verdicts the water regulator SISS publishes for every urban service "
    "area, parameter by parameter, against the national drinking-water standard NCh409/1. The results come "
    "from the water companies' own monitoring (autocontrol), reviewed by SISS; they are test results, not "
    "sanctions. We look at {start} to {end}. 'Needs attention' means that for at least one health-based "
    "parameter (total coliform bacteria, or a chemical NCh409/1 lists as of importance for health, such as "
    "arsenic, lead, nitrate, metals, solvents, pesticides or disinfection by-products) the most recent result "
    "SISS published was 'No Cumple' (does not comply) and no passing result has been published since. 'Worth "
    "knowing' means a health-based parameter failed earlier in those 12 months and a later result passed, or an "
    "indicator failed: turbidity, free chlorine, or a taste, odour or appearance parameter (colour, chloride, "
    "pH, sulfate ...). 'No concerns on record' means results were published and none of that happened. 'No "
    "recent tests' means no result was published in those 12 months. A month the company did not report "
    "('No Informado') does not change the level but is shown on the page."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== cl {step}", flush=True)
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

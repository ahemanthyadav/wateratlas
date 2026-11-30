"""Export the published data files into site/static/v1/.

Usage:  uv run python -m pipeline.export

These files are the project's API: the website reads them, and a future app
or backend would read the same ones. Keys are stable ids (PWSID, county FIPS).
Changing the shape of a file in a way that breaks readers means a new /v2/.

  meta.json                 build info, thresholds, national totals
  counties.geojson          county shapes + every county_summary column
  states.geojson            state outlines
  tiles/areas.pmtiles       service areas of active systems (vector tiles, z4-11)
  county/<fips>.json        the county's summary and its community water systems
  county/<fips>.other.json  its other public systems (schools, campgrounds, ...)
  system/<pwsid>.json       full record of a community water system, including the
                            per-contaminant quality panel (see quality.py)
  state/<ST>.json           counties of a state, as a table
  index/counties.json       search index: counties
  index/systems.json        search index: community systems
  index/zips.json           ZIP search: ZIP -> interior point + systems serving it
  index/prerender.json      which pages the site should pre-render
  changes/latest.json       new health-based violations in this extract
  download/*.csv|.parquet   bulk tables
"""
from __future__ import annotations

import json
import shutil
from collections import defaultdict
from pathlib import Path

from .config import OUT, PFOA_PFOS_LIMIT
from .db import connect, rows
from .quality import panel

# EPA's 2024 limits, shown per chemical. Only PFOA/PFOS drive the pfas_over
# flag (see system_summary.sql): EPA proposed in May 2026 to withdraw the other
# three, so a flag built on them could vanish with the rule.
PFAS_LIMITS_UG_L = {"PFOA": PFOA_PFOS_LIMIT, "PFOS": PFOA_PFOS_LIMIT,
                    "PFHxS": 0.010, "PFNA": 0.010, "HFPO-DA": 0.010}
PRERENDER_MIN_POP = 3300      # community systems at least this big get a pre-rendered page
MAX_VIOLS = 150               # health-based violations listed per system (newest first)
SOURCE_TYPES = {"WL": "wells", "IN": "intakes", "SP": "springs"}


def clean(d: dict) -> dict:
    """Drop empty values and make dates JSON-friendly; keeps files small.
    Readers must treat a missing key as null / false. Zero is kept."""
    out = {}
    for k, v in d.items():
        if v is None or v is False or v == "" or v == [] or v == {}:
            continue
        out[k] = v.isoformat() if hasattr(v, "isoformat") else v
    return out


def round_coords(o, nd: int):
    if isinstance(o, float):
        return round(o, nd)
    if isinstance(o, list):
        return [round_coords(x, nd) for x in o]
    return o


def write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, separators=(",", ":"), ensure_ascii=False))


def grouped(con, sql: str, key: str = "pwsid") -> dict[str, list[dict]]:
    out: dict[str, list] = defaultdict(list)
    for r in rows(con, sql):
        out[r.pop(key)].append(clean(r))
    return out


def export() -> None:
    con = connect(read_only=True)
    con.execute("SET geometry_always_xy = true")
    # Start clean, but keep intl/: each country's own pipeline writes it.
    OUT.mkdir(parents=True, exist_ok=True)
    for child in OUT.iterdir():
        if child.name == "intl":
            continue
        shutil.rmtree(child) if child.is_dir() else child.unlink()

    # ---- meta ----------------------------------------------------------
    meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
    meta["national"] = rows(con, """
        SELECT (SELECT count(*) FROM county) AS counties,
               (SELECT count(*) FROM water_system WHERE is_active) AS systems,
               count(*) AS cws, sum(w.population_served) AS cws_pop,
               count(*) FILTER (s.status = 'act') AS cws_act,
               count(*) FILTER (s.status = 'watch') AS cws_watch,
               count(*) FILTER (s.mcl5_n > 0) AS cws_mcl5,
               count(*) FILTER (s.hb5_n > 0) AS cws_hb5,
               count(*) FILTER (s.lead_over) AS cws_lead_over,
               (SELECT count(*) FROM system_summary WHERE pfas_tested) AS pfas_tested,
               (SELECT count(*) FROM system_summary WHERE pfas_over) AS pfas_over,
               (SELECT count(*) FROM change WHERE kind = 'new_violation' AND health_based) AS new_hb_violations
        FROM water_system w JOIN system_summary s USING (pwsid) WHERE w.type = 'CWS'""")[0]
    write(OUT / "meta.json", meta)

    # ---- county and state shapes ----------------------------------------
    summary = {r["fips"]: r for r in rows(con, "SELECT * FROM county_summary")}
    feats = []
    for fips, gj in con.execute("SELECT fips, ST_AsGeoJSON(geom) FROM county ORDER BY fips").fetchall():
        g = json.loads(gj)
        g["coordinates"] = round_coords(g["coordinates"], 3)
        props = clean(summary[fips])
        props.pop("state_name", None)
        feats.append({"type": "Feature", "id": int(fips), "geometry": g, "properties": props})
    write(OUT / "counties.geojson", {"type": "FeatureCollection", "features": feats})

    st = []
    for state, gj in con.execute("""
            SELECT state, ST_AsGeoJSON(ST_Union_Agg(ST_Buffer(geom, 0)))
            FROM county GROUP BY state""").fetchall():
        g = json.loads(gj)
        g["coordinates"] = round_coords(g["coordinates"], 3)
        st.append({"type": "Feature", "geometry": g, "properties": {"state": state}})
    write(OUT / "states.geojson", {"type": "FeatureCollection", "features": st})

    # ---- service-area vector tiles ---------------------------------------
    (OUT / "tiles").mkdir()
    con.execute(f"""
        COPY (SELECT a.pwsid, w.name, a.geom
              FROM service_area a JOIN water_system w USING (pwsid) WHERE w.is_active)
        TO '{OUT / 'tiles' / 'areas.pmtiles'}'
        WITH (FORMAT GDAL, DRIVER 'PMTiles', SRS 'EPSG:4326', LAYER_NAME 'areas',
              DATASET_CREATION_OPTIONS ('MINZOOM=4', 'MAXZOOM=11', 'NAME=areas'))""")

    # ---- shared lookups ---------------------------------------------------
    codes = dict(con.execute(
        "SELECT code, description FROM ref_code WHERE value_type = 'CONTAMINANT_CODE'").fetchall())
    vcodes = dict(con.execute(
        "SELECT code, description FROM ref_code WHERE value_type = 'VIOLATION_CODE'").fetchall())
    since = meta["recent_since"]

    def viol(r: dict) -> dict:
        return clean({
            "what": codes.get(r["contaminant_code"]) or vcodes.get(r["violation_code"]),
            "kind": vcodes.get(r["violation_code"]), "cat": r["category"],
            "code": r["contaminant_code"], "paperwork": r["violation_code"] == "2E",
            "status": r["status"], "date": r["begin_date"], "fixed": r["rtc"],
            "new": r.get("is_new")})

    # All health-based violations per active system, newest first.
    viols: dict[str, list] = defaultdict(list)
    for r in rows(con, f"""
            SELECT v.pwsid, contaminant_code, violation_code, category, v.status, begin_date,
                   returned_to_compliance_date AS rtc,
                   first_reported > (SELECT value::DATE FROM meta WHERE key = 'changes_since') AS is_new
            FROM violation v JOIN system_summary USING (pwsid)
            WHERE is_health_based
            QUALIFY row_number() OVER (PARTITION BY v.pwsid ORDER BY begin_date DESC NULLS LAST) <= {MAX_VIOLS}
            ORDER BY v.pwsid, begin_date DESC NULLS LAST"""):
        viols[r["pwsid"]].append(viol(r))

    def recent(pwsid: str) -> list:
        """What the county list shows: last five years, or still open."""
        return [v for v in viols.get(pwsid, ())
                if v.get("date", "") >= since or v.get("status") in ("Unaddressed", "Addressed")][:8]

    pfas: dict[str, list] = defaultdict(list)
    for r in rows(con, """
            SELECT pwsid, contaminant, max(value) AS mx,
                   count(*) FILTER (detected) AS hits, count(*) AS n
            FROM ucmr5_result WHERE contaminant <> 'lithium'
            GROUP BY pwsid, contaminant HAVING count(*) FILTER (detected) > 0
            ORDER BY pwsid, mx DESC"""):
        lim = PFAS_LIMITS_UG_L.get(r["contaminant"])
        pfas[r["pwsid"]].append(clean({
            "c": r["contaminant"], "max_ppt": round(r["mx"] * 1000, 1),
            "hits": r["hits"], "n": r["n"],
            "limit_ppt": lim * 1000 if lim else None, "over": bool(lim and r["mx"] > lim)}))

    buys = grouped(con, """
        SELECT DISTINCT f.pwsid, f.seller_pwsid AS pwsid2, f.seller_name AS name,
               (SELECT w.type = 'CWS' AND w.is_active FROM water_system w WHERE w.pwsid = f.seller_pwsid) AS page
        FROM facility f WHERE f.is_active AND f.seller_name IS NOT NULL ORDER BY 1, 3""")

    # ---- per-county files -------------------------------------------------
    by_county: dict[str, list] = defaultdict(list)
    for r in rows(con, """
            SELECT sc.fips, w.pwsid, w.name, w.type, w.primary_source AS src,
                   w.owner_type AS owner, w.population_served AS pop,
                   round(coalesce(w.population_served, 0) * sc.pop_share)::BIGINT AS pop_here,
                   w.service_connections AS conns, w.is_wholesaler AS wholesale,
                   w.is_school_or_daycare AS school, w.phone,
                   s.n_counties, s.viol5_n, s.hb5_n, s.mcl5_n, s.open_n, s.open_hb_n,
                   round(s.pb90_latest * 1000, 1) AS pb90_ppb, s.pb90_date,
                   s.lead_over, s.pfas_tested, s.pfas_detected, s.pfas_over, s.status,
                   EXISTS (SELECT 1 FROM service_area a WHERE a.pwsid = w.pwsid) AS mapped
            FROM system_county sc
            JOIN water_system w USING (pwsid)
            JOIN system_summary s USING (pwsid)
            ORDER BY sc.fips, (w.type = 'CWS') DESC, pop_here DESC"""):
        fips = r.pop("fips")
        p = r["pwsid"]
        r["viols"] = recent(p)
        r["pfas"] = pfas.get(p)
        r["buys_from"] = [b["name"] for b in buys.get(p, ())][:5]
        by_county[fips].append(clean(r))
    # Community systems go in the main file (it is inlined into the pre-rendered
    # page); the long tail of schools, campgrounds and so on loads on demand.
    for fips, s in summary.items():
        systems = by_county.get(fips, [])
        write(OUT / "county" / f"{fips}.json",
              {"county": clean(s), "systems": [x for x in systems if x["type"] == "CWS"]})
        write(OUT / "county" / f"{fips}.other.json", [x for x in systems if x["type"] != "CWS"])

    # ---- per-state tables -------------------------------------------------
    by_state: dict[str, list] = defaultdict(list)
    for s in summary.values():
        by_state[s["state"]].append(clean(s))
    for state, cs in by_state.items():
        cs.sort(key=lambda c: c["name"])
        write(OUT / "state" / f"{state}.json",
              {"state": state, "name": cs[0].get("state_name", state), "counties": cs})

    # ---- per-system files (community systems) ----------------------------
    counties_of = grouped(con, """
        SELECT sc.pwsid, k.fips, k.full_name AS name, k.state, round(sc.pop_share, 3) AS share
        FROM system_county sc JOIN county k USING (fips)
        ORDER BY sc.pwsid, sc.pop_share DESC""")
    by_year = grouped(con, """
        SELECT v.pwsid, year(begin_date) AS y,
               count(*) FILTER (is_health_based AND violation_code <> '2E') AS hb,
               count(*) FILTER (NOT (is_health_based AND violation_code <> '2E')) AS other
        FROM violation v JOIN system_summary USING (pwsid)
        WHERE begin_date >= DATE '1990-01-01'
          AND begin_date <= (SELECT value::DATE FROM meta WHERE key = 'sdwis_asof')
        GROUP BY ALL ORDER BY 1, 2""")
    lead = grouped(con, """
        SELECT pwsid, end_date AS d, round(max(measure) * 1000, 1) AS ppb
        FROM lead_copper_sample
        WHERE contaminant = 'PB90' AND unit = 'mg/L' AND measure IS NOT NULL
          AND end_date BETWEEN DATE '1992-01-01' AND (SELECT value::DATE FROM meta WHERE key = 'sdwis_asof')
        GROUP BY ALL ORDER BY 1, 2""")
    sells = grouped(con, """
        SELECT DISTINCT f.seller_pwsid AS pwsid, w.pwsid AS pwsid2, w.name, w.population_served AS pop,
               w.type = 'CWS' AS page
        FROM facility f JOIN water_system w ON w.pwsid = f.pwsid
        WHERE f.is_active AND w.is_active AND f.seller_pwsid IS NOT NULL
        ORDER BY 1, 4 DESC NULLS LAST""")
    sources: dict[str, dict] = defaultdict(dict)
    for pwsid, t, n in con.execute("""
            SELECT pwsid, type, count(*) FROM facility
            WHERE is_active AND is_source AND type IN ('WL', 'IN', 'SP') GROUP BY ALL""").fetchall():
        sources[pwsid][SOURCE_TYPES[t]] = n
    zips = dict(con.execute(
        "SELECT pwsid, list(DISTINCT zip ORDER BY zip) FROM system_zip WHERE zip IS NOT NULL GROUP BY pwsid").fetchall())
    bbox = {p: [round(x, 4) for x in b] for p, *b in con.execute("""
        SELECT pwsid, min(ST_XMin(geom)), min(ST_YMin(geom)), max(ST_XMax(geom)), max(ST_YMax(geom))
        FROM service_area WHERE NOT ST_IsEmpty(geom) GROUP BY pwsid""").fetchall()}
    changes = grouped(con, "SELECT pwsid, kind, date, health_based AS hb, what, detail FROM change ORDER BY pwsid, date DESC")
    peers = {(r["state"], r["pop_cat"]): clean(r) for r in rows(con, "SELECT * FROM peer_group")}

    # Measured levels: for each analyte, the latest year the system has data for,
    # plus the yearly averages behind it.
    measured: dict[str, list] = defaultdict(list)
    for r in rows(con, """
            SELECT m.pwsid, a.code, a.key, a.slug, a.name, a.unit, a.limit_value::DOUBLE AS lim,
                   arg_max(m.avg_value, m.year) AS v, arg_max(m.max_value, m.year) AS vmax,
                   arg_max(m.n, m.year) AS n, max(m.year) AS year,
                   list({'y': m.year, 'v': round(m.avg_value, 3)::DOUBLE} ORDER BY m.year) AS trend
            FROM measured_level m JOIN analyte a ON a.key = m.analyte
            JOIN system_summary USING (pwsid)
            GROUP BY ALL ORDER BY m.pwsid, a.code"""):
        measured[r["pwsid"]].append({
            "slug": r["slug"], "name": r["name"], "unit": r["unit"], "limit": r["lim"],
            "v": round(r["v"], 2), "vmax": round(r["vmax"], 2) if r["vmax"] is not None else None,
            "n": r["n"], "when": str(r["year"]), "basis": "average",
            "trend": r["trend"] if len(r["trend"]) > 1 else None})

    index, prerender_systems = [], []
    for r in rows(con, """
            SELECT w.pwsid, w.name, w.type, w.state, w.primary_source AS src, w.owner_type AS owner,
                   w.population_served AS pop, w.pop_cat, w.service_connections AS conns,
                   w.is_wholesaler AS wholesale, w.mail_city AS city, w.phone,
                   s.n_counties, s.viol5_n, s.hb5_n, s.mcl5_n, s.hb_all_n, s.open_n, s.open_hb_n,
                   round(s.pb90_latest * 1000, 1) AS pb90_ppb, s.pb90_date, s.lead_over,
                   s.pfas_tested, s.pfas_detected, s.pfas_over, s.pfas_last_date, s.status,
                   k.full_name AS main_county
            FROM water_system w JOIN system_summary s USING (pwsid)
            LEFT JOIN county k ON k.fips = s.main_fips
            WHERE w.type = 'CWS' ORDER BY w.population_served DESC NULLS LAST"""):
        p = r["pwsid"]
        main_county = r.pop("main_county")
        index.append([p, r["name"], r["state"] or "", main_county or "", r["pop"] or 0])
        if (r["pop"] or 0) >= PRERENDER_MIN_POP:
            prerender_systems.append(p)
        r.update(
            quality=[clean(q) for q in panel(r, viols.get(p, []), [clean(m) for m in measured.get(p, [])],
                                             pfas.get(p, []), since)],
            counties=counties_of.get(p), viols=viols.get(p), by_year=by_year.get(p),
            lead=lead.get(p, [])[-60:], pfas=pfas.get(p),
            buys_from=[{"pwsid": b.get("pwsid2"), "name": b["name"], "page": b.get("page", False)}
                       for b in buys.get(p, ())][:8],
            sells_to=[{"pwsid": b["pwsid2"], "name": b["name"], "pop": b.get("pop"), "page": b.get("page", False)}
                      for b in sells.get(p, ())][:12],
            sells_to_n=len(sells.get(p, ())),
            sources=sources.get(p), zips=(zips.get(p) or [])[:60], bbox=bbox.get(p),
            changes=changes.get(p, [])[:20],
            peers={"state": peers.get((r["state"], r["pop_cat"])), "us": peers.get(("US", r["pop_cat"]))},
        )
        write(OUT / "system" / f"{p}.json", clean(r))

    # ---- indexes ----------------------------------------------------------
    write(OUT / "index" / "systems.json", index)
    write(OUT / "index" / "counties.json", sorted(
        ([s["fips"], f'{s["full_name"]}, {s["state"]}', s["population"] or 0] for s in summary.values()),
        key=lambda c: -c[2]))
    # ZIP search: ZIP -> [lon, lat] of the ZCTA's interior point (null when the ZIP has
    # no ZCTA, e.g. PO boxes), then the community systems that report serving it,
    # largest first. Read in the browser only; nothing typed leaves the page.
    paged = {row[0]: row[4] for row in index}
    by_zip: dict[str, list] = defaultdict(list)
    for p_, z in con.execute("SELECT DISTINCT pwsid, zip FROM system_zip WHERE zip SIMILAR TO '[0-9]{5}'").fetchall():
        if p_ in paged:
            by_zip[z].append(p_)
    pts = {z: (round(lon, 4), round(lat, 4)) for z, lat, lon in
           con.execute("SELECT zip, lat, lon FROM zcta WHERE lat IS NOT NULL").fetchall()}
    write(OUT / "index" / "zips.json", {
        z: [*(pts.get(z) or (None, None)), sorted(by_zip.get(z, []), key=lambda x: -paged[x])]
        for z in sorted(set(pts) | set(by_zip))})

    write(OUT / "index" / "prerender.json", {
        "counties": sorted(summary), "states": sorted(by_state), "systems": prerender_systems})

    write(OUT / "changes" / "latest.json", {
        "since": meta["changes_since"], "through": meta["sdwis_asof"],
        "items": [clean(r) for r in rows(con, """
            SELECT c.pwsid, w.name, w.state, k.full_name AS county, k.fips, w.population_served AS pop,
                   c.date, c.what, c.detail
            FROM change c JOIN water_system w USING (pwsid) JOIN system_summary s USING (pwsid)
            LEFT JOIN county k ON k.fips = s.main_fips
            WHERE c.kind = 'new_violation' AND c.health_based AND w.type = 'CWS'
            ORDER BY w.population_served DESC NULLS LAST LIMIT 500""")]})

    # ---- bulk downloads ---------------------------------------------------
    (OUT / "download").mkdir()
    systems_sql = """
        SELECT w.pwsid, w.name, w.type, w.state, w.primary_source, w.owner_type,
               w.population_served, w.service_connections, w.is_wholesaler, s.* EXCLUDE (pwsid)
        FROM water_system w JOIN system_summary s USING (pwsid) ORDER BY w.pwsid"""
    for name, sql in (("counties", "SELECT * FROM county_summary ORDER BY fips"),
                      ("water_systems", systems_sql),
                      ("system_county", "SELECT * FROM system_county ORDER BY pwsid, fips")):
        con.execute(f"COPY ({sql}) TO '{OUT / 'download' / (name + '.csv')}' (HEADER)")
        con.execute(f"COPY ({sql}) TO '{OUT / 'download' / (name + '.parquet')}' (FORMAT PARQUET)")

    con.close()
    files = [f for f in OUT.rglob("*") if f.is_file()]
    print(f"  {OUT}: {len(files):,} files, {sum(f.stat().st_size for f in files) / 1e6:.0f} MB")
    print(f"  pre-render: {len(summary):,} counties, {len(by_state)} states, {len(prerender_systems):,} utilities")


if __name__ == "__main__":
    export()

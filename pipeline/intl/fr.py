"""France: official tap-water test results per supply zone (UDI) and commune.

Usage:  uv run python -m pipeline.intl.fr [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: Ministère chargé de la santé, "Résultats du contrôle sanitaire de l'eau
distribuée commune par commune" (data.gouv.fr, Licence Ouverte 2.0): one ZIP per
year with the samples (PLV), the analysis results (RESULT) and the
commune <-> zone links (COM_UDI). Commune names and populations come from the
Etalab "Découpage administratif" API (geo.api.gouv.fr, INSEE data, Licence
Ouverte 2.0). Commune outlines for the map come from Etalab's
contours administratifs (Licence Ouverte 2.0). Postcode search uses La Poste's
Base officielle des codes postaux (Licence Ouverte 2.0). Nothing else is used; zone outlines are not (see docs/intl/fr.md).

Raw ZIPs are kept in data/raw/intl/fr/ (with dated hard-linked snapshots); the
big text files inside are extracted one year at a time, loaded, and deleted.
"""
from __future__ import annotations

import datetime as dt
import json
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

CC = "fr"
RAW_FR = RAW / "intl" / CC
DB_FR = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_FR = OUT / "intl" / CC
DATASET_API = ("https://www.data.gouv.fr/api/1/datasets/"
               "resultats-du-controle-sanitaire-de-leau-distribuee-commune-par-commune/")
DATASET_PAGE = ("https://www.data.gouv.fr/datasets/"
                "resultats-du-controle-sanitaire-de-leau-distribuee-commune-par-commune/")
GEO_API = "https://geo.api.gouv.fr"
# Commune outlines for the map (Etalab, from IGN Admin Express; Licence Ouverte 2.0),
# simplified to 100 m. Supply-zone outlines are not used: they are not openly licensed.
CONTOURS = "https://etalab-datasets.geo.data.gouv.fr/contours-administratifs/2026/geojson/communes-100m.geojson.gz"
CONTOURS_PAGE = "https://www.data.gouv.fr/datasets/contours-administratifs/"
# Postcode -> INSEE commune (La Poste; Licence Ouverte 2.0), for the search box only.
POSTCODES = "https://data.laposte.fr/data-fair/api/v1/datasets/laposte-hexasmal/raw"
POSTCODES_PAGE = "https://www.data.gouv.fr/datasets/base-officielle-des-codes-postaux/"

WINDOW_YEARS = 4          # current year + the 3 before it (see 04_zone_summary.sql)
PRERENDER_MIN_POP = 10_000  # communes at least this big get a pre-rendered page
PRERENDER_MAX_ZONES = 900   # plus the zones that serve the most people (estimated)
MAX_FAILED = 60             # failed results listed per zone page, newest first


# ---------------------------------------------------------------- fetch

def _api_resources() -> dict[str, str]:
    req = urllib.request.Request(DATASET_API, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    return {res["title"]: res["url"] for res in d["resources"]}


def _years_on_disk() -> list[int]:
    return sorted(int(p.stem.split("-")[1]) for p in RAW_FR.glob("dis-[0-9][0-9][0-9][0-9].zip"))


def fetch(refresh: bool = False) -> None:
    RAW_FR.mkdir(parents=True, exist_ok=True)
    try:
        res = _api_resources()
    except OSError as e:  # offline: reuse what is on disk
        if not _years_on_disk():
            raise
        print(f"[warn] data.gouv.fr API unreachable ({e}); reusing raw files")
        res = {}
    years = sorted(int(t[4:8]) for t in res if t.startswith("dis-") and t.endswith(".zip")
                   and t[4:8].isdigit() and "dept" not in t) or _years_on_disk()
    last = max(years)
    for y in range(last - WINDOW_YEARS + 1, last + 1):
        title = f"dis-{y}.zip"
        if title in res:
            # A changed URL means the ministry replaced the file (monthly for the
            # current year, occasional back-fills for earlier ones).
            meta = RAW_FR / f"{title}.meta.json"
            changed = meta.exists() and json.loads(meta.read_text()).get("url") != res[title]
            fetch_source(Source(f"intl-{CC}", res[title], f"intl/{CC}/{title}"), force=refresh or changed)
    # Old years outside the window are not needed any more.
    for p in RAW_FR.glob("dis-*.zip"):
        if int(p.stem.split("-")[1]) < last - WINDOW_YEARS + 1:
            print(f"[drop] {p.name} (outside the window)")
            p.unlink()
    geo = [("communes", f"{GEO_API}/communes?fields=code,nom,population,codeDepartement,codeRegion&format=json"),
           ("communes-deleguees", f"{GEO_API}/communes_associees_deleguees?fields=code,nom,chefLieu,type&format=json"),
           ("departements", f"{GEO_API}/departements?fields=code,nom,codeRegion"),
           ("regions", f"{GEO_API}/regions?fields=code,nom")]
    for name, url in geo:
        fetch_source(Source(f"intl-{CC}", url, f"intl/{CC}/{name}.json"), force=refresh)
    fetch_source(Source(f"intl-{CC}", CONTOURS, f"intl/{CC}/communes-100m.geojson.gz"), force=refresh)
    fetch_source(Source(f"intl-{CC}", POSTCODES, f"intl/{CC}/codes-postaux.csv"), force=refresh)


def export_map(con) -> None:
    """communes.pmtiles: commune outlines with the most serious status among the supply
    zones that serve each commune (layer 'communes'); 'act_some' when only some of them
    need attention."""
    src = RAW_FR / "communes-100m.geojson.gz"
    if not src.exists():
        print("  [warn] no commune outlines; communes.pmtiles not written")
        return
    con.execute("INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;")
    dest = OUT_FR / "communes.pmtiles"
    dest.unlink(missing_ok=True)
    con.execute(f"""
        COPY (SELECT g.code, coalesce(c.name, g.nom) AS name,
                     -- 'act_some': only some of the zones serving the commune need attention
                     CASE WHEN c.worst = 'act' AND c.n_act < c.n_zones THEN 'act_some' ELSE c.worst END AS status,
                     c.n_zones AS zones, c.n_act AS zones_act, g.geom
              FROM ST_Read('/vsigzip/{src}') g LEFT JOIN commune_summary c USING (code))
        TO '{dest}'
        WITH (FORMAT GDAL, DRIVER 'PMTiles', SRS 'EPSG:4326', LAYER_NAME 'communes',
              DATASET_CREATION_OPTIONS ('MINZOOM=4', 'MAXZOOM=10', 'NAME=communes', 'MAX_SIZE=4000000', 'MAX_FEATURES=1000000', 'SIMPLIFICATION=1'))""")
    n, matched = con.execute(f"""SELECT count(*), count(c.code) FROM ST_Read('/vsigzip/{src}') g
                                 LEFT JOIN commune_summary c USING (code)""").fetchone()
    print(f"  map: {matched:,} of {n:,} commune outlines matched; {dest.stat().st_size / 1e6:.1f} MB")
    if matched < 0.97 * n:
        raise SystemExit("map: too few commune outlines matched the commune summary")


def export_postcodes(con) -> None:
    """postcodes.json: code postal -> commune pages, largest commune first
    (docs/INTERNATIONAL.md, "Postcode search")."""
    codes: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT cp, code, name, note FROM postcode ORDER BY cp, rank"):
        t = [f"/fr/commune/{r['code']}", r["name"]]
        if r["note"]:
            t.append(r["note"])
        codes[r["cp"]].append(t)
    dest = OUT_FR / "postcodes.json"
    write(dest, {"name": "code postal", "pattern": "^\\d{5}$", "example": "69003",
                 "note": "A code postal often covers several communes; they are listed largest first. "
                         "Each commune page lists the supply zones that serve it.",
                 "codes": codes})
    print(f"  postcodes: {len(codes):,} codes; {dest.stat().st_size / 1e6:.2f} MB")


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_FR.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_FR), read_only=read_only)


def build() -> None:
    years = _years_on_disk()[-WINDOW_YEARS:]
    if not years:
        sys.exit("no raw files: run the fetch step first")
    DB_FR.unlink(missing_ok=True)
    con = connect()
    con.execute("SET preserve_insertion_order = false")
    tmp = RAW_FR / "_extract"
    for y in years:
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        with zipfile.ZipFile(RAW_FR / f"dis-{y}.zip") as z:
            names = {n.split("_")[1]: n for n in z.namelist()}  # PLV, RESULT, COM
            for n in names.values():
                z.extract(n, tmp)
        run(con, "intl/fr/01_load", year=y, plv=tmp / names["PLV"],
            result=tmp / names["RESULT"], com_udi=tmp / names["COM"])
        shutil.rmtree(tmp)
    geo = {k: RAW_FR / f"{k}.json" for k in ("communes", "communes-deleguees", "departements", "regions")}
    run(con, "intl/fr/02_prepare", built=dt.date.today().isoformat(), first_year=years[0],
        communes=geo["communes"], deleguees=geo["communes-deleguees"],
        departements=geo["departements"], regions=geo["regions"])
    run(con, "intl/fr/03_results")
    run(con, "intl/fr/04_zone_summary")
    run(con, "intl/fr/05_commune_summary")
    run(con, "intl/fr/06_postcode", postcodes=RAW_FR / "codes-postaux.csv", deleguees=geo["communes-deleguees"])
    # Staging and the full result table (35M rows): everything published is in
    # the derived tables, and the raw ZIPs stay on disk for ad-hoc work.
    for t in ("result_raw", "plv_raw", "result"):
        con.execute(f"DROP TABLE {t}")
    con.execute("CHECKPOINT")
    con.close()
    # DuckDB does not shrink a file after DROP; copying the database does.
    small = DB_FR.with_suffix(".tmp.duckdb")
    small.unlink(missing_ok=True)
    con = duckdb.connect()
    con.execute(f"ATTACH '{DB_FR}' AS a (READ_ONLY); ATTACH '{small}' AS b; COPY FROM DATABASE a TO b;")
    con.close()
    small.replace(DB_FR)


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("zone id is unique", "SELECT count(*) - count(DISTINCT id) FROM zone_summary", 0, 0),
    ("commune code is unique", "SELECT count(*) - count(DISTINCT code) FROM commune_summary", 0, 0),
    ("sample key is unique", "SELECT count(*) FROM (SELECT 1 FROM sample GROUP BY referenceprel, cdreseau HAVING count(*) > 1)", 0, 0),
    ("supply zones in the current lists", "SELECT count(*) FROM zone_summary WHERE current", 20000, 30000),
    ("zones only in older lists (%)", "SELECT 100.0 * count(*) FILTER (NOT current) / count(*) FROM zone_summary", 0, 10),
    ("communes linked to a zone", "SELECT count(*) FROM commune_summary", 30000, 36000),
    ("communes matched to INSEE population (%)", "SELECT 100.0 * count(pop) / count(*) FROM commune_summary", 97, 100),
    ("samples in the window (thousands)", "SELECT count(DISTINCT referenceprel) / 1e3 FROM sample", 500, INF),
    ("results with a limit or reference in the window (millions)", "SELECT n_results / 1e6 FROM meta_counts", 20, INF),
    ("data_through is within 5 months of the build", "SELECT date_diff('day', data_through, built) FROM meta_window", 0, 150),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM zone_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every zone with an unresolved health failure is act", "SELECT count(*) FROM zone_summary WHERE n_open > 0 AND status <> 'act'", 0, 0),
    ("act zones (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM zone_summary", 2, 30),
    ("ok zones (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM zone_summary", 20, 90),
    ("unknown zones (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM zone_summary", 0, 5),
    # The per-result limit test must agree with the ministry's own per-sample verdict.
    ("samples flagged non-conform with a failing result found (%)", """
        SELECT 100.0 * count(*) FILTER (n_over > 0) / count(*) FROM (
          SELECT s.referenceprel, count(f.referenceprel) n_over FROM sample s
          LEFT JOIN failure f ON f.referenceprel = s.referenceprel AND f.cdreseau = s.cdreseau AND f.kind = 'limit'
          WHERE s.conf_bact = 'N' OR s.conf_chim = 'N' GROUP BY 1)""", 90, 100),
    ("results over a limit in samples flagged conform (%)", """
        SELECT 100.0 * count(*) FILTER (s.conf_bact = 'C' AND s.conf_chim = 'C') / count(*)
        FROM failure f JOIN sample s USING (referenceprel, cdreseau) WHERE f.kind = 'limit'""", 0, 10),
    # Known places
    ("Paris has its zones", "SELECT n_zones FROM commune_summary WHERE code = '75056'", 3, 10),
    ("Paris CENTRE zone is run by Eau de Paris", "SELECT count(*) FROM zone_summary WHERE id = '075000221' AND operator ILIKE '%EAU DE PARIS%'", 1, 1),
    ("zones with a lead result", "SELECT count(*) FROM zone_card WHERE grp = 'lead'", 5000, INF),
    ("PFAS (sum of 20) tested zones", "SELECT count(*) FROM zone_card WHERE grp = 'pfas'", 1000, INF),
    ("median nitrate is plausible (mg/L)", "SELECT median(value) FROM zone_card WHERE grp = 'nitrate'", 2, 25),
    ("no result dated after data_through", "SELECT count(*) FROM sample WHERE dateprel > (SELECT data_through FROM meta_window)", 0, 0),
    # Postcode search (06_postcode.sql)
    ("postcodes with a commune page", "SELECT count(DISTINCT cp) FROM postcode", 5900, 6600),
    ("postcode -> commune pairs", "SELECT count(*) FROM postcode", 33000, 40000),
    ("postcode pair is unique", "SELECT count(*) - count(DISTINCT (cp, code)) FROM postcode", 0, 0),
    ("postcodes of mainland France and the DOM with a page (%)", f"""
        SELECT 100.0 * count(DISTINCT p.cp) / count(DISTINCT r.cp) FROM postcode_raw r
        LEFT JOIN postcode p USING (cp) WHERE r.cp NOT LIKE '98%' AND r.cp <> '97500'""", 99, 100),
    ("75011 leads to Paris", "SELECT count(*) FROM postcode WHERE cp = '75011' AND code = '75056' AND rank = 1", 1, 1),
    ("69003 leads to Lyon", "SELECT count(*) FROM postcode WHERE cp = '69003' AND code = '69123' AND rank = 1", 1, 1),
    ("13008 leads to Marseille", "SELECT count(*) FROM postcode WHERE cp = '13008' AND code = '13055' AND rank = 1", 1, 1),
    ("33000 leads to Bordeaux", "SELECT count(*) FROM postcode WHERE cp = '33000' AND code = '33063' AND rank = 1", 1, 1),
    ("01400 lists Châtillon-sur-Chalaronne first", "SELECT count(*) FROM postcode WHERE cp = '01400' AND code = '01093' AND rank = 1", 1, 1),
    ("97400 leads to Saint-Denis (La Réunion)", "SELECT count(*) FROM postcode WHERE cp = '97400' AND code = '97411'", 1, 1),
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
    if OUT_FR.exists():
        shutil.rmtree(OUT_FR)

    # Cards and failed results, grouped per zone.
    cards: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * FROM zone_card ORDER BY id, grp_order"):
        r.pop("grp_order")
        cards[r.pop("id")].append(clean(r))
    failed: dict[str, list] = defaultdict(list)
    for r in rows(con, f"""
            SELECT cdreseau AS id, dateprel AS date, name, rq, unit, limitequal AS lim, refqual AS ref, kind,
                   derog, open, grp
            FROM (SELECT *, row_number() OVER (PARTITION BY cdreseau ORDER BY dateprel DESC, kind, name) rn FROM failure)
            WHERE rn <= {MAX_FAILED} ORDER BY id, date DESC, kind, name"""):
        failed[r.pop("id")].append(clean(r))
    open_params: dict[str, list] = defaultdict(list)
    # One line per parameter: the highest result on its latest test date.
    for r in rows(con, """SELECT cdreseau AS id, arg_max(name, value) AS name, arg_max(rq, value) AS rq,
                                 arg_max(unit, value) AS unit, arg_max(limitequal, value) AS lim,
                                 max(dateprel) AS date, any_value(grp) AS grp
                          FROM open_failure GROUP BY cdreseau, cdparametre ORDER BY id, date DESC, name"""):
        open_params[r.pop("id")].append(clean(r))
    zone_communes: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT zc.cdreseau AS id, zc.insee AS code, coalesce(cs.name, zc.commune) AS name,
                                 cs.pop, zc.quartiers
                          FROM zone_commune zc LEFT JOIN commune_summary cs ON cs.code = zc.insee
                          ORDER BY id, cs.pop DESC NULLS LAST, name"""):
        zone_communes[r.pop("id")].append(clean(r))

    zones = rows(con, "SELECT * FROM zone_summary")
    for z in zones:
        zid = z["id"]
        doc = clean({**{k: v for k, v in z.items() if k != "est_pop"},
                     "communes": zone_communes.get(zid), "cards": cards.get(zid),
                     "open": open_params.get(zid), "failed": failed.get(zid)})
        write(OUT_FR / "zone" / f"{zid}.json", doc)

    zone_brief = {z["id"]: clean({"id": z["id"], "name": z["name"], "status": z["status"], "current": z["current"],
                                  "operator": z["operator"], "last": z["last_sample"]}) for z in zones}
    links: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT insee, cdreseau, quartiers FROM zone_commune ORDER BY insee, cdreseau"):
        links[r["insee"]].append(clean({**zone_brief[r["cdreseau"]], "quartiers": r["quartiers"]}))
    communes = rows(con, "SELECT * FROM commune_summary")
    for c in communes:
        write(OUT_FR / "commune" / f"{c['code']}.json", clean({**c, "zones": links.get(c["code"])}))

    # Search: communes and zones, matched in the browser only.
    search = [clean({"id": c["code"], "name": c["name"], "kind": "commune", "sub": c["dept_name"]})
              for c in sorted(communes, key=lambda c: -(c["pop"] or 0))]
    def zone_sub(z):
        main = zone_communes.get(z["id"], [{}])[0].get("name")
        parts = [p for p in (main, z["dept_name"]) if p]
        return ", ".join(dict.fromkeys(parts))  # "Paris, Paris" -> "Paris"
    search += [clean({"id": z["id"], "name": z["name"], "kind": "zone", "sub": zone_sub(z)})
               for z in sorted(zones, key=lambda z: -(z["est_pop"] or 0))]
    write(OUT_FR / "search.json", search)

    pages = ["/fr"]
    pages += [f"/fr/commune/{c['code']}" for c in communes if (c["pop"] or 0) >= PRERENDER_MIN_POP]
    big = sorted((z for z in zones if z["est_pop"] and z["current"]), key=lambda z: -z["est_pop"])[:PRERENDER_MAX_ZONES]
    pages += [f"/fr/zone/{z['id']}" for z in big]
    write(OUT_FR / "prerender.json", pages)
    export_map(con)
    export_postcodes(con)

    status_n = {r["status"]: r["n"] for r in rows(con, "SELECT status, count(*) n FROM zone_summary WHERE current GROUP BY 1")}
    by_region = rows(con, """SELECT region AS code, region_name AS name, count(*) zones,
            count(*) FILTER (status = 'act') act, count(*) FILTER (status = 'watch') watch,
            count(*) FILTER (status = 'ok') ok, count(*) FILTER (status = 'unknown') unknown
        FROM zone_summary WHERE current GROUP BY ALL ORDER BY name""")
    act_drivers = rows(con, """SELECT name, count(DISTINCT cdreseau) AS zones FROM open_failure
                               WHERE cdreseau IN (SELECT id FROM zone_summary WHERE current)
                               GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 6""")
    geo_meta = json.loads((RAW_FR / "communes.json.meta.json").read_text())
    dis_meta = json.loads(sorted(RAW_FR.glob("dis-*.zip.meta.json"))[-1].read_text())
    pc_meta = json.loads((RAW_FR / "codes-postaux.csv.meta.json").read_text())
    meta = {
        "country": CC, "name": "France", "built": w["built"].isoformat(),
        "data_through": w["data_through"].isoformat(), "window_start": w["window_start"].isoformat(),
        "unit": "supply zone", "units": "supply zones",
        "status_rule": STATUS_RULE.format(since=w["window_start"].year),
        "sources": [
            {"name": "Résultats du contrôle sanitaire de l'eau distribuée commune par commune",
             "publisher": "Ministère chargé de la santé (DGS) / Agences régionales de santé, via data.gouv.fr",
             "url": DATASET_PAGE, "licence": "Licence Ouverte 2.0",
             "licence_url": "https://www.etalab.gouv.fr/licence-ouverte-open-licence/",
             "attribution": "Ministère chargé de la santé – SISE-Eaux, résultats du contrôle sanitaire de l'eau distribuée "
                            f"(data.gouv.fr, files of {dis_meta['vintage']})",
             "retrieved": dis_meta["fetched"]},
            {"name": "Découpage administratif (communes, populations légales)",
             "publisher": "INSEE, via the Etalab geo.api.gouv.fr API",
             "url": "https://geo.api.gouv.fr/decoupage-administratif", "licence": "Licence Ouverte 2.0",
             "licence_url": "https://www.etalab.gouv.fr/licence-ouverte-open-licence/",
             "attribution": "INSEE – populations légales; Etalab – API Découpage administratif",
             "retrieved": geo_meta["fetched"]},
            {"name": "Contours administratifs – communes 2026, 100 m (map only)",
             "publisher": "Etalab, from IGN Admin Express", "url": CONTOURS_PAGE, "licence": "Licence Ouverte 2.0",
             "licence_url": "https://www.etalab.gouv.fr/licence-ouverte-open-licence/",
             "attribution": "IGN – Admin Express; Etalab – contours administratifs",
             "retrieved": geo_meta["fetched"]},
            {"name": "Base officielle des codes postaux (postcode search only)",
             "publisher": "La Poste, via data.gouv.fr", "url": POSTCODES_PAGE, "licence": "Licence Ouverte 2.0",
             "licence_url": "https://www.etalab.gouv.fr/licence-ouverte-open-licence/",
             "attribution": f"La Poste – Base officielle des codes postaux (version of {pc_meta['vintage']})",
             "retrieved": pc_meta["fetched"]},
        ],
        "counts": {"zones": sum(1 for z in zones if z["current"]), "zones_older": sum(1 for z in zones if not z["current"]),
                   "communes": len(communes),
                   "samples": counts["n_samples"], "results": counts["n_results"],
                   **{f"status_{k}": v for k, v in sorted(status_n.items())}},
        "regions": [clean(r) for r in by_region],
        "act_drivers": act_drivers,
    }
    write(OUT_FR / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_FR.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_FR.rglob("*.json")) / 1e6
    print(f"  wrote {n} files ({size:.0f} MB) to {OUT_FR.relative_to(ROOT)}; {len(pages)} pages to pre-render")


STATUS_RULE = (
    "The bottom line rests on the official test results the regional health agencies (ARS) publish, "
    "not on legal violations: France has no open register of those. For each supply zone we look at every "
    "sample from {since} onwards. 'Needs attention' means that, for at least one health-based parameter "
    "(a 'limite de qualité', such as lead, nitrate, arsenic, PFAS, pesticides or E. coli), the most recent "
    "result is above its legal limit, i.e. it has not yet been followed by a passing result. 'Worth knowing' "
    "means a health-based limit was exceeded earlier in the window and later results passed, a result was "
    "over a limit under a temporary official exemption (dérogation), the health agency marked a sample as "
    "not meeting the limits without the failing result being published, or a bacterial indicator (a "
    "'référence de qualité' such as coliform bacteria) was out of range in the last 12 months. Other "
    "indicators (temperature, conductivity, pH, turbidity, iron …) are listed on each page but do not change "
    "the bottom line. 'No concerns on record' means the zone was tested and none of that happened. "
    "'No recent tests' means no sample in the window. A single sample is a test result, not a legal violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== fr {step}", flush=True)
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

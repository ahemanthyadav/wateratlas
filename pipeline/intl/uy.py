"""Uruguay: OSE tap-water test results (bacteria and appearance only) per town.

Usage:  uv run python -m pipeline.intl.uy [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: OSE (Obras Sanitarias del Estado), "Calidad de agua" on datos.ose.com.uy
(Licencia de Datos Abiertos – Uruguay): one row per sample x parameter, by
department and town (localidad), per quarter from 2017, for towns of 10,000 or
more people. Six parameters only: total coliforms, E. coli, pH, turbidity, true
colour and odour. The file has no limit column; the limits are coded in
02_prepare.sql from UNIT 833:2008 as adopted by Decreto 375/011.

Town locations for the map: Dirección Nacional de Catastro, "Shapes del
parcelario rural y urbano – Total País – Localidades" (same licence), reduced
to one point per town (see docs/intl/uy.md).
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import sys
import unicodedata
import urllib.request
import zipfile
from collections import defaultdict

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, write
from ..fetch import UA, Source, fetch as fetch_source

CC = "uy"
RAW_UY = RAW / "intl" / CC
DB_UY = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_UY = OUT / "intl" / CC

CKAN = "https://datos.ose.com.uy/api/3/action/package_show?id=calidad-de-agua"
DATASET_PAGE = "https://catalogodatos.gub.uy/dataset/calidad-de-agua"
CATASTRO_API = ("https://catalogodatos.gub.uy/api/3/action/package_show"
                "?id=direccion-nacional-de-catastro-shapes-del-parcelario-rural-y-urbano")
CATASTRO_PAGE = "https://catalogodatos.gub.uy/dataset/direccion-nacional-de-catastro-shapes-del-parcelario-rural-y-urbano"
LICENCE = "Licencia de Datos Abiertos – Uruguay"
LICENCE_URL = ("https://www.gub.uy/agencia-gobierno-electronico-sociedad-informacion-conocimiento/sites/"
               "agencia-gobierno-electronico-sociedad-informacion-conocimiento/files/documentos/"
               "publicaciones/licencia_de_datos_abiertos_0.pdf")

WINDOW_YEARS = 3   # the latest year in the file + the 2 before it (see 03_town_summary.sql)


# ---------------------------------------------------------------- fetch

def _ckan(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["result"]


def _pick(resources: list[dict], word: str) -> dict:
    hits = [r for r in resources if word.lower() in r["name"].lower() and r.get("format", "").upper() in ("CSV", "SHP")]
    if len(hits) != 1:
        raise SystemExit(f"expected one resource named like {word!r}, found {[r['name'] for r in hits]}")
    return hits[0]


def fetch(refresh: bool = False) -> None:
    RAW_UY.mkdir(parents=True, exist_ok=True)
    try:
        ose = _ckan(CKAN)["resources"]
        cat = _ckan(CATASTRO_API)["resources"]
    except OSError as e:
        if not (RAW_UY / "bacteriologia.csv").exists():
            raise
        print(f"[warn] CKAN unreachable ({e}); reusing raw files")
        return
    (RAW_UY / "resources.json").write_text(json.dumps(
        {"ose": [{k: r.get(k) for k in ("name", "url", "last_modified", "size")} for r in ose]}, ensure_ascii=False, indent=1))
    for word, dest in (("Bacteriolog", "bacteriologia.csv"), ("Fisicoqu", "fisicoquimico.csv"),
                       ("Metadatos", "metadatos.csv")):
        res = _pick(ose, word)
        meta = RAW_UY / f"{dest}.meta.json"
        # A new URL means OSE published a new file (the name carries the last quarter).
        changed = meta.exists() and json.loads(meta.read_text()).get("url") != res["url"]
        fetch_source(Source(f"intl-{CC}", res["url"], f"intl/{CC}/{dest}"), force=refresh or changed)
    loc = _pick(cat, "Localidades")
    fetch_source(Source(f"intl-{CC}", loc["url"], f"intl/{CC}/localidades_shp.zip"), force=refresh)


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_UY.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_UY), read_only=read_only)
    con.execute("INSTALL spatial; LOAD spatial;")
    return con


def build() -> None:
    files = {k: RAW_UY / f"{k}.csv" for k in ("bacteriologia", "fisicoquimico")}
    if not all(p.exists() for p in files.values()):
        sys.exit("no raw files: run the fetch step first")
    DB_UY.unlink(missing_ok=True)
    con = connect()
    run(con, "intl/uy/01_load", bacteria=files["bacteriologia"], physchem=files["fisicoquimico"])
    run(con, "intl/uy/02_prepare")
    run(con, "intl/uy/03_town_summary")
    run(con, "intl/uy/04_town_point", localidades=RAW_UY / "localidades_shp.zip")
    con.execute("CHECKPOINT")
    con.close()


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("town id is unique", "SELECT count(*) - count(DISTINCT id) FROM town", 0, 0),
    ("every town has a proper name and department", "SELECT count(*) FROM town WHERE cad_dept IS NULL", 0, 0),
    ("towns in the file", "SELECT count(*) FROM town_summary", 35, 60),
    ("departments in the file", "SELECT count(DISTINCT dept) FROM town_summary", 19, 19),
    ("every town has a map point", "SELECT count(*) FROM town t LEFT JOIN town_point p USING (id) WHERE p.pt IS NULL", 0, 0),
    ("every Catastro name of a town was found", "SELECT count(*) FROM town_point WHERE n_parts <> n_wanted", 0, 0),
    ("map points are inside Uruguay", """SELECT count(*) FROM town_point
        WHERE NOT (ST_X(pt) BETWEEN -58.5 AND -53.1 AND ST_Y(pt) BETWEEN -35.1 AND -30.0)""", 0, 0),
    ("Montevideo's point is in Montevideo", """SELECT count(*) FROM town_point WHERE id = 'montevideo'
        AND ST_X(pt) BETWEEN -56.45 AND -56.0 AND ST_Y(pt) BETWEEN -34.95 AND -34.7""", 1, 1),
    ("every result has one of the six parameters", "SELECT count(*) FROM result WHERE param IS NULL", 0, 0),
    ("one result per sample and parameter", "SELECT count(*) FROM (SELECT 1 FROM result GROUP BY sample_id, param HAVING count(*) > 1)", 0, 0),
    ("a sample belongs to one town and quarter", "SELECT count(*) FROM (SELECT 1 FROM result GROUP BY sample_id HAVING count(DISTINCT (loc_ose, qi)) > 1)", 0, 0),
    ("bacteria results are Ausencia/Presencia", """SELECT count(*) FROM result WHERE param IN ('ecoli','coliforms')
        AND value NOT IN ('Ausencia', 'Presencia', '<1')""", 0, 5),
    ("odour results are Característico / No Característico", """SELECT count(*) FROM result WHERE param = 'odour'
        AND value NOT IN ('Característico', 'No Característico')""", 0, 0),
    ("numeric results that do not parse", """SELECT count(*) FROM result WHERE param IN ('turbidity','ph','colour')
        AND value_num IS NULL""", 0, 20),
    ("implausible values (% of results)", "SELECT 100.0 * count(*) FILTER (implausible) / count(*) FROM result", 0, 0.1),
    ("quarters in the file", "SELECT count(DISTINCT qi) FROM result", 36, INF),
    ("no quarter with fewer than 10,000 results", "SELECT count(*) FROM (SELECT qi FROM result GROUP BY 1 HAVING count(*) < 10000)", 0, 0),
    ("samples in the window (thousands)", "SELECT count(DISTINCT sample_id) / 1e3 FROM result, meta_window w WHERE qi >= w.window_qi", 40, INF),
    ("latest quarter ends within 24 months of the build", """SELECT date_diff('month',
        make_date((last_qi // 4)::INT, (last_qi % 4)::INT * 3 + 3, 1), built) FROM meta_window""", 0, 24),
    ("E. coli found in under 1% of results", "SELECT 100.0 * count(*) FILTER (over) / count(*) FROM result WHERE param = 'ecoli'", 0, 1),
    ("Montevideo has E. coli results in the recent 4 quarters", "SELECT ecoli_recent FROM town_summary WHERE id = 'montevideo'", 300, INF),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM town_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every town with E. coli in the latest quarter is act", "SELECT count(*) FROM town_summary WHERE ecoli_over_latest > 0 AND status <> 'act'", 0, 0),
    ("no town is ok without recent E. coli results", "SELECT count(*) FROM town_summary WHERE status = 'ok' AND ecoli_recent = 0", 0, 0),
    ("act towns (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM town_summary", 0, 35),
    ("unknown towns", "SELECT count(*) FILTER (status = 'unknown') FROM town_summary", 0, 8),
    ("ok towns", "SELECT count(*) FILTER (status = 'ok') FROM town_summary", 3, INF),
    ("towns missing some of the six parameters", "SELECT count(*) FROM (SELECT id FROM town_card GROUP BY 1 HAVING count(*) <> 6)", 0, 6),
    ("median pH in the latest quarter is plausible", "SELECT median(median_last) FROM town_card WHERE param = 'ph'", 6.5, 8.0),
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
    for r in rows(con, "SELECT status, count(*) n FROM town_summary GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

def qlabel(qi: int | None) -> str | None:
    return None if qi is None else f"{qi // 4} Q{qi % 4 + 1}"


def _fold(s: str) -> str:
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()


def qend(qi: int) -> str:
    y, q = divmod(qi, 4)
    return dt.date(y, q * 3 + 3, 30 if q in (1, 2) else 31).isoformat()


def qstart(qi: int) -> str:
    y, q = divmod(qi, 4)
    return dt.date(y, q * 3 + 1, 1).isoformat()


QI_KEYS = ("first_qi", "last_qi", "ecoli_last_over_qi", "ecoli_last_qi", "last_over_qi")


def _q(d: dict) -> dict:
    """Quarter indexes -> "2025 Q4" labels (keys lose the _qi suffix)."""
    out = {}
    for k, v in d.items():
        if k in QI_KEYS:
            out[k[:-3] if k != "last_qi" else "last"] = qlabel(v)
        else:
            out[k] = v
    return out


def export() -> None:
    con = connect(read_only=True)
    w = rows(con, "SELECT * FROM meta_window")[0]
    counts = rows(con, "SELECT * FROM meta_counts")[0]
    if OUT_UY.exists():
        shutil.rmtree(OUT_UY)

    cards: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT * EXCLUDE (ord, health, n_over_file_last, n_over_earlier) FROM town_card
                          ORDER BY id, ord"""):
        r = _q(r)
        for k in ("max_last", "min_last", "median_last"):
            if r[k] is not None:
                r[k] = round(r[k], 2)
        cards[r.pop("id")].append(clean(r))
    quarters: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * FROM town_quarter ORDER BY id, qi DESC"):
        r["q"] = qlabel(r.pop("qi"))
        quarters[r.pop("id")].append(clean(r))

    towns = rows(con, "SELECT * FROM town_summary ORDER BY dept, name")
    by_dept: dict[str, list] = defaultdict(list)
    for t in towns:
        by_dept[t["dept"]].append({"id": t["id"], "name": t["name"], "status": t["status"]})
    for t in towns:
        doc = clean({**_q(t), "cards": cards.get(t["id"]), "quarters": quarters.get(t["id"]),
                     "nearby": [x for x in by_dept[t["dept"]] if x["id"] != t["id"]]})
        write(OUT_UY / "town" / f"{t['id']}.json", doc)

    search = [clean({"id": t["id"], "name": t["name"], "kind": "town",
                     "sub": t["dept"] + (f" · OSE: {t['loc_ose']}" if t["loc_ose"] != t["name"] else "")})
              for t in sorted(towns, key=lambda t: -(t["n_samples"] or 0))]
    write(OUT_UY / "search.json", search)

    pages = ["/uy"] + [f"/uy/town/{t['id']}" for t in towns]
    write(OUT_UY / "prerender.json", pages)

    # map.geojson: one point per town (Catastro localities; see 04_town_point.sql).
    feats = []
    for r in rows(con, """SELECT s.id, s.name, s.status, s.dept, ST_X(p.pt) AS x, ST_Y(p.pt) AS y
                          FROM town_summary s JOIN town_point p USING (id) ORDER BY s.id"""):
        feats.append({"type": "Feature",
                      "geometry": {"type": "Point", "coordinates": [round(r["x"], 5), round(r["y"], 5)]},
                      "properties": {"id": r["id"], "name": r["name"], "status": r["status"],
                                     "href": f"/uy/town/{r['id']}", "sub": r["dept"]}})
    write(OUT_UY / "map.geojson", {"type": "FeatureCollection", "features": feats})

    status_n = {r["status"]: r["n"] for r in rows(con, "SELECT status, count(*) n FROM town_summary GROUP BY 1")}
    params = rows(con, "SELECT param, label, label_es, grp, unit, lim, lim_es, lim_source FROM param ORDER BY ord")
    meta_b = json.loads((RAW_UY / "bacteriologia.csv.meta.json").read_text())
    meta_c = json.loads((RAW_UY / "localidades_shp.zip.meta.json").read_text())
    meta = {
        "country": CC, "name": "Uruguay", "built": w["built"].isoformat(),
        "data_through": qend(w["last_qi"]), "window_start": qstart(w["window_qi"]),
        "quarter_last": qlabel(w["last_qi"]), "quarter_window": qlabel(w["window_qi"]),
        "quarter_recent": qlabel(w["recent_qi"]), "quarter_first": qlabel(w["first_qi"]),
        "unit": "town", "units": "towns",
        "status_rule": STATUS_RULE.format(last=qlabel(w["last_qi"]), window=qlabel(w["window_qi"]),
                                          recent=qlabel(w["recent_qi"])),
        "sources": [
            {"name": f"Calidad de agua (Bacteriología and Fisicoquímico, {qlabel(w['first_qi'])} – {qlabel(w['last_qi'])})",
             "publisher": "OSE – Obras Sanitarias del Estado", "url": DATASET_PAGE,
             "licence": LICENCE, "licence_url": LICENCE_URL,
             "attribution": f"OSE (Obras Sanitarias del Estado), conjunto de datos “Calidad de agua”, Licencia de Datos "
                            f"Abiertos – Uruguay (files of {meta_b['vintage']}). Summarised by Water Atlas: results "
                            "grouped by town and quarter and compared with the limits of UNIT 833:2008 / Decreto 375/011.",
             "retrieved": meta_b["fetched"]},
            {"name": "Shapes del parcelario rural y urbano – Total País – Localidades (map only)",
             "publisher": "Dirección Nacional de Catastro (Ministerio de Economía y Finanzas)", "url": CATASTRO_PAGE,
             "licence": LICENCE, "licence_url": LICENCE_URL,
             "attribution": f"Dirección Nacional de Catastro, “Shapes del parcelario rural y urbano – Localidades”, "
                            f"Licencia de Datos Abiertos – Uruguay (file of {meta_c['vintage']}). Reduced by Water Atlas "
                            "to one point per town.",
             "retrieved": meta_c["fetched"]},
        ],
        "standard": {"name": "Norma UNIT 833:2008 (reimpresión corregida julio 2010), adopted by Decreto 375/011",
                     "url": "https://www.impo.com.uy/bases/decretos-reglamento/375-2011/1",
                     "annex_url": "https://www.ursea.gub.uy/web/mnormativo2.nsf/2B6B0DFB7980B41283257A8500649386/$file/Dec%20375-011.pdf?OpenElement"},
        "params": params,
        "counts": {"towns": len(towns), "departments": counts["n_depts"], "samples": counts["n_samples"],
                   "results": counts["n_results"], "implausible": counts["n_implausible"],
                   **{f"status_{k}": v for k, v in sorted(status_n.items())}},
        "departments": [{"name": d, "towns": ts} for d, ts in sorted(by_dept.items(), key=lambda kv: _fold(kv[0]))],
    }
    write(OUT_UY / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_UY.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_UY.rglob("*")) / 1e6
    print(f"  wrote {n} files ({size:.2f} MB) and map.geojson ({len(feats)} points) to "
          f"{OUT_UY.relative_to(ROOT)}; {len(pages)} pages to pre-render")


STATUS_RULE = (
    "The bottom line rests on OSE's own laboratory results for E. coli and total coliform bacteria, not on legal "
    "violations: Uruguay publishes no open register of those, and OSE's file covers only bacteria and appearance. "
    "Results come per quarter, without dates. 'Needs attention' means E. coli, which OSE describes as an indicator of "
    "contamination, was found in at least one sample from the town in the latest quarter in the file ({last}); the file cannot show "
    "whether later samples that quarter were clear. 'Worth knowing' means E. coli was found in an earlier quarter "
    "since {window}, or total coliform bacteria (which OSE uses to check treatment and the condition of the pipes) "
    "were found in any sample since {recent}. 'No concerns on record' means E. coli was tested since {recent} and none of "
    "that happened. 'No recent tests' means OSE's file has no E. coli result for the town since {recent}. Turbidity, "
    "pH, colour and odour are shown on each page against their legal limits but do not change the bottom line. "
    "Chemicals, lead and PFAS are not in the data at all. A single positive sample is a test result, not a legal "
    "violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== uy {step}", flush=True)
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

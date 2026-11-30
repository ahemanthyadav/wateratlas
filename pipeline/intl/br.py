"""Brazil: drinking-water monitoring per water system (SAA / SAC) and município, from SISAGUA.

Usage:  uv run python -m pipeline.intl.br [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: Ministério da Saúde, SISAGUA open data (dadosabertos.saude.gov.br /
dados.gov.br, public S3 bucket). Used: the operators' own monitoring ("controle":
the monthly basic-parameter counts and the six-monthly sample results), the health
sector's independent surveillance samples ("vigilância": basic and other
parameters), and the register of population served ("cadastro"). Only the latest
full year and the current year are loaded. Município names, populations and
outlines come from IBGE (servicodados.ibge.gov.br; outlines under IBGE's
CC BY 4.0-compatible terms).

Licence: the SISAGUA dataset records say "Creative Commons Atribuição" (cc-by,
no version; the CC BY-ND 3.0 footer covers the portal's own pages). Resolved
2026-11-28: the datasets are CC BY, so they are republished with attribution
(see docs/intl/br.md).

Raw ZIPs are kept in data/raw/intl/br/ (with dated hard-linked snapshots); the
CSV inside each is extracted, aggregated into DuckDB and deleted, one at a time.
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import sys
import urllib.error
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, write
from ..fetch import UA, Source, fetch as fetch_source

CC = "br"
RAW_BR = RAW / "intl" / CC
DB_BR = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_BR = OUT / "intl" / CC
S3 = "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SISAGUA"
PORTAL = "https://dadosabertos.saude.gov.br/dataset"
IBGE = "https://servicodados.ibge.gov.br/api"

# Yearly files (one ZIP per year) and single files (all years in one ZIP).
YEARLY = ["controle_mensal_parametros_basicos", "controle_semestral", "vigilancia_parametros_basicos"]
SINGLE = ["vigilancia_demais_parametros", "cadastro_populacao_abastecida"]

PRERENDER_MAX_MUN = 900     # municípios with the most people get a pre-rendered page
PRERENDER_MAX_SYS = 550     # plus the systems that serve the most people
MAX_FAILED = 60             # failed results listed per system page, newest first
SEARCH_MIN_SAC_POP = 500    # alternative supplies in the search list: at least this many people


# ---------------------------------------------------------------- fetch

def _exists(url: str) -> bool:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status == 200
    except urllib.error.HTTPError:
        return False


def _years() -> list[int]:
    """The latest full year and the current year: the newest year with a file, and the one before."""
    on_disk = sorted({int(p.stem.split("_")[-2]) for p in RAW_BR.glob("controle_semestral_*_csv.zip")})
    return on_disk[-2:] if len(on_disk) >= 2 else []


def fetch(refresh: bool = False) -> None:
    RAW_BR.mkdir(parents=True, exist_ok=True)
    year = dt.date.today().year
    try:
        if not _exists(f"{S3}/controle_semestral_{year}_csv.zip"):
            year -= 1
    except OSError as e:
        if not _years():
            raise
        print(f"[warn] SISAGUA bucket unreachable ({e}); reusing raw files")
        return
    years = [year - 1, year]
    for y in years:
        for ds in YEARLY:
            name = f"{ds}_{y}_csv.zip"
            # The current year's files are replaced every month.
            fetch_source(Source(f"intl-{CC}", f"{S3}/{name}", f"intl/{CC}/{name}"), force=refresh)
    for ds in SINGLE:
        name = f"{ds}_csv.zip"
        fetch_source(Source(f"intl-{CC}", f"{S3}/{name}", f"intl/{CC}/{name}"), force=refresh)
    for p in RAW_BR.glob("*_[0-9][0-9][0-9][0-9]_csv.zip"):
        if int(p.stem.split("_")[-2]) not in years:
            print(f"[drop] {p.name} (outside the window)")
            p.unlink()
    ibge = [
        ("municipios.json", f"{IBGE}/v1/localidades/municipios"),
        ("populacao.json", f"{IBGE}/v3/agregados/6579/periodos/-1/variaveis/9324?localidades=N6%5Ball%5D"),
        ("malha_municipios.geojson",
         f"{IBGE}/v3/malhas/paises/BR?intrarregiao=municipio&formato=application/vnd.geo%2Bjson&qualidade=intermediaria"),
    ]
    for name, url in ibge:
        fetch_source(Source(f"intl-{CC}", url, f"intl/{CC}/{name}"), force=refresh)


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_BR.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_BR), read_only=read_only)


def _extract(zip_path: Path, dest: Path) -> Path:
    """The one CSV inside a SISAGUA ZIP, re-encoded from ISO-8859-1 to UTF-8."""
    with zipfile.ZipFile(zip_path) as z:
        (name,) = [n for n in z.namelist() if n.endswith(".csv")]
        out = dest / Path(name).name
        with z.open(name) as src, open(out, "w", encoding="utf-8", newline="") as dst:
            while chunk := src.read(1 << 24):
                dst.write(chunk.decode("latin-1"))
    return out


def build() -> None:
    years = _years()
    if not years:
        sys.exit("no raw files: run the fetch step first")
    DB_BR.unlink(missing_ok=True)
    con = connect()
    con.execute("SET preserve_insertion_order = false")
    run(con, "intl/br/00_schema")
    tmp = RAW_BR / "_extract"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    steps = [(f"controle_semestral_{y}", "intl/br/01_ctl_semestral", y) for y in years]
    steps += [(f"vigilancia_parametros_basicos_{y}", "intl/br/02_vig_basic", y) for y in years]
    steps += [("vigilancia_demais_parametros", "intl/br/03_vig_other", years[0])]
    steps += [(f"controle_mensal_parametros_basicos_{y}", "intl/br/04_ctl_month", y) for y in years]
    for stem, sql, y in steps:
        csv = _extract(RAW_BR / f"{stem}_csv.zip", tmp)
        run(con, sql, csv=csv, year=y, first_year=years[0])
        csv.unlink()
    cad = _extract(RAW_BR / "cadastro_populacao_abastecida_csv.zip", tmp)
    run(con, "intl/br/05_prepare", built=dt.date.today().isoformat(), first_year=years[0], cadastro=cad,
        municipios=RAW_BR / "municipios.json", populacao=RAW_BR / "populacao.json")
    shutil.rmtree(tmp)
    run(con, "intl/br/06_results")
    run(con, "intl/br/07_system_summary")
    run(con, "intl/br/08_municipio_summary")
    # meta_counts before the staging tables go.
    con.execute("""CREATE TABLE meta_counts AS SELECT
        (SELECT count(DISTINCT sid) FROM result) AS n_samples,
        (SELECT count(*) FROM result) AS n_results,
        (SELECT coalesce(sum(n_tests), 0) FROM test WHERE monthly) AS n_monthly_tests,
        (SELECT count(*) FROM ctl_month WHERE campo ILIKE 'N%mero de amostras analisadas') AS n_monthly_rows""")
    for t in ("result", "ctl_month"):
        con.execute(f"DROP TABLE {t}")
    con.execute("CHECKPOINT")
    con.close()
    small = DB_BR.with_suffix(".tmp.duckdb")
    small.unlink(missing_ok=True)
    con = duckdb.connect()
    con.execute(f"ATTACH '{DB_BR}' AS a (READ_ONLY); ATTACH '{small}' AS b; COPY FROM DATABASE a TO b;")
    con.close()
    small.replace(DB_BR)


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("system id is unique", "SELECT count(*) - count(DISTINCT id) FROM system_summary", 0, 0),
    ("system ids look like SISAGUA codes", "SELECT count(*) FROM system_summary WHERE NOT regexp_matches(id, '^[SC][0-9]{12}$')", 0, 0),
    ("município code is unique", "SELECT count(*) - count(DISTINCT code) FROM municipio_summary", 0, 0),
    ("IBGE municípios", "SELECT count(*) FROM municipio_summary", 5560, 5580),
    ("municípios with IBGE population (%)", "SELECT 100.0 * count(pop) / count(*) FROM municipio_summary", 99, 100),
    ("municípios with a system on record (%)", "SELECT 100.0 * count(*) FILTER (n_sys > 0) / count(*) FROM municipio_summary", 97, 100),
    ("water systems (SAA)", "SELECT count(*) FROM system_summary WHERE tipo = 'SAA'", 12000, 30000),
    ("collective alternative supplies (SAC)", "SELECT count(*) FROM system_summary WHERE tipo = 'SAC'", 40000, 120000),
    ("systems with tests but no register entry (%)", "SELECT 100.0 * count(*) FILTER (NOT registered) / count(*) FROM system_summary", 0, 2),
    ("samples in the window (thousands)", "SELECT n_samples / 1e3 FROM meta_counts", 800, INF),
    ("monthly operator reports in the window (thousands)", "SELECT count(*) / 1e3 FROM test WHERE monthly", 2000, INF),
    ("data_through is within 3 months of the build", "SELECT date_diff('day', data_through, built) FROM meta_window", 0, 90),
    ("no test dated after data_through", "SELECT count(*) FROM test WHERE date > (SELECT data_through FROM meta_window)", 0, 0),
    ("no test before the window", "SELECT count(*) FROM test WHERE date < (SELECT window_start FROM meta_window)", 0, 0),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM system_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every system with an unresolved health failure is act", "SELECT count(*) FROM system_summary WHERE n_open > 0 AND status <> 'act'", 0, 0),
    ("act SAA (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM system_summary WHERE tipo = 'SAA'", 2, 25),
    ("ok SAA (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM system_summary WHERE tipo = 'SAA'", 20, 80),
    ("unknown SAA (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM system_summary WHERE tipo = 'SAA'", 0, 35),
    ("population on registered systems (millions)", "SELECT sum(pop) / 1e6 FROM system_summary", 150, 230),
    ("E. coli positives are a small share of vigilância samples (%)",
     "SELECT 100.0 * count(*) FILTER (over) / count(*) FROM test WHERE param = 'Escherichia coli' AND NOT monthly", 0.5, 15),
    ("systems with a lead result", "SELECT count(*) FROM sys_card WHERE grp = 'lead'", 3000, INF),
    ("median nitrate (as N) is plausible (mg/L)", "SELECT median(value) FROM test WHERE param = 'Nitrato (como N)' AND value IS NOT NULL", 0.1, 5),
    ("lead limit is 0.01 mg/L", "SELECT count(*) FROM test WHERE param = 'Chumbo' AND vmp <> 0.01", 0, 0),
    # Known places
    ("São Paulo (3550308) has its systems", "SELECT n_saa FROM municipio_summary WHERE code = '3550308'", 3, 40),
    ("Sistema Cantareira is run by SABESP", "SELECT count(*) FROM system_summary WHERE id = 'S355030000001' AND operator ILIKE '%SANEAMENTO BASICO DO ESTADO DE SAO PAULO%'", 1, 1),
    ("Brasília collects the DF regions", "SELECT n_sys FROM municipio_summary WHERE code = '5300108'", 5, INF),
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
    for r in rows(con, "SELECT tipo, status, count(*) n FROM system_summary GROUP BY ALL ORDER BY ALL"):
        print(f"       {r['tipo']} {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

def has_page(s: dict) -> bool:
    """Registered collective supplies with no test at all get no page of their own;
    the município page lists them."""
    return not (s["tipo"] == "SAC" and s["status"] == "unknown")


def export_map(con) -> None:
    """map.pmtiles (layer 'map'): IBGE município outlines with the most serious status
    among the systems serving each município, and how many of them need attention."""
    src = RAW_BR / "malha_municipios.geojson"
    con.execute("INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;")
    dest = OUT_BR / "map.pmtiles"
    dest.unlink(missing_ok=True)
    con.execute(f"""
        COPY (SELECT m.code AS id, m.name, coalesce(m.worst, 'unknown') AS status,
                     '/br/municipio/' || m.code AS href, m.uf AS sub,
                     m.n_sys AS zones, m.n_act AS zones_act, g.geom
              FROM ST_Read('{src}') g JOIN municipio_summary m ON m.code = g.codarea)
        TO '{dest}'
        WITH (FORMAT GDAL, DRIVER 'PMTiles', SRS 'EPSG:4326', LAYER_NAME 'map',
              DATASET_CREATION_OPTIONS ('MINZOOM=3', 'MAXZOOM=10', 'NAME=map', 'MAX_SIZE=4000000', 'MAX_FEATURES=1000000', 'SIMPLIFICATION=1'))""")
    n, matched = con.execute(f"""SELECT count(*), count(m.code) FROM ST_Read('{src}') g
                                 LEFT JOIN municipio_summary m ON m.code = g.codarea""").fetchone()
    print(f"  map: {matched:,} of {n:,} município outlines matched; {dest.stat().st_size / 1e6:.1f} MB")
    if matched < 0.99 * n:
        raise SystemExit("map: too few município outlines matched the summary")


def export() -> None:
    con = connect(read_only=True)
    w = rows(con, "SELECT * FROM meta_window")[0]
    counts = rows(con, "SELECT * FROM meta_counts")[0]
    if OUT_BR.exists():
        shutil.rmtree(OUT_BR)

    systems = rows(con, "SELECT * FROM system_summary")
    paged = {s["id"] for s in systems if has_page(s)}

    cards: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * REPLACE (round(avg12, 4) AS avg12) FROM sys_card ORDER BY code, grp_order"):
        r.pop("grp_order")
        cards[r.pop("code")].append(clean(r))
    failed: dict[str, list] = defaultdict(list)
    for r in rows(con, f"""
            SELECT code AS id, date, param AS name, rq, unit, vmp, vmin, src, point, point_label AS where,
                   health, monthly, open, odd, grp
            FROM (SELECT *, row_number() OVER (PARTITION BY code ORDER BY health DESC, date DESC, param) rn FROM failure)
            WHERE rn <= {MAX_FAILED} ORDER BY id, health DESC, date DESC, name"""):
        failed[r.pop("id")].append(clean(r))
    open_params: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT code AS id, param AS name, arg_max(rq, coalesce(value, 0)) AS rq, any_value(unit) AS unit,
                                 max(vmp) AS vmp, max(date) AS date, any_value(grp) AS grp, bool_or(monthly) AS monthly,
                                 bool_or(odd) AS odd
                          FROM open_failure GROUP BY code, param ORDER BY id, date DESC, name"""):
        open_params[r.pop("id")].append(clean(r))
    dbp: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT code AS id, param AS name, round(avg12, 4) AS avg12, vmp, n FROM dbp_avg WHERE avg12 > vmp ORDER BY id, name"):
        dbp[r.pop("id")].append(clean(r))
    indicators: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT code AS id, param AS name, sum(n_tests) AS n, coalesce(sum(CASE WHEN over THEN coalesce(try_cast(split_part(rq, ' of ', 1) AS INTEGER), 1) ELSE 0 END) FILTER (monthly), 0)
                                 + count(*) FILTER (over AND NOT monthly) AS n_over, max(date) FILTER (over) AS last_over
                          FROM test WHERE NOT health GROUP BY 1, 2 ORDER BY id, name"""):
        indicators[r.pop("id")].append(clean(r))
    mun_name = {r["code"]: r for r in rows(con, "SELECT code, name, uf, pop FROM municipio_summary")}
    sys_muns: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT code, mun, pop FROM sys_mun ORDER BY code, pop DESC NULLS LAST, mun"):
        m = mun_name.get(r["mun"], {})
        sys_muns[r["code"]].append(clean({"code": r["mun"], "name": m.get("name"), "uf": m.get("uf"),
                                          "pop": round(r["pop"]) if r["pop"] is not None else None}))

    for s in systems:
        if s["id"] not in paged:
            continue
        sid = s["id"]
        doc = clean({**s, "pop": round(s["pop"]) if s["pop"] is not None else None,
                     "municipios": sys_muns.get(sid), "cards": cards.get(sid), "open": open_params.get(sid),
                     "dbp": dbp.get(sid), "failed": failed.get(sid), "indicators": indicators.get(sid)})
        write(OUT_BR / "system" / f"{sid}.json", doc)

    brief = {s["id"]: s for s in systems}
    links: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT mun, code, pop FROM sys_mun"):
        s = brief[r["code"]]
        links[r["mun"]].append(clean({"id": s["id"], "name": s["name"], "tipo": s["tipo"], "status": s["status"],
                                      "operator": s["operator"], "last": s["last_test"],
                                      "pop": round(r["pop"]) if r["pop"] is not None else None,
                                      "page": s["id"] in paged}))
    rank = {"act": 0, "watch": 1, "ok": 2, "unknown": 3}
    municipios = rows(con, "SELECT * FROM municipio_summary")
    for m in municipios:
        ls = sorted(links.get(m["code"], []), key=lambda x: (x["tipo"] != "SAA", rank[x["status"]], -(x.get("pop") or 0), x["name"]))
        write(OUT_BR / "municipio" / f"{m['code']}.json", clean({**m, "systems": ls}))

    # Search: municípios, then water systems (SAA) and the larger alternative
    # supplies (SAC) that have a page, largest first. Smaller SACs are found
    # through their município page; listing all 47,000 would triple the file.
    search = [clean({"id": m["code"], "name": m["name"], "kind": "municipio", "sub": m["uf_name"]})
              for m in sorted(municipios, key=lambda m: -(m["pop"] or 0))]
    search += [clean({"id": s["id"], "name": s["name"], "kind": "system",
                      "sub": ", ".join(p for p in (s["mun_name"], s["uf"]) if p)})
               for s in sorted((s for s in systems if s["id"] in paged
                                and (s["tipo"] == "SAA" or (s["pop"] or 0) >= SEARCH_MIN_SAC_POP)),
                               key=lambda s: -(s["pop"] or 0))]
    write(OUT_BR / "search.json", search)

    pages = ["/br"]
    pages += [f"/br/municipio/{m['code']}" for m in sorted(municipios, key=lambda m: -(m["pop"] or 0))[:PRERENDER_MAX_MUN]]
    big = sorted((s for s in systems if s["pop"] and s["id"] in paged), key=lambda s: -s["pop"])[:PRERENDER_MAX_SYS]
    pages += [f"/br/system/{s['id']}" for s in big]
    write(OUT_BR / "prerender.json", pages)
    export_map(con)

    status_n = {(r["tipo"], r["status"]): r["n"] for r in rows(con, "SELECT tipo, status, count(*) n FROM system_summary GROUP BY ALL")}
    pop_n = {r["status"]: r["pop"] for r in rows(con, "SELECT status, round(sum(pop)) pop FROM system_summary GROUP BY 1")}
    by_state = rows(con, """SELECT uf AS code, uf_name AS name, count(*) FILTER (tipo = 'SAA') saa,
            count(*) FILTER (tipo = 'SAA' AND status = 'act') act, count(*) FILTER (tipo = 'SAA' AND status = 'watch') watch,
            count(*) FILTER (tipo = 'SAA' AND status = 'ok') ok, count(*) FILTER (tipo = 'SAA' AND status = 'unknown') unknown,
            count(*) FILTER (tipo = 'SAC') sac
        FROM system_summary WHERE uf IS NOT NULL GROUP BY ALL ORDER BY name""")
    act_drivers = rows(con, """SELECT param AS name, count(DISTINCT code) AS systems FROM open_failure WHERE NOT odd
                               GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 6""")
    sis_meta = json.loads((RAW_BR / f"controle_semestral_{_years()[-1]}_csv.zip.meta.json").read_text())
    ibge_meta = json.loads((RAW_BR / "municipios.json.meta.json").read_text())
    meta = {
        "country": CC, "name": "Brazil", "built": w["built"].isoformat(),
        "data_through": w["data_through"].isoformat(), "window_start": w["window_start"].isoformat(),
        "unit": "water system", "units": "water systems",
        "status_rule": STATUS_RULE.format(since=w["window_start"].year),
        "sources": [
            {"name": "SISAGUA – Controle mensal (parâmetros básicos), Controle semestral, Vigilância (parâmetros básicos "
                     "e demais parâmetros), População abastecida",
             "publisher": "Ministério da Saúde (SVSA / Vigiagua), Portal de Dados Abertos do SUS and dados.gov.br",
             "url": f"{PORTAL}/sisagua-controle-semestral",
             "licence": "Creative Commons Attribution (dados.gov.br dataset licence)",
             "licence_url": "https://www.gov.br/saude/pt-br/composicao/svsa/saude-ambiental/vigiagua/sisagua",
             "attribution": f"Ministério da Saúde – SISAGUA, dados abertos (files of {sis_meta['vintage']}). "
                            "Derived summaries by Water Atlas; not endorsed by the ministry.",
             "retrieved": sis_meta["fetched"]},
            {"name": "Localidades (municípios) and population estimates (table 6579)",
             "publisher": "IBGE, servicodados.ibge.gov.br", "url": "https://servicodados.ibge.gov.br/api/docs/",
             "licence": "Free reuse citing IBGE as the source (no named licence)",
             "licence_url": "https://biblioteca.ibge.gov.br/biblioteca-servicos.html",
             "attribution": "IBGE – API de localidades; Estimativas da população residente",
             "retrieved": ibge_meta["fetched"]},
            {"name": "Malha municipal, simplified (API de malhas v3) (map only)",
             "publisher": "IBGE", "url": "https://servicodados.ibge.gov.br/api/docs/malhas?versao=3",
             "licence": "CC BY 4.0-compatible (IBGE, Malha Municipal Digital)",
             "licence_url": "https://biblioteca.ibge.gov.br/visualizacao/livros/liv102268.pdf",
             "attribution": "IBGE – Malha Municipal Digital, simplified by IBGE; re-tiled by Water Atlas",
             "retrieved": ibge_meta["fetched"]},
        ],
        "counts": {"systems": len(systems), "saa": sum(1 for s in systems if s["tipo"] == "SAA"),
                   "sac": sum(1 for s in systems if s["tipo"] == "SAC"), "pages": len(paged),
                   "municipios": len(municipios), "municipios_with_systems": sum(1 for m in municipios if m["n_sys"]),
                   "samples": counts["n_samples"], "results": counts["n_results"],
                   "monthly_tests": int(counts["n_monthly_tests"]),
                   **{f"saa_{k[1]}": v for k, v in sorted(status_n.items()) if k[0] == "SAA"},
                   **{f"sac_{k[1]}": v for k, v in sorted(status_n.items()) if k[0] == "SAC"},
                   **{f"pop_{k}": int(v) for k, v in pop_n.items() if v is not None}},
        "states": [clean(r) for r in by_state],
        "act_drivers": act_drivers,
    }
    write(OUT_BR / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_BR.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_BR.rglob("*.json")) / 1e6
    print(f"  wrote {n} files ({size:.0f} MB) to {OUT_BR.relative_to(ROOT)}; {len(pages)} pages to pre-render")


STATUS_RULE = (
    "The bottom line rests on test results in SISAGUA, the Ministry of Health's drinking-water system, not on "
    "legal violations: Brazil publishes no open register of those. For each water system (SAA) or collective "
    "alternative supply (SAC) we use the operator's own monitoring and the health sector's independent samples "
    "from {since} onwards, leaving out raw water at the intake. 'Needs attention' means that, for at least one "
    "health-based parameter (E. coli, fluoride, lead, arsenic, nitrate, pesticides and the other substances with a "
    "legal maximum in Portaria GM/MS 888/2021), the latest test outside a building failed its limit and nothing has "
    "passed since; for the operators' monthly counts a month fails when any sample in it did. Disinfection "
    "by-products (trihalomethanes, haloacetic acids) count only when their 12-month average is over the limit, as "
    "the Portaria judges them. A failing result more than 100 times its limit is usually a unit typed wrongly "
    "in the source and counts as 'worth knowing', not 'needs attention'. 'Worth knowing' means a health-based limit "
    "failed earlier in the window and later tests passed, a health-based limit failed in a sample from a tap or tank inside a building (which may come from "
    "the building's own pipes or storage), or total coliform bacteria were found at the treatment-plant outlet in "
    "the last 12 months. Other indicators (turbidity, chlorine, colour, pH, coliforms in the network, aluminium, "
    "iron …) are listed on each page but do not change the bottom line. 'No concerns on record' means at least one "
    "health-based test and none of that. 'No recent tests' means no health-based test in the window. A single "
    "sample is a test result, not a legal violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== br {step}", flush=True)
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

"""Denmark: drinking-water test results per waterworks and municipality (GEUS Jupiter).

Usage:  uv run python -m pipeline.intl.dk [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: GEUS, the national borehole database Jupiter, read through GEUS's public
WFS (data.geus.dk/geusmap/ows/25832.jsp) and, for lead and plant web sites only,
the Jupiter REST service (data.geus.dk/gw-jupiter). GEUS's metadata records for
"Analyse af dansk grundvand og drikkevand" and "Den nationale boringsdatabase
(Jupiter)" state CC BY 4.0; see docs/intl/dk.md for the licence notes. The bulk
PCJupiterXL / Dataverse dump (custom terms) is not used.

WFS layers (only public waterworks, hovedtype / virktyp_over = 'VV'):
  jupiter_anlaeg_ws            plant register: name, municipality, abstraction
  jupiter_anlaegsanalyser      latest result per plant x substance (~50 substances)
                               with GEUS's own status against the limit
  jupiter_grp_anlaegsanalyser  the same per substance group (pesticides, PFAS, ...)
  kommunegraenser              municipality numbers and names
REST tables:
  drwplant (www)               the plant's own web site, where recorded
  pltchemanalysis/-sample      lead (Bly, compound 274) results, which the WFS
                               layers do not carry

Postcode search only: Klimadatastyrelsen's postnumre (DAWA /postnumre, CC BY 4.0, as
captured by the Internet Archive before DAWA closed) and the kommunegraenser outlines.

Every download is kept under data/snapshots/intl-dk/<extract date>/.
"""
from __future__ import annotations

import datetime as dt
import gzip
import json
import shutil
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, write
from ..fetch import UA, snapshot

CC = "dk"
RAW_DK = RAW / "intl" / CC
DB_DK = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_DK = OUT / "intl" / CC

WFS = "https://data.geus.dk/geusmap/ows/25832.jsp"
REST = "https://data.geus.dk/gw-jupiter"
PAGE = 10_000              # features per WFS request; requests run one at a time
REST_BATCH = 200           # sample ids per REST request
LEAD = 274                 # Jupiter compound number for lead (Bly)

# Postcode search only. Klimadatastyrelsen's DAWA API (CC BY 4.0) closed on 1 October
# 2026; its successor (Datafordeler, DAGI Postnummerinddeling) needs an API key. The last
# full /postnumre response, captured by the Internet Archive, is used instead.
POSTNUMRE_CAPTURED = "2026-09-16"
POSTNUMRE_URL = "https://web.archive.org/web/20260916062034id_/https://api.dataforsyningen.dk/postnumre"

WINDOW_YEARS = 5           # see 03_waterworks_summary.sql
PRERENDER_MAX_WATERWORKS = 2300   # largest waterworks by abstraction get a pre-rendered page

# (file stem, WFS layer, filter property, filter value)
LAYERS = [
    ("plants", "jupiter_anlaeg_ws", "hovedtype", "VV"),
    ("analyses", "jupiter_anlaegsanalyser", "virktyp_over", "VV"),
    ("groups", "jupiter_grp_anlaegsanalyser", "virktyp_over", "VV"),
    ("municipalities", "kommunegraenser", None, None),
]


# ---------------------------------------------------------------- fetch

def _get(url: str, timeout: int = 600, tries: int = 3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except OSError as e:
            if i == tries - 1:
                raise
            print(f"  [retry] {e}")
            time.sleep(10 * (i + 1))


def _wfs_url(layer: str, prop: str | None, value: str | None, **extra) -> str:
    q = {"SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature", "TYPENAME": layer, **extra}
    if prop:
        q["FILTER"] = ('<Filter xmlns="http://www.opengis.net/fes/2.0"><PropertyIsEqualTo>'
                       f'<ValueReference>{prop}</ValueReference><Literal>{value}</Literal>'
                       '</PropertyIsEqualTo></Filter>')
    return WFS + "?" + urllib.parse.urlencode(q)


def _hits(layer: str, prop: str | None, value: str | None) -> int:
    url = _wfs_url(layer, prop, value, RESULTTYPE="hits")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        text = r.read().decode()
    return int(text.split('numberMatched="')[1].split('"')[0])


def _save(stem: str, data, url: str, vintage: str) -> None:
    dest = RAW_DK / f"{stem}.json"
    tmp = dest.with_suffix(".json.part")
    tmp.write_text(json.dumps(data, ensure_ascii=False))
    tmp.replace(dest)  # new inode, so earlier snapshots keep their bytes
    dest.with_suffix(".json.meta.json").write_text(json.dumps(
        {"url": url, "vintage": vintage, "fetched": dt.date.today().isoformat()}))
    snapshot(f"intl-{CC}", dest, vintage)


def _fetch_layer(stem: str, layer: str, prop: str | None, value: str | None) -> str:
    """Page through a WFS layer (sorted, one request at a time); keep properties, plus
    longitude/latitude for point layers.
    Returns GEUS's extract date (the layers carry it as udtraeksdato)."""
    total = _hits(layer, prop, value)
    print(f"[get ] {stem}: {layer} ({total:,} features)")
    sort = "id" if layer != "kommunegraenser" else "kommunenr"
    feats: dict = {}
    for start in range(0, total, PAGE):
        t = time.time()
        d = _get(_wfs_url(layer, prop, value, COUNT=PAGE, STARTINDEX=start, SORTBY=sort,
                          OUTPUTFORMAT="geojson", SRSNAME="EPSG:4326"))
        for f in d["features"]:
            p = f["properties"]
            g = f.get("geometry") or {}
            if g.get("type") == "Point":  # waterworks location, for the map
                p["_lon"], p["_lat"] = (round(c, 5) for c in g["coordinates"][:2])
            feats[str(p.get("id", p.get("kommunenr")))] = p
        print(f"       {start + len(d['features']):>7,} / {total:,}  ({time.time() - t:.0f}s)", flush=True)
    if len(feats) != total:
        raise RuntimeError(f"{layer}: got {len(feats)} distinct features, server said {total}")
    data = sorted(feats.values(), key=lambda p: str(p.get("id", p.get("kommunenr"))))
    ex = next((p["udtraeksdato"] for p in data if p.get("udtraeksdato")), None)
    vintage = ex[:10].replace("/", "-") if ex else dt.date.today().isoformat()
    _save(stem, data, _wfs_url(layer, prop, value), vintage)
    return vintage


def _fetch_rest(vintage: str) -> None:
    """Plant web sites and lead results from the Jupiter REST service."""
    plants = json.loads((RAW_DK / "plants.json").read_text())
    ids = sorted({int(p["anlaegid"]) for p in plants})
    print(f"[get ] www: drwplant web sites for {len(ids):,} plants")
    www = []
    for i in range(0, len(ids), REST_BATCH):
        chunk = ",".join(map(str, ids[i:i + REST_BATCH]))
        www += _get(f"{REST}/drwplant?select=plantid,www&www=not.is.null&plantid=in.({chunk})")
    _save("www", www, f"{REST}/drwplant?select=plantid,www", vintage)

    print(f"[get ] lead: pltchemanalysis compound {LEAD}")
    lead = []
    for i in range(0, len(ids), REST_BATCH):
        chunk = ",".join(map(str, ids[i:i + REST_BATCH]))
        lead += _get(f"{REST}/pltchemanalysis?select=sampleid,plantid,amount,attribute,unit_desc,qualitycontrol"
                     f"&compoundno=eq.{LEAD}&plantid=in.({chunk})")
    sids = sorted({r["sampleid"] for r in lead})
    print(f"       {len(lead):,} lead results; fetching {len(sids):,} samples")
    samples = []
    for i in range(0, len(sids), REST_BATCH):
        chunk = ",".join(map(str, sids[i:i + REST_BATCH]))
        samples += _get(f"{REST}/pltchemsample?select=sampleid,plantid,sampledate,samplesite,pipesite,"
                        f"purpose_desc,samplestatus,project&sampleid=in.({chunk})")
    _save("lead", lead, f"{REST}/pltchemanalysis?compoundno=eq.{LEAD}", vintage)
    _save("lead_samples", samples, f"{REST}/pltchemsample", vintage)


def _fetch_postcodes() -> None:
    """Postnumre with the municipalities each touches, and municipality outlines to order them."""
    print(f"[get ] postnumre: {POSTNUMRE_URL}")
    req = urllib.request.Request(POSTNUMRE_URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        body = r.read()
    if body[:2] == b"\x1f\x8b":  # the archive replays the original gzip body
        body = gzip.decompress(body)
    data = json.loads(body)
    if len(data) < 1000:
        raise RuntimeError(f"postnumre: only {len(data)} records")
    _save("postnumre", [{k: p[k] for k in ("nr", "navn", "bbox", "visueltcenter", "kommuner", "ændret")}
                        for p in data], POSTNUMRE_URL, POSTNUMRE_CAPTURED)

    print("[get ] municipality_shapes: kommunegraenser with geometry (slow, ~60 MB)")
    url = _wfs_url("kommunegraenser", None, None, OUTPUTFORMAT="geojson", SRSNAME="EPSG:4326")
    d = _get(url, timeout=1800)
    for f in d["features"]:
        f["properties"] = {"kommunenr": f["properties"]["kommunenr"]}
    dest = RAW_DK / "municipality_shapes.geojson"
    tmp = dest.with_suffix(".geojson.part")
    tmp.write_text(json.dumps(d))
    tmp.replace(dest)
    dest.with_suffix(".geojson.meta.json").write_text(json.dumps(
        {"url": url, "fetched": dt.date.today().isoformat()}))
    snapshot(f"intl-{CC}", dest, dt.date.today().isoformat())


def fetch(refresh: bool = False) -> None:
    RAW_DK.mkdir(parents=True, exist_ok=True)
    if refresh or not (RAW_DK / "municipality_shapes.geojson").exists():
        _fetch_postcodes()
    else:
        print("[skip] postnumre, municipality_shapes: already present")
    for stem, layer, prop, value in LAYERS:
        dest = RAW_DK / f"{stem}.json"
        if dest.exists() and not refresh:
            print(f"[skip] {stem}: already present")
            continue
        _fetch_layer(stem, layer, prop, value)
    if refresh or not (RAW_DK / "lead_samples.json").exists():
        # Dated like the analyses: GEUS's extract date.
        _fetch_rest(json.loads((RAW_DK / "analyses.json.meta.json").read_text())["vintage"])
    else:
        print("[skip] www, lead: already present")


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_DK.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_DK), read_only=read_only)


def build() -> None:
    files = {k: RAW_DK / f"{k}.json" for k in
             ("plants", "analyses", "groups", "municipalities", "www", "lead", "lead_samples", "postnumre")}
    files["muni_shapes"] = RAW_DK / "municipality_shapes.geojson"
    missing = [k for k, p in files.items() if not p.exists()]
    if missing:
        sys.exit(f"missing raw files {missing}: run the fetch step first")
    DB_DK.unlink(missing_ok=True)
    con = connect()
    run(con, "intl/dk/01_load", **{k: v for k, v in files.items() if k not in ("postnumre", "muni_shapes")})
    run(con, "intl/dk/02_prepare", built=dt.date.today().isoformat(), window_years=WINDOW_YEARS)
    run(con, "intl/dk/03_waterworks_summary")
    run(con, "intl/dk/04_postcodes", postnumre=files["postnumre"], muni_shapes=files["muni_shapes"])
    for t in ("analysis_raw", "group_raw", "plant_raw", "muni_raw", "www_raw", "lead_raw", "lead_sample_raw"):
        con.execute(f"DROP TABLE {t}")
    con.execute("CHECKPOINT")
    con.close()


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("waterworks id is unique", "SELECT count(*) - count(DISTINCT id) FROM waterworks_summary", 0, 0),
    ("finding key is unique", "SELECT count(*) FROM (SELECT 1 FROM finding GROUP BY id, src, code HAVING count(*) > 1)", 0, 0),
    ("municipalities", "SELECT count(*) FROM municipality", 98, 98),
    ("municipality code is unique", "SELECT count(*) - count(DISTINCT code) FROM municipality", 0, 0),
    ("waterworks with drinking-water samples", "SELECT count(*) FROM waterworks_summary", 1500, 2600),
    ("every waterworks has a municipality", "SELECT count(*) FROM waterworks w LEFT JOIN municipality m ON m.code = w.muni_code WHERE m.code IS NULL", 0, 0),
    ("municipalities with at least one waterworks", "SELECT count(*) FROM muni_summary WHERE n_waterworks > 0", 85, 98),
    ("substance results loaded (thousands)", "SELECT count(*) / 1e3 FROM result", 50, INF),
    ("group results loaded (thousands)", "SELECT count(*) / 1e3 FROM gresult", 10, INF),
    ("every GEUS status text recognised", "SELECT count(*) FROM finding WHERE gstatus IS NULL", 0, 0),
    ("extract date is within 10 days of the build", "SELECT abs(date_diff('day', extract_date, built)) FROM meta_window", 0, 10),
    ("no result dated after the extract", "SELECT count(*) FROM finding WHERE date > (SELECT extract_date FROM meta_window)", 0, 0),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM waterworks_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every current health-based exceedance in the window is act", """SELECT count(*) FROM waterworks_summary s
        WHERE s.status <> 'act' AND s.id IN (SELECT id FROM finding WHERE eff_cls = 'health' AND gstatus = 'over' AND in_window)""", 0, 0),
    ("act waterworks (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM waterworks_summary", 0.2, 15),
    ("ok waterworks (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM waterworks_summary", 30, 95),
    ("unknown waterworks (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM waterworks_summary", 0, 20),
    # GEUS's status must agree with the legal limit for the health-based substances.
    ("health results over the limit but not flagged over (%)", """SELECT 100.0 * count(*) FILTER (gstatus NOT IN ('over')) / greatest(count(*), 1)
        FROM finding WHERE src = 'substance' AND cls = 'health' AND lim > 0 AND value > lim AND in_window""", 0, 10),
    ("health results flagged over but under the limit (%)", """SELECT 100.0 * count(*) FILTER (value <= lim) / greatest(count(*), 1)
        FROM finding WHERE src = 'substance' AND cls = 'health' AND lim > 0 AND gstatus = 'over' AND value IS NOT NULL""", 0, 10),
    # Known places
    ("Copenhagen (101) is in the register", "SELECT count(*) FROM municipality WHERE code = 101 AND name ILIKE 'K%benhavn'", 1, 1),
    ("Frederiksberg Vandværk is a waterworks", "SELECT count(*) FROM waterworks_summary WHERE id = 44357", 1, 1),
    ("median nitrate is plausible (mg/l)", "SELECT median(value) FROM finding WHERE key = 'nitrate' AND in_window", 0.5, 15),
    ("median arsenic is plausible (µg/l)", "SELECT median(value) FROM finding WHERE key = 'arsenic' AND in_window AND value > 0", 0.2, 3),
    ("PFAS sum-of-4 tested waterworks", "SELECT count(DISTINCT id) FROM finding WHERE key = 'pfas4' AND in_window", 500, INF),
    ("lead results in the window", "SELECT sum(n) FROM lead_latest", 500, INF),
    # Postcode search
    ("postnumre loaded", "SELECT count(*) FROM postnummer", 1000, 1200),
    ("postnummer is unique and four digits", "SELECT count(*) - count(DISTINCT nr) + count(*) FILTER (NOT regexp_matches(nr, '^\\d{4}$')) FROM postnummer", 0, 0),
    ("postnumre with a municipality page (%)", "SELECT 100.0 * count(DISTINCT t.nr) / (SELECT count(*) FROM postnummer) FROM postcode_target t", 99.5, 100),
    ("every postnummer has exactly one first target", "SELECT count(*) FROM (SELECT nr FROM postcode_target GROUP BY nr HAVING count(*) FILTER (rank = 1) <> 1)", 0, 0),
    # Postnummer areas include the sea, so a coastal postnummer's visual centre can be offshore.
    ("visual centre lies in a listed municipality (%)", "SELECT 100.0 * count(*) FILTER (at_centre) / count(*) FROM postcode_target WHERE rank = 1", 80, 100),
    ("multi-municipality postnumre ordered by area where the centre is offshore", """SELECT count(*) FROM postcode_target a JOIN postcode_target b
        ON a.nr = b.nr AND a.rank = 1 AND b.rank > 1 WHERE NOT a.at_centre AND b.box_share > a.box_share""", 0, 0),
    ("1050 København K -> København", "SELECT count(*) FROM postcode_target WHERE nr = '1050' AND rank = 1 AND code = 101", 1, 1),
    ("2300 København S -> København, then Tårnby", "SELECT count(*) FROM postcode_target WHERE nr = '2300' AND ((rank = 1 AND code = 101) OR code = 185)", 2, 2),
    ("5000 Odense C -> Odense", "SELECT count(*) FROM postcode_target WHERE nr = '5000' AND rank = 1 AND code = 461", 1, 1),
    ("8000 Aarhus C -> Aarhus", "SELECT count(*) FROM postcode_target WHERE nr = '8000' AND rank = 1 AND code = 751", 1, 1),
    ("3700 Rønne -> Bornholm", "SELECT count(*) FROM postcode_target WHERE nr = '3700' AND rank = 1 AND code = 400", 1, 1),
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
    for r in rows(con, "SELECT status, count(*) n FROM waterworks_summary GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

CARDS = ["ecoli", "nitrate", "pfas", "pesticides", "arsenic", "nickel", "fluoride", "solvents", "tfa", "coliforms"]
TYPES = {"V01": "public", "V02": "private"}
WATER = {"G": "groundwater", "O": "surface water", "A": "groundwater and surface water"}


def _brief(s: dict) -> dict:
    return clean({"id": str(s["id"]), "name": s["name"], "status": s["status"], "type": TYPES.get(s["company_type"]),
                  "m3": s["abstraction_m3"], "last": s["last_sample"],
                  "act": s["act_params"], "watch": (s["old_params"] or []) + (s["past_params"] or [])
                  + (s["national_params"] or []) + (s["indicator_params"] or [])})


def export() -> None:
    con = connect(read_only=True)
    w = rows(con, "SELECT * FROM meta_window")[0]
    counts = rows(con, "SELECT * FROM meta_counts")[0]
    if OUT_DK.exists():
        shutil.rmtree(OUT_DK)

    by_ww: dict[int, list] = defaultdict(list)
    for r in rows(con, """SELECT id, src, key, en, da, cls, eff_cls, lim_text, card, value, unit, date, peak_date,
                                 peak_value, gstatus, level, why, series_url
                          FROM finding ORDER BY id, ord, src DESC"""):
        by_ww[r.pop("id")].append(r)
    lead = {r.pop("id"): clean(r) for r in rows(con, "SELECT * FROM lead_latest")}

    summaries = rows(con, "SELECT * FROM waterworks_summary ORDER BY id")
    order = {"act": 0, "watch": 1, "ok": 2, "unknown": 3}
    for s in summaries:
        cards, others = [], []
        found = by_ww.get(s["id"], [])
        for key in CARDS:
            rs = [r for r in found if r["card"] == key]
            levels = [r["level"] for r in rs if r["level"]]
            level = min(levels, key=order.get) if levels else ("unknown" if not rs else None)
            cards.append(clean({"key": key, "level": level,
                                "rows": [clean({k: v for k, v in r.items() if k not in ("card",)}) for r in rs]}))
        others = [clean({k: v for k, v in r.items() if k != "card"}) for r in found if r["card"] is None]
        doc = clean({
            "id": str(s["id"]), "name": s["name"], "type": TYPES.get(s["company_type"]),
            "muni": {"code": s["muni_code"], "name": s["muni_name"]}, "region": s["region"],
            "water": WATER.get(s["water_type"]), "m3": s["abstraction_m3"], "m3_year": s["abstraction_year"],
            "permit_m3": s["permit_m3"], "control": s["control_programme"],
            "geus_url": s["geus_url"], "www": s["www"],
            "status": s["status"], "act": s["act_params"], "old": s["old_params"], "past": s["past_params"],
            "national": s["national_params"], "indicator": s["indicator_params"],
            "n_health": s["n_health_tested"], "n_tested": s["n_tested"],
            "last": s["last_sample"], "last_health": s["last_health_sample"],
            "pfas_tested": s["pfas_tested"], "pfas_last": s["pfas_last"],
            "cards": cards, "lead": lead.get(s["id"]), "others": others,
        })
        write(OUT_DK / "waterworks" / f"{s['id']}.json", doc)

    per_muni: dict[int, list] = defaultdict(list)
    for s in sorted(summaries, key=lambda s: (-(s["abstraction_m3"] or 0), s["name"])):
        per_muni[s["muni_code"]].append(_brief(s))
    munis = rows(con, "SELECT * FROM muni_summary ORDER BY name")
    for m in munis:
        write(OUT_DK / "municipality" / f"{m['code']}.json",
              clean({**m, "waterworks": per_muni.get(m["code"])}))

    search = [clean({"id": str(m["code"]), "name": m["name"], "kind": "municipality", "sub": m["region"]})
              for m in munis]
    search += [clean({"id": str(s["id"]), "name": s["name"], "kind": "waterworks", "sub": s["muni_name"]})
               for s in sorted(summaries, key=lambda s: -(s["abstraction_m3"] or 0))]
    write(OUT_DK / "search.json", search)

    pages = ["/dk"] + [f"/dk/municipality/{m['code']}" for m in munis]
    big = sorted(summaries, key=lambda s: -(s["abstraction_m3"] or 0))[:PRERENDER_MAX_WATERWORKS]
    pages += [f"/dk/waterworks/{s['id']}" for s in big]
    write(OUT_DK / "prerender.json", pages)

    # Postcode search: postnummer -> municipality pages (all 98 have a page).
    codes: dict[str, list] = defaultdict(list)
    for t in rows(con, "SELECT nr, name, code, muni_name, n FROM postcode_target ORDER BY nr, rank"):
        note = t["name"] if t["n"] == 1 else "part of " + t["name"]
        codes[t["nr"]].append([f"/dk/municipality/{t['code']}", t["muni_name"], note])
    write(OUT_DK / "postcodes.json", {
        "name": "postnummer", "pattern": "^\\d{4}$", "example": "8000",
        "note": "These are municipalities. Where a postnummer crosses a border, the one at its centre comes first "
                "and the others follow roughly by land area, which is not the same as by number of homes. "
                "Each municipality page lists its waterworks; your municipality can tell you which one supplies your address.",
        "codes": dict(codes)})

    # Map: one point per waterworks, where GEUS places the plant.
    where = {int(p["anlaegid"]): (p["_lon"], p["_lat"])
             for p in json.loads((RAW_DK / "plants.json").read_text()) if "_lon" in p}
    pts = [{"type": "Feature", "geometry": {"type": "Point", "coordinates": list(where[s["id"]])},
            "properties": clean({"id": str(s["id"]), "name": s["name"], "status": s["status"],
                                 "muni": s["muni_name"], "m3": s["abstraction_m3"]})}
           for s in summaries if s["id"] in where]
    if len(pts) < 0.95 * len(summaries):
        raise SystemExit(f"map: only {len(pts)} of {len(summaries)} waterworks have a location")
    write(OUT_DK / "map.geojson", {"type": "FeatureCollection", "features": pts})

    status_n = {r["status"]: r["n"] for r in rows(con, "SELECT status, count(*) n FROM waterworks_summary GROUP BY 1")}
    fetched = json.loads((RAW_DK / "analyses.json.meta.json").read_text())["fetched"]
    meta = {
        "country": CC, "name": "Denmark", "built": w["built"].isoformat(),
        "data_through": counts["data_through"].isoformat(), "extract_date": w["extract_date"].isoformat(),
        "window_start": w["window_start"].isoformat(), "recent_start": w["recent_start"].isoformat(),
        "pfas_sum_through": con.execute("SELECT max(date) FROM gresult WHERE key IN ('pfas4', 'pfas22')").fetchone()[0].isoformat(),
        "unit": "waterworks", "units": "waterworks",
        "status_rule": STATUS_RULE.format(since=w["window_start"].strftime("%-d %B %Y")),
        "sources": [
            {"name": "Jupiter – drinking-water analyses per waterworks (WFS layers jupiter_anlaegsanalyser, "
                     "jupiter_grp_anlaegsanalyser, jupiter_anlaeg_ws, kommunegraenser)",
             "publisher": "GEUS – De Nationale Geologiske Undersøgelser for Danmark og Grønland",
             "url": "https://www.geus.dk/produkter-ydelser-og-faciliteter/data-og-kort/national-boringsdatabase-jupiter",
             "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
             "attribution": f"Contains data from GEUS, the Jupiter database (extract of {w['extract_date'].isoformat()}). "
                            "Water Atlas grouped the results per waterworks and added the status rule.",
             "retrieved": fetched,
             "metadata_url": "https://metadata.geus.dk/geonetwork/srv/api/records/eb3e268c-de8f-4b94-ab7e-5d1f915c3dbb"},
            {"name": "Jupiter – lead results and waterworks web addresses (REST tables pltchemanalysis, pltchemsample, drwplant)",
             "publisher": "GEUS", "url": "https://data.geus.dk/tabellerkoder/tabeller.html",
             "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
             "attribution": "Contains data from GEUS, the Jupiter database.", "retrieved": fetched,
             "metadata_url": "https://metadata.geus.dk/geonetwork/srv/api/records/40ee08f7-4ea3-4692-8eb6-ccc05049f068"},
            {"name": "Bekendtgørelse om vandkvalitet og tilsyn med vandforsyningsanlæg (BEK nr 1272 af 31/10/2025), Bilag 1",
             "publisher": "Miljø- og Ligestillingsministeriet, via Retsinformation",
             "url": "https://www.retsinformation.dk/eli/lta/2025/1272",
             "licence": "Public legal text", "attribution": "Limits quoted from Bilag 1.", "retrieved": "2026-11-26"},
            {"name": "Postnumre with the municipalities they touch (DAWA /postnumre, from DAGI and DAR) (postcode search only)",
             "publisher": "Klimadatastyrelsen; copy of the API response archived by the Internet Archive on "
                          f"{POSTNUMRE_CAPTURED}, before DAWA closed",
             "url": POSTNUMRE_URL,
             "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
             "attribution": "Contains data from Klimadatastyrelsen (postnumre, DAGI/DAR). Water Atlas ordered the "
                            "municipalities using GEUS's municipality outlines.",
             "retrieved": json.loads((RAW_DK / "postnumre.json.meta.json").read_text())["fetched"],
             "metadata_url": "https://datafordeler.dk/vejledning/brugervilkaar/kds-geografiske-data/"},
        ],
        "counts": {"waterworks": len(summaries), "municipalities": len(munis),
                   "plants_without_samples": counts["n_plants_no_samples"],
                   "results": counts["n_results"], "group_results": counts["n_group_results"],
                   **{f"status_{k}": v for k, v in sorted(status_n.items())}},
        "municipalities": [clean({"code": m["code"], "name": m["name"], "region": m["region"],
                                  "n": m["n_waterworks"], "act": m["n_act"], "watch": m["n_watch"],
                                  "ok": m["n_ok"], "unknown": m["n_unknown"]}) for m in munis],
    }
    write(OUT_DK / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_DK.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_DK.rglob("*.json")) / 1e6
    print(f"  wrote {n} files ({size:.1f} MB) to {OUT_DK.relative_to(ROOT)}; {len(pages)} pages to pre-render")


STATUS_RULE = (
    "The bottom line rests on drinking-water test results that waterworks report to GEUS's national Jupiter "
    "database, not on legal violations: Denmark publishes no open register of those. For each test GEUS records "
    "whether the waterworks' most recent sample of a substance is over the legal limit, and whether an earlier "
    "one was. We use GEUS's verdict and count tests from {since} onwards (five years). 'Needs attention' means "
    "the most recent sample of a health-based substance (Danish limits under EU Directive 2020/2184: E. coli, "
    "nitrate, arsenic, nickel, fluoride, PFAS, pesticides, chlorinated solvents and others) is over its limit. "
    "'Worth knowing' means a health-based limit was exceeded earlier in those five years and later samples were "
    "below it, or the last test of a health-based substance was over the limit but is more than five years old, or "
    "a breakdown product of a pesticide or TFA that Denmark limits as a precaution is over its limit, or an "
    "indicator such as coliform bacteria, iron or manganese was over its limit in the last 12 months. 'No concerns "
    "on record' means health-based substances were tested in the five years and none of that happened. 'No recent "
    "tests' means no health-based test in the five years. Lead is shown but does not set the bottom line: most lead "
    "samples are taken at a consumer's tap, where the building's own pipes decide the result. A test result is a "
    "finding, not a legal violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== dk {step}", flush=True)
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

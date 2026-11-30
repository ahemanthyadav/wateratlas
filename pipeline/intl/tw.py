"""Taiwan: official monthly tap-water samples, reported per township.

Usage:  uv run python -m pipeline.intl.tw [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: Ministry of Environment (環境部, MOENV), 每月自來水水質抽驗資料, dataset
DWS_P_28 (data.gov.tw 139648, Open Government Data License v1.0): one row per
sample and parameter, with county, township, sampling address, treatment plant,
date, value and the legal standard, plus a PASS row per sample. The API holds a
rolling window of about 2.5 years, so every fetch is kept as a dated snapshot
and the build reads all of them: history grows with each run.

Township outlines for the map: National Land Surveying and Mapping Center
(NLSC), 鄉鎮市區界線(TWD97經緯度) (data.gov.tw 7441, Open Government Data License
v1.0), downloaded from maps.nlsc.gov.tw (the TGOS link listed on data.gov.tw
refuses non-Taiwan clients).

Postal codes for the search box only: Chunghwa Post (中華郵政), 3碼郵遞區號與行政區
中心點經緯度對照表 (data.gov.tw 25489, Open Government Data License v1.0).

Sampling addresses are never published: they are street addresses of taps
and could identify a household. Pages show township and treatment plant only.
"""
from __future__ import annotations

import csv
import datetime as dt
import gzip
import io
import json
import shutil
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET
import urllib.request
import zipfile
from collections import defaultdict

import duckdb

from ..config import OUT, RAW, ROOT, SNAPSHOTS
from ..db import rows, run
from ..export import clean, round_coords, write
from ..fetch import UA, Source, fetch as fetch_source, snapshot

CC = "tw"
RAW_TW = RAW / "intl" / CC
DB_TW = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_TW = OUT / "intl" / CC
SNAP_NAME = f"intl-{CC}"
SAMPLES = "dws_p_28.csv.gz"

API = "https://data.moenv.gov.tw/api/v2/dws_p_28"
DATASET_PAGE = "https://data.gov.tw/dataset/139648"
MOENV_PAGE = "https://data.moenv.gov.tw/dataset/detail/DWS_P_28"
DATASET_META = "https://data.gov.tw/api/v2/rest/dataset/139648"
# Public keys the portals embed in their own download links (one per resource);
# each is limited to 5,000 calls a day, so the fetch tries them in turn.
FALLBACK_KEYS = ["4c89a32a-a214-461b-bf29-30ff32a61a8a", "af57253c-e838-46da-a1f5-12b43afd75f3"]
PAGE = 1000  # the API's maximum page size

TOWNS = "https://maps.nlsc.gov.tw/download/鄉鎮市區界線(TWD97經緯度).zip"
TOWNS_PAGE = "https://data.gov.tw/dataset/7441"
POSTCODES = "https://www.post.gov.tw/post/download/1050812_行政區經緯度(toPost).xml"
POSTCODES_PAGE = "https://data.gov.tw/dataset/25489"
LICENCE = "Open Government Data License, version 1.0 (政府資料開放授權條款-第1版)"
LICENCE_URL = "https://data.gov.tw/license"
# The attribution the licence's exhibit (顯名聲明) asks for, after "agency, year, dataset and version".
OGDL_NOTICE = ("此開放資料依政府資料開放授權條款 (Open Government Data License) 進行公眾釋出，"
               "使用者於遵守本條款各項規定之前提下，得利用之。政府資料開放授權條款：https://data.gov.tw/license")

PFAS_FROM = "2027-07-01"    # Art. 3-1 PFAS limits apply from this date (民國116年7月1日)


# ---------------------------------------------------------------- fetch

def _keys() -> list[str]:
    keys = []
    try:
        req = urllib.request.Request(DATASET_META, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            for d in json.load(r)["result"]["distribution"]:
                q = urllib.parse.parse_qs(urllib.parse.urlparse(d["resourceDownloadUrl"]).query)
                keys += q.get("api_key", [])
    except OSError as e:
        print(f"  [warn] data.gov.tw metadata unreachable ({e}); using the known keys")
    return list(dict.fromkeys(keys + FALLBACK_KEYS))


def _page(key: str, offset: int) -> list[dict] | None:
    """One page as CSV rows; None when the key is over its daily quota."""
    q = urllib.parse.urlencode({"api_key": key, "limit": PAGE, "offset": offset,
                                "sort": "ckid asc,itemid asc", "format": "CSV"})
    for attempt in range(4):
        try:
            req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                text = r.read().decode("utf-8-sig")
            break
        except OSError as e:
            if attempt == 3:
                raise
            print(f"  [retry] offset {offset}: {e}")
            time.sleep(5 * (attempt + 1))
    if not text.startswith("ckid,"):
        if "5000" in text:  # "每日呼叫API的次數不可大於5000次"
            return None
        raise RuntimeError(f"unexpected API answer at offset {offset}: {text[:200]}")
    return list(csv.DictReader(io.StringIO(text)))


def fetch_samples() -> None:
    """Page through the whole API window and keep it as a gzipped CSV, snapshotted
    under today's date (the API sends no Last-Modified)."""
    RAW_TW.mkdir(parents=True, exist_ok=True)
    keys = _keys()
    out: list[dict] = []
    offset = 0
    while True:
        page = None
        while keys:
            page = _page(keys[0], offset)
            if page is not None:
                break
            print(f"  [quota] key {keys[0][:8]}… is over its daily limit; trying the next")
            keys.pop(0)
        if page is None:
            raise SystemExit("every public API key is over its daily limit; try again tomorrow")
        out += page
        if len(page) < PAGE:
            break
        offset += PAGE
        if offset % 50_000 == 0:
            print(f"  {offset:,} rows", flush=True)
    seen = {(r["ckid"], r["itemid"]) for r in out}
    print(f"  {len(out):,} rows, {len(seen):,} distinct (sample, parameter)")
    dest = RAW_TW / SAMPLES
    tmp = dest.with_suffix(".part")
    with gzip.open(tmp, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    tmp.replace(dest)  # new inode: earlier snapshots keep their bytes
    today = dt.date.today().isoformat()
    (RAW_TW / f"{SAMPLES}.meta.json").write_text(json.dumps(
        {"url": API, "vintage": today, "fetched": today, "rows": len(out)}))
    snapshot(SNAP_NAME, dest, today)


def fetch(refresh: bool = False) -> None:
    RAW_TW.mkdir(parents=True, exist_ok=True)
    meta = RAW_TW / f"{SAMPLES}.meta.json"
    # The API changes monthly; re-read it when asked or when the copy is a week old.
    fresh = meta.exists() and (dt.date.today() - dt.date.fromisoformat(json.loads(meta.read_text())["fetched"])).days < 7
    if refresh or not fresh:
        fetch_samples()
    else:
        print(f"[skip] {SAMPLES} fetched {json.loads(meta.read_text())['fetched']}")
    fetch_source(Source(SNAP_NAME, urllib.parse.quote(TOWNS, safe=":/()"), f"intl/{CC}/towns.zip"), force=refresh)
    fetch_source(Source(SNAP_NAME, urllib.parse.quote(POSTCODES, safe=":/()"), f"intl/{CC}/postcodes.xml"), force=refresh)


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_TW.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_TW), read_only=read_only)
    con.execute("INSTALL spatial; LOAD spatial;")
    return con


def _snapshots() -> list[str]:
    return sorted(str(p) for p in (SNAPSHOTS / SNAP_NAME).glob(f"*/{SAMPLES}"))


def _towns_shp() -> str:
    z = RAW_TW / "towns.zip"
    with zipfile.ZipFile(z) as f:
        shp = [n for n in f.namelist() if n.upper().startswith("TOWN_MOI_") and n.lower().endswith(".shp")]
    if len(shp) != 1:
        raise SystemExit(f"towns.zip: expected one TOWN_MOI_*.shp, found {shp}")
    return f"/vsizip/{z}/{shp[0]}"


def _towns_version() -> tuple[str, str]:
    """('2023', 'TOWN_MOI_1120317') from the shapefile name (ROC date 112-03-17)."""
    layer = _towns_shp().rsplit("/", 1)[1].removesuffix(".shp")
    roc = layer.rsplit("_", 1)[1]
    return str(int(roc[:-4]) + 1911), layer


def _load_postcodes(con) -> None:
    """postcode_raw from Chunghwa Post's XML (DuckDB has no XML reader)."""
    con.execute("CREATE TABLE postcode_raw (name VARCHAR, zip VARCHAR, lon DOUBLE, lat DOUBLE)")
    out = []
    for e in ET.parse(RAW_TW / "postcodes.xml").getroot():
        d = {c.tag: (c.text or "").strip() for c in e}
        out.append((d["行政區名"], d["_x0033_碼郵遞區號"], float(d["中心點經度"]), float(d["中心點緯度"])))
    con.executemany("INSERT INTO postcode_raw VALUES (?, ?, ?, ?)", out)


def build() -> None:
    files = _snapshots()
    if not files or not (RAW_TW / "towns.zip").exists() or not (RAW_TW / "postcodes.xml").exists():
        sys.exit("no raw files: run the fetch step first")
    DB_TW.unlink(missing_ok=True)
    con = connect()
    run(con, "intl/tw/01_load", files="[" + ", ".join(f"'{f}'" for f in files) + "]")
    run(con, "intl/tw/02_prepare", towns=_towns_shp(), built=dt.date.today().isoformat(), pfas_from=PFAS_FROM)
    run(con, "intl/tw/03_township_summary")
    _load_postcodes(con)
    run(con, "intl/tw/04_postcode")
    con.execute("DROP TABLE sample_raw")
    con.execute("CHECKPOINT")
    con.close()


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("townships in the boundary file", "SELECT count(*) FROM township", 360, 375),
    ("township id is unique", "SELECT count(*) - count(DISTINCT id) FROM township_summary", 0, 0),
    ("(sample, parameter) is unique", "SELECT count(*) FROM (SELECT 1 FROM raw GROUP BY ckid, itemid HAVING count(*) > 1)", 0, 0),
    ("every parameter code is classed", "SELECT count(DISTINCT itemid) FROM raw WHERE itemid NOT IN (SELECT itemid FROM param)", 0, 0),
    ("every dated row parsed", "SELECT count(*) FROM raw WHERE date IS NULL", 0, 0),
    ("samples not matched to a township (%)", "SELECT 100.0 * count(*) FILTER (town IS NULL) / count(*) FROM sample", 0, 1),
    ("samples in the window (thousands)", "SELECT n_samples / 1e3 FROM meta_counts", 15, INF),
    ("townships with a sample in the window", "SELECT count(*) FROM township_summary WHERE n_samples > 0", 300, 375),
    ("data_through is within 12 months of the build", "SELECT date_diff('day', data_through, built) FROM meta_window", 0, 365),
    ("no sample dated after the build", "SELECT count(*) FROM sample WHERE date > (SELECT built FROM meta_window)", 0, 0),
    ("every sample has MOENV's verdict", "SELECT count(*) FROM sample WHERE pass IS NULL OR pass NOT IN ('0', '1')", 0, 0),
    # The per-result comparison must agree with MOENV's own per-sample verdict.
    ("samples marked failing with a failing result found (%)", """
        SELECT 100.0 * count(*) FILTER (EXISTS (SELECT 1 FROM result r WHERE r.ckid = s.ckid AND r.over)) / count(*)
        FROM sample s WHERE pass = '0'""", 90, 100),
    ("samples marked passing with a result outside a standard (%)", """
        SELECT 100.0 * count(*) FILTER (EXISTS (SELECT 1 FROM result r WHERE r.ckid = s.ckid AND r.over_raw)) / count(*)
        FROM sample s WHERE pass = '1'""", 0, 0.5),
    ("health-based results outside a standard in samples marked passing",
     "SELECT count(*) FROM result r JOIN sample s USING (ckid) WHERE s.pass = '1' AND r.over_raw AND r.cls IN ('health', 'pfas')", 0, 0),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM township_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every township with an open health failure is act", "SELECT count(*) FROM township_summary WHERE n_open > 0 AND status <> 'act'", 0, 0),
    ("act townships (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM township_summary", 0, 15),
    ("ok townships (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM township_summary", 50, 100),
    ("unknown townships (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM township_summary", 0, 15),
    # Known places and values
    ("Taipei Da'an district has samples", "SELECT n_samples FROM township_summary WHERE county = '臺北市' AND name = '大安區'", 20, INF),
    ("Kaohsiung Zuoying lead result of 0.018 mg/L on 2025-05-13 is a failure",
     "SELECT count(*) FROM failure f JOIN township t ON t.code = f.town WHERE t.name = '左營區' AND f.itemid = 'PB' AND f.date = DATE '2025-05-13' AND f.value = 0.018", 1, 1),
    ("townships with a lead result", "SELECT count(*) FROM township_card WHERE grp = 'lead'", 200, INF),
    ("median nitrate (as N) is plausible (mg/L)", "SELECT median(value) FROM township_card WHERE grp = 'nitrate'", 0.1, 5),
    # Postcode search
    ("postal codes in Chunghwa Post's table", "SELECT count(*) FROM postcode", 360, 400),
    ("postal codes matched to a township (%)", "SELECT 100.0 * count(town) / count(*) FROM postcode", 99, 100),
    ("unmatched postal codes are only 290 / 817 / 819", "SELECT count(*) FROM postcode WHERE town IS NULL AND zip NOT IN ('290', '817', '819')", 0, 0),
    ("every township has a postal code", "SELECT count(*) FROM township t WHERE NOT EXISTS (SELECT 1 FROM postcode p WHERE p.town = t.code)", 0, 0),
    ("postal codes shared by several townships (300, 600)", "SELECT count(DISTINCT zip) FROM postcode WHERE zip IN (SELECT zip FROM postcode GROUP BY zip HAVING count(*) > 1)", 2, 2),
    ("matched postal codes whose centre point lies in the township (%)", "SELECT 100.0 * count(*) FILTER (in_point) / count(town) FROM postcode", 90, 100),
    ("106 is Taipei Da'an district", "SELECT count(*) FROM postcode p JOIN township t ON t.code = p.town WHERE zip = '106' AND t.county = '臺北市' AND t.name = '大安區'", 1, 1),
    ("800 is Kaohsiung Xinxing district", "SELECT count(*) FROM postcode p JOIN township t ON t.code = p.town WHERE zip = '800' AND t.county = '高雄市' AND t.name = '新興區'", 1, 1),
    ("970 is Hualien City", "SELECT count(*) FROM postcode p JOIN township t ON t.code = p.town WHERE zip = '970' AND t.county = '花蓮縣' AND t.name = '花蓮市'", 1, 1),
    ("300 covers Hsinchu City's three districts", "SELECT count(*) FROM postcode p JOIN township t ON t.code = p.town WHERE zip = '300' AND t.county = '新竹市'", 3, 3),
    ("no published field holds a sampling address", "SELECT count(*) FROM information_schema.columns WHERE table_name IN ('township_summary', 'township_card', 'failure', 'plant_summary') AND column_name = 'address'", 0, 0),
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
    for r in rows(con, "SELECT status, count(*) n FROM township_summary GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- export

SIMPLIFY = 0.0005  # degrees (~50 m) for map outlines


def export_map(con) -> None:
    """map.geojson: township outlines with each township's status. The NLSC file is
    in TWD97 geographic coordinates (EPSG:3824), which match WGS84 to well under a
    metre, so no transformation is applied."""
    feats = []
    for r in rows(con, f"""
            SELECT s.id, s.name, s.name_en, s.county, s.county_en, s.status, s.n_samples,
                   ST_AsGeoJSON(ST_SimplifyPreserveTopology(t.geom, {SIMPLIFY})) AS g
            FROM township_summary s JOIN township t ON t.code = s.id ORDER BY s.id"""):
        geom = json.loads(r["g"])
        geom["coordinates"] = round_coords(geom["coordinates"], 4)
        feats.append({"type": "Feature", "geometry": geom, "properties": clean({
            "id": r["id"], "name": f"{r['name']} {r['name_en']}", "status": r["status"],
            "href": f"/tw/township/{r['id']}", "sub": f"{r['county']} {r['county_en']}"})})
    dest = OUT_TW / "map.geojson"
    write(dest, {"type": "FeatureCollection", "features": feats})
    print(f"  map: {len(feats)} townships; {dest.stat().st_size / 1e6:.1f} MB")


def export_postcodes(con) -> None:
    """postcodes.json for the search box (docs/INTERNATIONAL.md, "Postcode search")."""
    codes: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT p.zip, t.code, t.name, t.name_en, t.county, t.county_en
                          FROM postcode p JOIN township t ON t.code = p.town ORDER BY p.zip, t.code"""):
        codes[r["zip"]].append([f"/tw/township/{r['code']}", f"{r['name']} {r['name_en']}", f"{r['county']} {r['county_en']}"])
    dest = OUT_TW / "postcodes.json"
    write(dest, {"name": "postal code (郵遞區號)", "pattern": "^\\d{3}$", "prefix": 3, "example": "106",
                 "note": "Only the first three digits are used: a 3+2 or 3+3 code (e.g. 106-01 or 106-001) "
                         "leads to the same township as its 3-digit code. In Hsinchu City (300) and Chiayi City (600) "
                         "one code covers several districts.",
                 "codes": dict(codes)})
    print(f"  postcodes: {len(codes)} codes; {dest.stat().st_size / 1e3:.1f} kB")


def export() -> None:
    con = connect(read_only=True)
    w = rows(con, "SELECT * FROM meta_window")[0]
    counts = rows(con, "SELECT * FROM meta_counts")[0]
    if OUT_TW.exists():
        shutil.rmtree(OUT_TW)

    cards: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * EXCLUDE (grp_order) FROM township_card ORDER BY id, grp_order"):
        cards[r.pop("id")].append(clean(r))
    failed: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT town AS id, date, plant, en AS name, item, rq, unit, lim, cls, grp, open, recent
                          FROM failure ORDER BY id, date DESC, name"""):
        failed[r.pop("id")].append(clean(r))
    plants: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT town AS id, plant AS name, n_samples AS n, first_sample AS first, last_sample AS last,
                                 n_over, n_open FROM plant_summary ORDER BY id, n_samples DESC, name"""):
        plants[r.pop("id")].append(clean(r))

    towns = rows(con, "SELECT * FROM township_summary ORDER BY id")
    for t in towns:
        write(OUT_TW / "township" / f"{t['id']}.json",
              clean({**t, "plants": plants.get(t["id"]), "cards": cards.get(t["id"]), "failed": failed.get(t["id"])}))

    write(OUT_TW / "search.json", [
        clean({"id": t["id"], "name": f"{t['name']} {t['name_en']}", "kind": "township",
               "sub": f"{t['county']} {t['county_en']}"})
        for t in sorted(towns, key=lambda t: (t["county_code"], t["id"]))])
    pages = ["/tw"] + [f"/tw/township/{t['id']}" for t in towns]
    write(OUT_TW / "prerender.json", pages)
    export_map(con)
    export_postcodes(con)

    status_n = {r["status"]: r["n"] for r in rows(con, "SELECT status, count(*) n FROM township_summary GROUP BY 1")}
    by_county = rows(con, """SELECT county_code AS code, county AS name, county_en AS name_en, count(*) townships,
            count(*) FILTER (status = 'act') act, count(*) FILTER (status = 'watch') watch,
            count(*) FILTER (status = 'ok') ok, count(*) FILTER (status = 'unknown') unknown,
            sum(n_samples) samples
        FROM township_summary GROUP BY ALL ORDER BY name_en""")
    drivers = rows(con, """SELECT en AS name, cls, count(DISTINCT town) AS townships FROM failure
                           WHERE cls <> 'indicator' OR recent GROUP BY 1, 2 ORDER BY 3 DESC, 1 LIMIT 8""")
    smeta = json.loads((RAW_TW / f"{SAMPLES}.meta.json").read_text())
    tmeta = json.loads((RAW_TW / "towns.zip.meta.json").read_text())
    pmeta = json.loads((RAW_TW / "postcodes.xml.meta.json").read_text())
    meta = {
        "country": CC, "name": "Taiwan", "built": w["built"].isoformat(),
        "data_through": w["data_through"].isoformat(), "window_start": w["window_start"].isoformat(),
        "recent_start": w["recent_start"].isoformat(), "first_date": w["first_date"].isoformat(),
        "unit": "township", "units": "townships",
        "status_rule": STATUS_RULE.format(since=max(w["window_start"], w["first_date"]).strftime("%B %Y"),
                                          recent=w["recent_start"].strftime("%B %Y")),
        "pfas_from": PFAS_FROM, "pfas_in_force": w["pfas_in_force"],
        "history": clean({"snapshots": w["n_snapshots"], "first_snapshot": w["first_snapshot"].isoformat(),
                          "last_snapshot": w["last_snapshot"].isoformat()}),
        "sources": [
            {"name": "每月自來水水質抽驗資料 Monthly tap-water inspection results (DWS_P_28)",
             "publisher": "Ministry of Environment (環境部), Department of Water Quality Protection, via data.gov.tw",
             "url": DATASET_PAGE, "licence": LICENCE, "licence_url": LICENCE_URL,
             "attribution": f"環境部 {smeta['fetched'][:4]} 每月自來水水質抽驗資料 (DWS_P_28, API copy of {smeta['fetched']}). "
                            + OGDL_NOTICE,
             "retrieved": smeta["fetched"]},
            {"name": "鄉鎮市區界線(TWD97經緯度) Township boundaries (map only)",
             "publisher": "National Land Surveying and Mapping Center (內政部國土測繪中心)",
             "url": TOWNS_PAGE, "licence": LICENCE, "licence_url": LICENCE_URL,
             "attribution": f"內政部國土測繪中心 {_towns_version()[0]} 鄉鎮市區界線(TWD97經緯度) {_towns_version()[1]}. "
                            + OGDL_NOTICE,
             "retrieved": tmeta["fetched"]},
            {"name": "3碼郵遞區號與行政區中心點經緯度對照表 3-digit postal codes (postcode search only)",
             "publisher": "Chunghwa Post (中華郵政股份有限公司), via data.gov.tw",
             "url": POSTCODES_PAGE, "licence": LICENCE, "licence_url": LICENCE_URL,
             "attribution": "中華郵政股份有限公司 2016 3碼郵遞區號與行政區中心點經緯度對照表 (1050812 版). " + OGDL_NOTICE,
             "retrieved": pmeta["fetched"]},
        ],
        "counts": {"townships": len(towns), "townships_tested": sum(1 for t in towns if t["n_samples"]),
                   "samples": counts["n_samples"], "results": counts["n_results"],
                   "plants": counts["n_plants"], "points": counts["n_points"],
                   "lead_results": counts["n_lead"], "pfas_results": counts["n_pfas"],
                   "samples_unassigned": counts["n_unassigned"],
                   **{f"status_{k}": v for k, v in sorted(status_n.items())}},
        "counties": [clean(r) for r in by_county],
        "drivers": drivers,
    }
    write(OUT_TW / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_TW.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_TW.rglob("*.json*")) / 1e6
    print(f"  wrote {n} files ({size:.1f} MB) to {OUT_TW.relative_to(ROOT)}; {len(pages)} pages to pre-render")


STATUS_RULE = (
    "The bottom line rests on the official tap-water inspections that local environmental agencies carry out "
    "every month and the Ministry of Environment publishes, not on legal violations. For each township we look at "
    "every sample from {since} onwards; each sample is linked to the treatment plant or booster station that "
    "supplies it. 'Needs attention' means that, for at least one health-based parameter (the coliform "
    "standard, and the substances the Drinking Water Quality Standards list as affecting or possibly affecting "
    "health, such as lead, arsenic, nitrate or trihalomethanes), the most recent result for a supplying plant is "
    "outside its legal standard: no later sample from that plant has passed it. 'Worth knowing' means a health-based "
    "standard was failed earlier and later samples from the same plant passed; or a PFAS sum was over the standard "
    "that applies from July 2027; or an indicator (total bacterial count, turbidity, colour, free chlorine, pH, iron, manganese, "
    "aluminium, dissolved solids and similar) was outside its standard since {recent}. 'No concerns on record' means the "
    "township was tested for health-based parameters and none of that happened. 'No recent tests' means no "
    "health-based result from the township is in the data for that period. A failed sample is a test result at one tap, not a legal violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== tw {step}", flush=True)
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

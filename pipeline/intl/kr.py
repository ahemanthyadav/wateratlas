"""South Korea: legally required monthly tests at water treatment plants.

Usage:  uv run python -m pipeline.intl.kr [--refresh] [step ...]
        steps: fetch build check export (default: all, in that order)

Source: 한국수자원공사_법정수질검사결과_먹는물_정수장 (K-water, legal water-quality
test results, drinking water, treatment plants), file dataset 15093930 on the
Korean open-data portal data.go.kr, "이용허락범위 제한 없음" (no restriction on
use). One CSV per year, one row per plant x month with about 60 parameters. It is
downloaded the way the portal's own "다운로드" button does it (a form POST that
returns the file id, then the file); no API key is needed. The data.go.kr OpenAPI
versions of the same data (15090339, 15134145) need a service key and are not
used.

City/county outlines for the map: vuski/admdongkor (CC BY 4.0), derived from
Statistics Korea SGIS boundaries (KOGL Type 1, attribution). Postcode search:
Korea Post's 범위주소 DB from epost.go.kr (the files of data.go.kr 15000302,
"이용허락범위 제한 없음"). Limits are typed
from the drinking-water quality rules, 별표 1 (see 02_prepare.sql).

These are results at the treatment plant, where water leaves it, not at the tap.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, round_coords, write
from ..fetch import UA, snapshot

CC = "kr"
RAW_KR = RAW / "intl" / CC
DB_KR = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_KR = OUT / "intl" / CC
SQL_KR = Path(__file__).resolve().parent.parent / "sql" / "intl" / CC

PORTAL = "https://www.data.go.kr"
DATASET = "15093930"
DATASET_PAGE = f"{PORTAL}/data/{DATASET}/fileData.do"
LICENCE_PAGE = f"{PORTAL}/ugs/selectPortalPolicyView.do"
# admdongkor city/county outlines (simplified), pinned to one release.
SGG_VERSION = "20261001"
SGG_URL = f"https://raw.githubusercontent.com/vuski/admdongkor/master/parquet/simplified/sgg_{SGG_VERSION}_light.parquet"
SGG_PAGE = "https://github.com/vuski/admdongkor"
LAW_PAGE = "https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=278905"
# Korea Post postcode DB, 범위주소 DB (address ranges): postcode search only.
EPOST_URL = "https://www.epost.go.kr/search/areacd/areacd_rangeaddr_DB.zip"
EPOST_PAGE = "https://www.epost.go.kr/search/zipcode/areacdAddressDown.jsp"
EPOST_DATASET = "https://www.data.go.kr/data/15000302/openapi.do"
LAW_TABLE_PDF = "https://www.law.go.kr/LSW/flDownload.do?gubun=&flSeq=156749399&bylClsCd=110201"

CARDS = ["microbes", "lead", "nitrate", "arsenic", "uranium", "fluoride", "metals",
         "pesticides", "solvents", "dbp", "chlorine", "aesthetic"]
SOURCE_EN = {"호소수": "lake or reservoir water", "복류수": "riverbed (subsurface) water", "하천수": "river water",
             "지하수": "groundwater", "용천수": "spring water", "강변여과수": "riverbank-filtered water",
             "계곡수": "mountain stream water", "해수": "seawater (desalinated)", "기타": "other"}


# ---------------------------------------------------------------- fetch

def _post(url: str, data: dict) -> dict:
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode(),
                                 headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def _download(url: str, dest: Path, meta: dict) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    tmp.replace(dest)  # new inode, so earlier snapshots keep their bytes
    dest.with_suffix(dest.suffix + ".meta.json").write_text(json.dumps(meta, ensure_ascii=False))
    snapshot(f"intl-{CC}", dest, meta["vintage"])


def _kwater_file() -> dict:
    """Ask the portal which file the dataset's download button currently serves."""
    req = urllib.request.Request(DATASET_PAGE, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        page = r.read().decode("utf-8", "replace")
    m = re.search(r'id="publicDataDetailPk" name="publicDataDetailPk" value="([^"]+)"', page)
    if not m:
        raise RuntimeError(f"{DATASET_PAGE}: no publicDataDetailPk on the page (layout changed?)")
    d = _post(f"{PORTAL}/tcs/dss/selectFileDataDownload.do",
              {"publicDataDetailPk": m.group(1), "publicDataPk": DATASET, "atchFileId": "",
               "fileDetailSn": "1", "publicDataTyCode": "PR0051"})
    if not d.get("status"):
        raise RuntimeError(f"data.go.kr refused the download: {d.get('error')}")
    info = d["dataSetFileDetailInfo"]
    reg = d.get("fileDataRegistVO") or {}
    return {"atch": d["atchFileId"], "sn": d["fileDetailSn"], "name": info.get("dataNm"),
            "file": reg.get("orginlFileNm"), "updated": (info.get("updtDt") or info.get("registDt") or "")[:10],
            "use_scope": info.get("useScopeCode"), "note": info.get("etcAtentMatter")}


def fetch(refresh: bool = False) -> None:
    RAW_KR.mkdir(parents=True, exist_ok=True)
    dest = RAW_KR / "kwater_plants.csv"
    meta_path = dest.with_suffix(".csv.meta.json")
    try:
        f = _kwater_file()
    except OSError as e:
        if not dest.exists():
            raise
        print(f"[warn] data.go.kr unreachable ({e}); reusing {dest.name}")
        f = None
    if f:
        old = json.loads(meta_path.read_text()) if meta_path.exists() else {}
        if dest.exists() and not refresh and old.get("atch") == f["atch"]:
            print(f"[skip] {dest.name}: {old.get('file')} already present")
        else:
            url = f"{PORTAL}/cmm/cmm/fileDownload.do?" + urllib.parse.urlencode(
                {"atchFileId": f["atch"], "fileDetailSn": f["sn"], "dataNm": f["name"] or "kwater"})
            print(f"[get ] {f['file']} ({f['name']})")
            _download(url, dest, {**f, "url": DATASET_PAGE, "vintage": f["updated"] or dt.date.today().isoformat(),
                                  "fetched": dt.date.today().isoformat()})
    sgg = RAW_KR / f"sgg_{SGG_VERSION}_light.parquet"
    if sgg.exists() and not refresh:
        print(f"[skip] {sgg.name}: already present")
    else:
        print(f"[get ] {SGG_URL}")
        v = SGG_VERSION
        _download(SGG_URL, sgg, {"url": SGG_URL, "vintage": f"{v[:4]}-{v[4:6]}-{v[6:]}",
                                 "fetched": dt.date.today().isoformat()})
    fetch_postcodes(refresh)


def fetch_postcodes(refresh: bool = False) -> None:
    """Korea Post's address-range DB (monthly). The zip holds YYYYMMDD_도로명범위.txt,
    which lists every postcode in use; it is extracted to epost_road_range.txt."""
    z = RAW_KR / "epost_rangeaddr_DB.zip"
    txt = RAW_KR / "epost_road_range.txt"
    if z.exists() and txt.exists() and not refresh:
        print(f"[skip] {z.name}: already present")
        return
    print(f"[get ] {EPOST_URL}")
    tmp = z.with_suffix(".zip.part")
    req = urllib.request.Request(EPOST_URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    with zipfile.ZipFile(tmp) as zf:
        # Member names are CP949 without the UTF-8 flag; Python reads them as CP437.
        names = {n.encode("cp437").decode("cp949") if not zf.getinfo(n).flag_bits & 0x800 else n: n
                 for n in zf.namelist()}
        road = [k for k in names if re.fullmatch(r"\d{8}_도로명범위\.txt", k)]
        if len(road) != 1:
            raise RuntimeError(f"{EPOST_URL}: expected one YYYYMMDD_도로명범위.txt, found {sorted(names)}")
        d = road[0][:8]
        txt.with_suffix(".txt.part").write_bytes(zf.read(names[road[0]]))
    tmp.replace(z)
    txt.with_suffix(".txt.part").replace(txt)
    vintage = f"{d[:4]}-{d[4:6]}-{d[6:]}"
    z.with_suffix(".zip.meta.json").write_text(json.dumps(
        {"url": EPOST_URL, "page": EPOST_PAGE, "file": road[0], "vintage": vintage,
         "fetched": dt.date.today().isoformat()}, ensure_ascii=False))
    snapshot(f"intl-{CC}", z, vintage)


# ---------------------------------------------------------------- build

def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    DB_KR.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_KR), read_only=read_only)
    con.execute("INSTALL spatial; LOAD spatial;")
    return con


def build() -> None:
    csv = RAW_KR / "kwater_plants.csv"
    sgg = RAW_KR / f"sgg_{SGG_VERSION}_light.parquet"
    postcodes = RAW_KR / "epost_road_range.txt"
    if not csv.exists() or not sgg.exists() or not postcodes.exists():
        sys.exit("missing raw files: run the fetch step first")
    DB_KR.unlink(missing_ok=True)
    con = connect()
    run(con, "intl/kr/01_load", csv=csv, sgg=sgg, params=SQL_KR / "params.csv",
        provinces=SQL_KR / "provinces.csv", areas=SQL_KR / "areas.csv")
    run(con, "intl/kr/02_prepare", built=dt.date.today().isoformat())
    run(con, "intl/kr/03_plant_summary")
    run(con, "intl/kr/04_area_summary")
    run(con, "intl/kr/05_postcode", postcodes=postcodes)
    con.execute("DROP TABLE raw_long; DROP TABLE boundary; DROP TABLE postcode_raw; CHECKPOINT")
    con.close()


# ---------------------------------------------------------------- check

INF = float("inf")
# (name, sql returning one number, min, max)
CHECKS = [
    ("plant id is unique", "SELECT count(*) - count(DISTINCT id) FROM plant_summary", 0, 0),
    ("one row per plant and month", "SELECT count(*) FROM (SELECT 1 FROM raw GROUP BY 검사연월, 수도사업자, 시설명 HAVING count(*) > 1)", 0, 0),
    ("treatment plants", "SELECT count(*) FROM plant_summary", 350, 600),
    ("months in the file", "SELECT count(DISTINCT ym) FROM result", 12, 12),
    ("every column of the file is a known parameter", """SELECT count(*) FROM (DESCRIBE raw) d
        WHERE d.column_name NOT IN ('검사연월','수도사업자','시설명','소재지','수원','시설용량','채수일자')
          AND d.column_name NOT IN (SELECT col FROM param)""", 0, 0),
    ("every parameter in params.csv is in the file", "SELECT count(*) FROM param WHERE col NOT IN (SELECT column_name FROM (DESCRIBE raw))", 0, 0),
    ("results (thousands)", "SELECT count(*) / 1e3 FROM result", 250, INF),
    ("every result could be judged (no unknown text)", "SELECT count(*) FROM result WHERE over IS NULL", 0, 0),
    ("sample date is inside its month", "SELECT count(*) FROM result WHERE strftime(date, '%Y-%m') <> ym", 0, 0),
    ("every local supplier has an area", "SELECT count(*) FROM plant WHERE NOT kwater AND supplier_area IS NULL", 0, 0),
    ("every plant location names a known area", "SELECT count(*) FROM plant WHERE location IS NOT NULL AND location_area IS NULL", 0, 0),
    ("every city/county outline has an area", "SELECT count(*) FROM boundary_area WHERE area IS NULL", 0, 0),
    ("every area with plants has an outline", "SELECT count(*) FROM area_summary WHERE id NOT IN (SELECT id FROM area_geom)", 0, 0),
    ("K-water plants with no area", "SELECT count(*) FROM plant WHERE area IS NULL", 0, 15),
    ("data_through is within 24 months of the build", "SELECT date_diff('day', data_through, built) FROM meta_window", 0, 730),
    ("status is one of act / watch / ok / unknown", "SELECT count(*) FROM plant_summary WHERE status NOT IN ('act','watch','ok','unknown') OR status IS NULL", 0, 0),
    ("every plant whose latest health result failed is act", """SELECT count(*) FROM plant_summary s WHERE s.status <> 'act'
        AND s.id IN (SELECT plant FROM plant_param WHERE cls = 'health' AND last_over)""", 0, 0),
    ("act plants (%)", "SELECT 100.0 * count(*) FILTER (status = 'act') / count(*) FROM plant_summary", 0, 10),
    ("ok plants (%)", "SELECT 100.0 * count(*) FILTER (status = 'ok') / count(*) FROM plant_summary", 75, 100),
    ("unknown plants (%)", "SELECT 100.0 * count(*) FILTER (status = 'unknown') / count(*) FROM plant_summary", 0, 5),
    ("results over a limit (%)", "SELECT 100.0 * count(*) FILTER (over) / count(*) FROM result", 0, 0.5),
    # Known places and values
    ("Seoul runs six plants", "SELECT n_local FROM area_summary WHERE id = 'seoul'", 6, 6),
    ("Seoul's Guui plant is in Gwangjin-gu", "SELECT count(*) FROM plant WHERE supplier = '서울특별시' AND facility = '구의' AND location = '서울특별시 광진구'", 1, 1),
    ("Jeongseon's Deoksong plant: turbidity 1.00 NTU in March 2025 fails 0.5", """SELECT count(*) FROM result r JOIN plant p ON p.id = r.plant
        WHERE p.facility = '덕송' AND p.supplier LIKE '%정선군' AND r.key = 'turbidity' AND r.ym = '2025-03' AND r.over""", 1, 1),
    ("lead tested at every plant", "SELECT count(*) FROM plant_summary WHERE id NOT IN (SELECT plant FROM plant_param WHERE key = 'lead')", 0, 0),
    ("median nitrate nitrogen is plausible (mg/L)", "SELECT median(value) FROM result WHERE key = 'nitrate'", 0.3, 5),
    ("uranium values look like µg/L (max under 100)", "SELECT max(value) FROM result WHERE key = 'uranium'", 0, 100),
    ("Gwangju is one area of five districts", "SELECT n_outlines FROM area_geom WHERE id = 'jeonnam-gwangju'", 5, 5),
    # Postcode search
    ("postcodes", "SELECT count(DISTINCT pc) FROM postcode", 30000, 40000),
    ("every postcode is 5 digits", "SELECT count(*) FROM postcode WHERE NOT regexp_full_match(pc, '\\d{5}')", 0, 0),
    ("every postcode row names a known area", "SELECT count(*) FROM postcode WHERE area IS NULL", 0, 0),
    ("postcodes leading to an area page (%)", """SELECT 100.0 * count(DISTINCT pc) FILTER (has_page) / count(DISTINCT pc)
        FROM postcode""", 70, 100),
    ("postcodes spanning several areas", "SELECT count(DISTINCT pc) FROM postcode WHERE rank > 1", 0, 50),
    ("03187 (Jongno-gu) is Seoul", "SELECT count(*) FROM postcode WHERE pc = '03187' AND area = 'seoul' AND rank = 1", 1, 1),
    ("25627 (Gangdong-myeon) is Gangneung", "SELECT count(*) FROM postcode WHERE pc = '25627' AND area = 'gangwon-gangneung' AND rank = 1", 1, 1),
    ("26136 is Jeongseon", "SELECT count(*) FROM postcode WHERE pc = '26136' AND area = 'gangwon-jeongseon' AND rank = 1", 1, 1),
    ("61475 (Dong-gu, Gwangju) is Gwangju", "SELECT count(*) FROM postcode WHERE pc = '61475' AND area = 'jeonnam-gwangju' AND rank = 1", 1, 1),
    ("16431 (Suwon, two districts) is one area", "SELECT count(*) FROM postcode WHERE pc = '16431' AND area = 'gyeonggi-suwon'", 1, 1),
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
    for r in rows(con, "SELECT status, count(*) n FROM plant_summary GROUP BY 1 ORDER BY 1"):
        print(f"       status {r['status']}: {r['n']}")
    con.close()
    print(f"\n  {failed} failed" if failed else "\n  all checks passed")
    return failed == 0


# ---------------------------------------------------------------- romanization

_L = ["g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "", "j", "jj", "ch", "k", "t", "p", "h"]
_V = ["a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae", "oe", "yo", "u", "wo", "we", "wi",
      "yu", "eu", "ui", "i"]
# Final consonant as pronounced before a consonant or at the end, and as carried
# over to the next syllable when that one starts with a silent ㅇ.
_T = ["", "k", "k", "k", "n", "n", "n", "t", "l", "k", "m", "l", "l", "l", "p", "l", "m", "p", "p", "t", "t",
      "ng", "t", "t", "k", "t", "p", "t"]
_T_LINK = ["", "g", "kk", "ks", "n", "nj", "n", "d", "r", "lg", "lm", "lb", "ls", "lt", "lp", "r", "m", "b", "ps",
           "s", "ss", "ng", "j", "ch", "k", "t", "p", ""]


def romanize(s: str) -> str:
    """Approximate Revised Romanization of a Korean name, for English readers.
    Covers carry-over and the common sound changes (ㄹ/ㄴ assimilation, nasalization);
    official spellings can differ, so pages always show the Korean name too."""
    out, i = [], 0
    while i < len(s):
        if not ("가" <= s[i] <= "힣"):
            out.append(" (" if s[i] == "(" else s[i])
            i += 1
            continue
        j = i
        while j < len(s) and "가" <= s[j] <= "힣":
            j += 1
        syl = [((ord(c) - 0xAC00) // 588, (ord(c) - 0xAC00) % 588 // 28, (ord(c) - 0xAC00) % 28) for c in s[i:j]]
        onset = [_L[l] for l, _, _ in syl]
        coda = [_T[t] for _, _, t in syl]
        for k in range(len(syl) - 1):
            t, nl = syl[k][2], syl[k + 1][0]
            if t == 0:
                continue
            if nl == 11 and t != 21:          # carry the final over a silent ㅇ
                coda[k], onset[k + 1] = "", _T_LINK[t]
            elif t == 27 and nl in (0, 3, 12):  # ㅎ + ㄱ/ㄷ/ㅈ -> aspirated
                coda[k], onset[k + 1] = "", {0: "k", 3: "t", 12: "ch"}[nl]
            elif nl == 5:                      # next starts with ㄹ
                if coda[k] in ("n", "l"):
                    coda[k], onset[k + 1] = "l", "l"
                else:
                    coda[k] = {"k": "ng", "t": "n", "p": "m"}.get(coda[k], coda[k])
                    onset[k + 1] = "n"
            elif coda[k] == "l" and nl == 2:   # ㄹ + ㄴ -> ll
                onset[k + 1] = "l"
            elif nl in (2, 6):                 # nasalization before ㄴ/ㅁ
                coda[k] = {"k": "ng", "t": "n", "p": "m"}.get(coda[k], coda[k])
        word = "".join(onset[k] + _V[syl[k][1]] + coda[k] for k in range(len(syl)))
        out.append(word)
        i = j
    text = "".join(out).replace("  ", " ").strip()
    return " ".join(w[:1].upper() + w[1:] for w in text.split(" "))


# ---------------------------------------------------------------- export

def _brief(s: dict) -> dict:
    return clean({"id": s["id"], "name": s["facility"], "en": romanize(s["facility"]), "status": s["status"],
                  "kwater": s["kwater"], "capacity": s["capacity"], "source": SOURCE_EN.get(s["source"], s["source"]),
                  "last": s["last_sample"], "act": s["act_params"],
                  "watch": (s["past_params"] or []) + (s["indicator_params"] or [])})


def _supplier_en(s: dict, areas: dict) -> str:
    if s["kwater"]:
        return "K-water (Korea Water Resources Corporation)"
    a = areas.get(s["supplier_area"])
    if not a:
        return s["supplier"]
    return a["en"] if a["whole"] else f"{a['en']}, {a['province']}"


def export() -> None:
    con = connect(read_only=True)
    w = rows(con, "SELECT * FROM meta_window")[0]
    counts = rows(con, "SELECT * FROM meta_counts")[0]
    if OUT_KR.exists():
        shutil.rmtree(OUT_KR)

    params = {p["key"]: p for p in rows(con, "SELECT * FROM param")}
    areas = {a["id"]: a for a in rows(con, "SELECT * FROM area")}
    per_plant: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT * FROM plant_param ORDER BY plant, ord"):
        p = params[r["key"]]
        per_plant[r.pop("plant")].append(clean({
            "key": r["key"], "en": p["en"], "ko": p["col"].replace("_", ","), "unit": p["unit"], "lim": p["lim"],
            "lim_lo": p["lim_lo"], "kind": p["kind"], "cls": p["cls"], "law": p["law"],
            "applies": r["lim_applies"], "value": r["last_value"], "text": r["last_text"], "date": r["last_date"],
            "max": r["max_value"], "max_date": r["max_date"], "n": r["n"], "n_over": r["n_over"],
            "n_found": r["n_found"], "over_date": r["last_over_date"], "over_value": r["last_over_value"],
            "over_text": r["last_over_text"], "level": r["level"], "card": r["card"]}))
    failed: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT plant, date, key, value, text FROM result WHERE over ORDER BY plant, date DESC, ord"):
        p = params[r["key"]]
        failed[r.pop("plant")].append(clean({**r, "en": p["en"], "unit": p["unit"], "lim": p["lim"],
                                             "lim_lo": p["lim_lo"], "kind": p["kind"], "cls": p["cls"]}))

    order = {"act": 0, "watch": 1, "ok": 2, "unknown": 3}
    plants = rows(con, "SELECT * FROM plant_summary ORDER BY id")
    for s in plants:
        found = per_plant.get(s["id"], [])
        cards = []
        for key in CARDS:
            rs = [{k: v for k, v in r.items() if k != "card"} for r in found if r["card"] == key]
            levels = [r["level"] for r in rs if r.get("applies", False) or r["level"] != "ok"]
            # None: measured, but no limit applies to this plant (uranium at a surface-water plant).
            level = min(levels, key=order.get) if levels else ("unknown" if not rs else None)
            cards.append(clean({"key": key, "level": level, "rows": rs}))
        loc_area = areas.get(s["location_area"])
        area = areas.get(s["area"])
        doc = clean({
            "id": s["id"], "name": s["facility"], "en": romanize(s["facility"]),
            "supplier": s["supplier"], "supplier_en": _supplier_en(s, areas), "kwater": s["kwater"],
            "area": clean({"id": area["id"], "en": area["en"], "ko": area["ko"], "province": area["province"],
                           "province_ko": area["province_ko"], "whole": area["whole"]}) if area else None,
            "location": s["location"],
            "location_area": clean({"id": loc_area["id"], "en": loc_area["en"], "province": loc_area["province"]})
                             if loc_area and loc_area["id"] != s["area"] else None,
            "source": SOURCE_EN.get(s["source"], s["source"]), "source_ko": s["source"], "capacity": s["capacity"],
            "status": s["status"], "act": s["act_params"], "past": s["past_params"], "indicator": s["indicator_params"],
            "n_health": s["n_health"], "n_params": s["n_params"], "n_samples": s["n_samples"],
            "first": s["first_sample"], "last": s["last_sample"], "last_health": s["last_health"],
            "cards": cards, "failed": failed.get(s["id"]),
        })
        write(OUT_KR / "plant" / f"{s['id']}.json", doc)

    per_area: dict[str, list] = defaultdict(list)
    for s in sorted(plants, key=lambda s: (s["kwater"], -(s["capacity"] or 0), s["facility"])):
        if s["area"]:
            per_area[s["area"]].append(_brief(s))
    area_rows = rows(con, "SELECT * FROM area_summary ORDER BY province, en")
    for a in area_rows:
        write(OUT_KR / "area" / f"{a['id']}.json", clean({**a, "plants": per_area.get(a["id"])}))

    search = [clean({"id": a["id"], "name": a["en"], "ko": a["ko"], "kind": "area",
                     "sub": "" if a["whole"] else a["province"]})
              for a in sorted(area_rows, key=lambda a: -a["n_plants"])]
    search += [clean({"id": s["id"], "name": romanize(s["facility"]), "ko": s["facility"], "kind": "plant",
                      "sub": ("K-water" + (f", {s['area_en']}" if s["area_en"] else "")) if s["kwater"] else s["area_en"]})
               for s in sorted(plants, key=lambda s: -(s["capacity"] or 0))]
    write(OUT_KR / "search.json", search)

    pages = ["/kr"] + [f"/kr/area/{a['id']}" for a in area_rows] + [f"/kr/plant/{s['id']}" for s in plants]
    write(OUT_KR / "prerender.json", pages)

    # Map: one polygon per area with plants, coloured by its most serious plant.
    summ = {a["id"]: a for a in area_rows}
    feats = []
    for g in rows(con, "SELECT id, ST_AsGeoJSON(geom) AS gj FROM area_geom ORDER BY id"):
        a = summ.get(g["id"])
        if not a:
            continue
        sub = f"{a['n_plants']} treatment plant{'s' if a['n_plants'] != 1 else ''}"
        if not a["whole"]:
            sub += f" · {a['province']}"
        feats.append({"type": "Feature", "geometry": round_coords(json.loads(g["gj"]), 4),
                      "properties": clean({"id": a["id"], "name": a["en"], "ko": a["ko"], "status": a["worst"],
                                           "href": f"/kr/area/{a['id']}", "sub": sub,
                                           "zones": a["n_plants"], "zones_act": a["n_act"]})})
    write(OUT_KR / "map.geojson", {"type": "FeatureCollection", "features": feats})

    # Postcode search: every postcode -> its area page, or the country home when the
    # area has no plant in the file.
    codes: dict[str, list] = defaultdict(list)
    for r in rows(con, """SELECT p.pc, p.area, p.has_page, a.en FROM postcode p JOIN area a ON a.id = p.area
                          ORDER BY p.pc, p.rank"""):
        href = f"/kr/area/{r['area']}" if r["has_page"] else "/kr"
        prev = next((t for t in codes[r["pc"]] if t[0] == href), None)
        if prev:  # hrefs must be unique per postcode (the site keys the list by them)
            prev[1] += f", {r['en']}"
        else:
            codes[r["pc"]].append([href, r["en"]] if r["has_page"] else [href, r["en"], "no plant of its own in the file"])
    write(OUT_KR / "postcodes.json", {
        "name": "postcode (우편번호)", "pattern": "^\\d{5}$", "example": "03187",
        "note": "Postcode areas from Korea Post. Cities and counties without a plant of their own in the K-water "
                "file lead to the country page; their water may come from a K-water plant listed there.",
        "codes": dict(codes)})
    pc_size = (OUT_KR / "postcodes.json").stat().st_size / 1e6

    status_n = {r["status"]: r["n"] for r in rows(con, "SELECT status, count(*) n FROM plant_summary GROUP BY 1")}
    unplaced = [_brief(s) for s in plants if not s["area"]]
    findings = rows(con, """SELECT p.en, p.cls, count(*) AS results, count(DISTINCT r.plant) AS plants
                            FROM result r JOIN param p USING (key) WHERE r.over GROUP BY ALL ORDER BY plants DESC, p.en""")
    km = json.loads((RAW_KR / "kwater_plants.csv.meta.json").read_text())
    gm = json.loads((RAW_KR / f"sgg_{SGG_VERSION}_light.parquet.meta.json").read_text())
    em = json.loads((RAW_KR / "epost_rangeaddr_DB.zip.meta.json").read_text())
    meta = {
        "country": CC, "name": "South Korea", "built": w["built"].isoformat(),
        "data_through": w["data_through"].isoformat(), "window_start": w["window_start"].isoformat(),
        "file_start": w["file_start"].isoformat(),
        "unit": "treatment plant", "units": "treatment plants",
        "status_rule": STATUS_RULE.format(since=w["window_start"].strftime("%B %Y"),
                                          until=w["data_through"].strftime("%B %Y")),
        "sources": [
            {"name": "한국수자원공사_법정수질검사결과_먹는물_정수장 (K-water: legal water-quality test results, drinking water, "
                     "treatment plants)",
             "publisher": "Korea Water Resources Corporation (K-water), via the Public Data Portal data.go.kr",
             "url": DATASET_PAGE, "licence": "이용허락범위 제한 없음 (no restriction on use)", "licence_url": LICENCE_PAGE,
             "attribution": f"K-water, 법정수질검사결과_먹는물_정수장, file {km.get('file') or km.get('name')} "
                            f"(data.go.kr dataset {DATASET}, updated {km['vintage']}). Water Atlas grouped the results "
                            "per plant and added the status rule.",
             "retrieved": km["fetched"]},
            {"name": "먹는물 수질기준 및 검사 등에 관한 규칙, 별표 1 먹는물의 수질기준 (drinking-water quality standards)",
             "publisher": "Ministry of Climate, Energy and Environment, via the National Law Information Center (law.go.kr)",
             "url": LAW_PAGE, "licence": "Public legal text", "attribution": "Limits quoted from 별표 1 (amended 2021-09-16).",
             "retrieved": "2026-11-28"},
            {"name": f"admdongkor city/county boundaries, {gm['vintage']} (map only)",
             "publisher": "vuski/admdongkor, from Statistics Korea SGIS boundaries", "url": SGG_PAGE,
             "licence": "CC BY 4.0 (source: KOGL Type 1)", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
             "attribution": "This data is derived from administrative-dong boundaries released by Statistics Korea SGIS "
                            "(https://sgis.kostat.go.kr) under KOGL Type 1, modified by vuski/admdongkor "
                            "(https://github.com/vuski/admdongkor), distributed under CC BY 4.0.",
             "retrieved": gm["fetched"]},
            {"name": "우편번호 DB, 범위주소 DB (Korea Post postcode database, address ranges) (postcode search only)",
             "publisher": "Korea Post (과학기술정보통신부 우정사업본부), epost.go.kr; listed on data.go.kr as dataset 15000302",
             "url": EPOST_PAGE, "licence": "이용허락범위 제한 없음 (no restriction on use)", "licence_url": EPOST_DATASET,
             "attribution": f"Korea Post, 범위주소 DB {em['file']} (postcodes as of {em['vintage']}). Water Atlas matched "
                            "each postcode to its city or county.",
             "retrieved": em["fetched"]},
        ],
        "counts": {"plants": counts["n_plants"], "areas": counts["n_areas"], "suppliers": counts["n_suppliers"],
                   "kwater_plants": counts["n_kwater"], "plants_no_area": counts["n_no_area"],
                   "rows": counts["n_rows"], "results": counts["n_results"], "results_over": counts["n_over"],
                   **{f"status_{k}": v for k, v in sorted(status_n.items())}},
        "areas": [clean({"id": a["id"], "en": a["en"], "ko": a["ko"], "province": a["province"], "whole": a["whole"],
                         "n": a["n_plants"], "kwater": a["n_kwater"], "act": a["n_act"], "watch": a["n_watch"],
                         "ok": a["n_ok"], "unknown": a["n_unknown"]}) for a in area_rows],
        "unplaced": unplaced,
        "findings": findings,
    }
    write(OUT_KR / "meta.json", meta)
    con.close()
    n = sum(1 for _ in OUT_KR.rglob("*.json"))
    size = sum(p.stat().st_size for p in OUT_KR.rglob("*.json")) / 1e6
    msize = (OUT_KR / "map.geojson").stat().st_size / 1e6
    print(f"  wrote {n} files ({size:.1f} MB) to {OUT_KR.relative_to(ROOT)}; {len(pages)} pages to pre-render; "
          f"map.geojson {len(feats)} areas, {msize:.2f} MB; postcodes.json {len(codes)} codes, {pc_size:.2f} MB")
    if msize > 3:
        raise SystemExit("map.geojson is over 3 MB: simplify, or switch to map.pmtiles")


STATUS_RULE = (
    "The bottom line rests on the legally required monthly tests at each water treatment plant, as K-water publishes "
    "them, not on legal violations: no open register of those was found. The samples are taken where treated water "
    "leaves the plant, not at anyone's tap, so pipes between the plant and your home, including lead pipes or a "
    "building's water tank, are not reflected. We look at every monthly result from {since} to {until}. 'Needs "
    "attention' means that for at least one health-based parameter (E. coli, lead, arsenic, nitrate, fluoride, "
    "uranium, other metals, pesticides, solvents, residual chlorine or disinfection by-products) the plant's most "
    "recent result is over the Korean legal limit, with no passing result since. 'Worth knowing' means a health-based "
    "limit was exceeded earlier in those twelve months and later results passed, or an indicator (total coliforms, "
    "general bacteria, or a taste, colour and appearance parameter such as turbidity, iron or manganese) failed at least "
    "once. 'No concerns on record' means health-based parameters were tested and none of that happened. 'No recent "
    "tests' means no health-based result in the twelve months. Limits are those of the drinking-water quality rules "
    "(먹는물 수질기준), which allow a result equal to the limit. A failed result is a test result, not a legal violation."
)


def main(argv: list[str]) -> None:
    refresh = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== kr {step}", flush=True)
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

"""India: a district map of groundwater quality at CGWB monitoring wells.

Usage:  uv run python -m pipeline.intl.in_ [--refresh] [fetch|build|check|export ...]

fetch -> build -> check -> export, in one module (docs/INTERNATIONAL.md, docs/intl/in.md).
The module is called in_ because `in` is a Python keyword.

This is a context atlas, not a "check your water" tool: there is no per-utility
report and no bottom line. The wells are monitoring wells in shallow aquifers,
not anyone's tap.

Sources
  cgwb      Central Ground Water Board, "Ground Water Quality Data - <year>": one
            row per monitoring well per year, published as PDF tables (Excel
            exports) on cgwb.gov.in/en/ground-water-quality. Reuse: CGWB website
            copyright policy (free reproduction with acknowledgement). Each year
            lists the official URL first; where cgwb.gov.in is unreachable, a
            byte-identical Internet Archive capture of the same file is used and
            recorded as such. Parsed with poppler's `pdftotext -tsv`.
  boundary  District Boundary, National Water Data Portal (NWIC), drawn by
            Survey of India, keyed by LGD district code. Reuse: NWDP copyright
            policy (same wording as CGWB's).
  pincode   All India Pincode Directory, Department of Posts on data.gov.in
            (GODL-India): one row per post office with PIN code, district and a
            point. PIN code search only. data.gov.in refuses many networks; a
            byte-for-byte Internet Archive capture of the same official file URL is
            the fallback and is recorded as such.

Not used, and why (docs/intl/in.md): the NWDP per-state CGWB chemistry CSVs
(fluoride, nitrate and potassium are empty in every row; every 2018 arsenic
value is 0; uranium mixes mg/L and ug/L), the JJM dashboards and WQMIS (no reuse
licence), data.gov.in district tap-coverage tables (only a few states, from
parliamentary answers), the 2024 Functionality Assessment (PDF only).
"""
from __future__ import annotations

import csv
import datetime as dt
import email.utils
import io
import json
import re
import shutil
import ssl
import subprocess
import sys
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

import duckdb

from ..config import OUT, RAW, ROOT
from ..db import rows, run
from ..export import clean, round_coords, write
from ..fetch import UA, snapshot

CC = "in"
RAW_IN = RAW / "intl" / CC
WORK = ROOT / "data" / "intl" / CC          # parsed CSVs (derived from the PDFs)
DB_IN = ROOT / "data" / "intl" / f"{CC}.duckdb"
OUT_IN = OUT / "intl" / CC

CGWB_PAGE = "https://cgwb.gov.in/en/ground-water-quality"
CGWB_POLICY = "https://cgwb.gov.in/en/website-policies"
NWDP_POLICY = "https://nwdp.nwic.gov.in/footer/copyrightPolicy"
NWDP_BOUNDARY_PAGE = "https://nwdp.nwic.gov.in/en/dataset/district-boundary"
BIS_PAGE = "https://www.bis.gov.in/other/DrinWatIS10500.pdf"

# One entry per yearly CGWB data file. URLs are tried in order; the first is
# always the official one. Missing years are skipped (the build uses whatever
# was downloaded), so a year can be added here as soon as it is reachable.
CGWB_FILES = [
    {"year": 2024, "file": "CGWB_GWQ_2024.pdf",
     "urls": ["https://cgwb.gov.in/sites/default/files/inline-files/CGWB_GWQ_2024.pdf"]},
    {"year": 2023, "file": "final_nhs-wq_pre_2023_compressed.pdf",
     "urls": ["https://cgwb.gov.in/sites/default/files/inline-files/final_nhs-wq_pre_2023_compressed.pdf"]},
    {"year": 2022, "file": "final_nhs-wq_pre_2022_compressed.pdf",
     "urls": ["https://cgwb.gov.in/sites/default/files/inline-files/final_nhs-wq_pre_2022_compressed.pdf",
              "https://web.archive.org/web/20250217004114id_/https://cgwb.gov.in/sites/default/files/"
              "inline-files/final_nhs-wq_pre_2022_compressed.pdf"]},
    {"year": 2019, "file": "WQ-2019-WebSiteUP.pdf",
     "urls": ["https://www.cgwb.gov.in/old_website/WQ/Water%20Quality/WQ-2019-WebSiteUP.pdf",
              "https://web.archive.org/web/20250425221444id_/https://www.cgwb.gov.in/old_website/WQ/"
              "Water%20Quality/WQ-2019-WebSiteUP.pdf"]},
]
BOUNDARY = {"file": "district_nwic_shp.zip",
            "urls": ["https://nwdp.nwic.gov.in/dataset/6c1af675-1dec-4927-882c-c1ba9d73f76b/resource/"
                     "afc566a0-b3ff-4562-af8d-4f0a908670f7/download/district_nwic_shp.zip"]}
PIN_CATALOG = "https://www.data.gov.in/catalog/all-india-pincode-directory"
GODL = "https://www.data.gov.in/Godl"
PINCODE = {"file": "pincode.csv",
           "urls": ["https://www.data.gov.in/files/ogdpv2dms/s3fs-public/dataurl03122020/pincode.csv",
                    "https://web.archive.org/web/20250221041734id_/https://www.data.gov.in/files/ogdpv2dms/"
                    "s3fs-public/dataurl03122020/pincode.csv"]}
PIN_MIN_SHARE = 0.1   # a PIN leads to every district with at least this share of its post offices
PIN_MAX_TARGETS = 4
# nwdp.nwic.gov.in does not send its intermediate certificate. Rather than turn
# verification off, add the issuer named in the certificate's AIA field.
NWDP_INTERMEDIATE = "http://crt.sectigo.com/SectigoPublicServerAuthenticationCADVR36.crt"

# IS 10500:2012 (Second Revision) with Amendments 1 (2015), 2 (2018), 3 (2021), 4 (2021).
# acceptable = "Requirement (Acceptable Limit)"; permissible = "Permissible Limit in the
# Absence of Alternate Source" (None where the standard says "No relaxation").
# Units are the standard's: mg/l. aliases = normalised CGWB column headings.
PARAMS = [
    {"key": "arsenic", "name": "Arsenic", "unit": "mg/L", "acceptable": 0.01, "permissible": None,
     "ref": "Table 3 (x) Total arsenic (as As); Amendment 1 (2015) set the permissible limit to 'No relaxation'",
     "aliases": ["as", "arsenic", "totalarsenic"]},
    {"key": "fluoride", "name": "Fluoride", "unit": "mg/L", "acceptable": 1.0, "permissible": 1.5,
     "ref": "Table 2 (x) Fluoride (as F)", "aliases": ["f", "fluoride"]},
    {"key": "nitrate", "name": "Nitrate", "unit": "mg/L", "acceptable": 45.0, "permissible": None,
     "ref": "Table 2 (xvi) Nitrate (as NO3)", "aliases": ["no3", "nitrate"]},
    {"key": "uranium", "name": "Uranium", "unit": "mg/L", "acceptable": 0.03, "permissible": None,
     "ref": "Table 3 (xiii) Uranium, added by Amendment 3 (2021)", "aliases": ["u", "uranium"]},
    {"key": "iron", "name": "Iron", "unit": "mg/L", "acceptable": 1.0, "permissible": None,
     "ref": "Table 2 (xii) Iron (as Fe); Amendment 1 (2015) raised the limit from 0.3 to 1.0",
     "aliases": ["fe", "iron"]},
    {"key": "tds", "name": "Salinity (total dissolved solids)", "unit": "mg/L", "acceptable": 500.0,
     "permissible": 2000.0, "ref": "Table 1 (vi) Total dissolved solids", "aliases": ["tds"]},
]
TEXT_COLS = {"state": ["state"], "district": ["district"], "block": ["block"],
             "location": ["location", "village", "site", "locationname"],
             "well": ["wellid", "gemsidw", "gemsid", "stationcode", "wellno"],
             "season": ["season"]}
NUM_COLS = {"lat": ["latitude", "lat"], "lon": ["longitude", "long", "lon"], "year": ["year"]}
DMS = re.compile(r"(\d{1,2})\s*°\s*(\d{1,2})?\s*['′]?\s*(\d{1,2}(?:\.\d+)?)?\s*[\"″]?\s*N\s*,?\s*"
                 r"(\d{2,3})\s*°\s*(\d{1,2})?\s*['′]?\s*(\d{1,2}(?:\.\d+)?)?\s*[\"″]?\s*E")
FLAG = re.compile(r"^(?:BDL|ND|N\.?D\.?|NIL|<\s*[0-9.]+|[0-9]*\.?[0-9]+)$", re.I)

MIN_NATIONAL = 5000   # wells tested nationally before a year can be a parameter's map year
WINDOW_YEARS = 6      # years shown on district pages: the map year and up to this many before
PRERENDER_ALL = True  # ~730 district pages; well under the ~3,000 per-country limit


# ---------------------------------------------------------------- fetch

def _ssl_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    cert = RAW_IN / "sectigo-dv-r36.crt"
    try:
        if not cert.exists():
            cert.parent.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(NWDP_INTERMEDIATE, timeout=60) as r:
                cert.write_bytes(r.read())
        ctx.load_verify_locations(cadata=ssl.DER_cert_to_PEM_cert(cert.read_bytes()))
    except OSError as e:
        print(f"  [warn] could not load the NWDP intermediate certificate: {e}")
    return ctx


def _get(urls: list[str], dest: Path, force: bool, ctx: ssl.SSLContext) -> bool:
    """Download the first URL that answers. Keeps a .meta.json with the URL used."""
    meta = dest.with_suffix(dest.suffix + ".meta.json")
    if dest.exists() and not force:
        print(f"[skip] {dest.relative_to(RAW)} already present")
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".part")
        for url in urls:
            print(f"[get ] {url}")
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=90, context=ctx) as r, open(tmp, "wb") as f:
                    modified = r.headers.get("Last-Modified")
                    shutil.copyfileobj(r, f)
            except OSError as e:
                print(f"  [fail] {e}")
                continue
            tmp.replace(dest)  # new inode: earlier snapshots keep their bytes
            when = email.utils.parsedate_to_datetime(modified).date() if modified else dt.date.today()
            if m := re.search(r"web\.archive\.org/web/(\d{8})", url):  # an archived copy: its capture date
                when = dt.datetime.strptime(m.group(1), "%Y%m%d").date()
            meta.write_text(json.dumps({"url": url, "official": url == urls[0], "vintage": when.isoformat(),
                                        "fetched": dt.date.today().isoformat()}))
            break
        else:
            return dest.exists()
    if meta.exists():
        snapshot(f"intl-{CC}", dest, json.loads(meta.read_text())["vintage"])
    return True


def fetch(force: bool = False) -> None:
    ctx = _ssl_context()
    for f in CGWB_FILES:
        if not _get(f["urls"], RAW_IN / "cgwb" / f["file"], force, ctx):
            print(f"  [warn] CGWB {f['year']} data file not reachable; that year is left out")
    if not _get(BOUNDARY["urls"], RAW_IN / "boundary" / BOUNDARY["file"], force, ctx):
        raise SystemExit("district boundary not reachable and not on disk")
    if not _get(PINCODE["urls"], RAW_IN / "pincode" / PINCODE["file"], force, ctx):
        print("  [warn] PIN code directory not reachable; PIN code search is left out")
    with zipfile.ZipFile(RAW_IN / "boundary" / BOUNDARY["file"]) as z:
        for info in z.infolist():
            target = (RAW_IN / "boundary" / info.filename).resolve()
            if (RAW_IN / "boundary").resolve() not in target.parents:
                raise RuntimeError(f"unsafe path in boundary zip: {info.filename}")
            if not target.exists() or target.stat().st_size != info.file_size:
                z.extract(info, RAW_IN / "boundary")


# ---------------------------------------------------------------- parse (PDF table -> CSV)

def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _lines(pdf: Path):
    """Words of the PDF grouped into printed lines: [(page, top, [(left, right, text)])]."""
    out = subprocess.run(["pdftotext", "-tsv", str(pdf), "-"], capture_output=True, check=True)
    by: dict[tuple, list] = defaultdict(list)
    for r in csv.DictReader(io.StringIO(out.stdout.decode("utf-8", "replace")), delimiter="\t",
                            quoting=csv.QUOTE_NONE):
        if r["level"] != "5" or not r["text"].strip():
            continue
        left, top, width = float(r["left"]), float(r["top"]), float(r["width"])
        by[(int(r["page_num"]), round(top))].append((left, left + width, r["text"].strip()))
    merged: list = []
    for key in sorted(by):
        if merged and merged[-1][0] == key[0] and key[1] - merged[-1][1] <= 1.5:
            merged[-1][2].extend(by[key])
        else:
            merged.append([key[0], key[1], list(by[key])])
    return [(p, t, sorted(ws)) for p, t, ws in merged]


def _header(ws: list, gap: float = 6.0) -> list:
    """Header words -> cells (left, right, text); words closer than `gap` belong together."""
    cells: list = []
    for left, right, s in ws:
        if cells and left - cells[-1][1] < gap:
            cells[-1] = (cells[-1][0], right, cells[-1][2] + " " + s)
        else:
            cells.append((left, right, s))
    return cells


def _column(text: str) -> tuple[str | None, float]:
    """Map a CGWB column heading to (canonical name, factor to the standard's unit)."""
    base = _norm(text.split("(")[0].replace("in μS/cm", "").replace("in µS/cm", ""))
    factor = 0.001 if re.search(r"ppb|[µμu]g", text, re.I) else 1.0
    base = re.sub(r"(ppb|mgl|ugl)$", "", base)
    for p in PARAMS:
        if base in p["aliases"]:
            return p["key"], factor
    for name, aliases in {**TEXT_COLS, **NUM_COLS}.items():
        if base in aliases:
            return name, 1.0
    return None, 1.0


def parse_pdf(pdf: Path, year: int, dest: Path) -> dict:
    """Read a CGWB yearly table into a CSV with one row per well and raw value strings.

    Columns are found from each page's header line (or the last header seen) and every
    word goes to the header cell whose centre is nearest. Values are kept as printed
    ('BDL', '<0.1', '-'); SQL decides what they mean.
    """
    keys = ["state", "district", "block", "location", "well", "season", "lat", "lon", "year"]
    params = [p["key"] for p in PARAMS]
    hdr = None
    out, factors, headers_seen = [], {}, set()
    for page, top, ws in _lines(pdf):
        toks = {_norm(s) for _, _, s in ws}
        if "ph" in toks and ("state" in toks or "district" in toks):
            hdr = []
            for left, right, text in _header(ws):
                name, factor = _column(text)
                hdr.append((left, right, name))
                headers_seen.add(text)
                if name in params:
                    factors[name] = factor
            continue
        if hdr is None:
            continue
        split = []
        for left, right, s in ws:  # "(W254058084434301)Bihar": a well ID glued to the state
            if m := re.fullmatch(r"\(([^)]+)\)(\S+)", s):
                cut = left + (right - left) * (len(m.group(1)) + 2) / len(s)
                split += [(left, cut, m.group(1)), (cut + 3, right, m.group(2))]
            else:
                split.append((left, right, s))
        ws = split
        centres = [(a + b) / 2 for a, b, _ in hdr]
        text_cols = [j for j, h in enumerate(hdr) if h[2] in TEXT_COLS]
        cells: dict[str, list] = defaultdict(list)
        for left, right, s in ws:
            c = (left + right) / 2
            # Words go to the nearest heading; words that are not numbers only to a text
            # column (abbreviated states like "M P" sit right next to the serial number).
            pool = range(len(centres)) if FLAG.match(s.replace(",", "")) or not text_cols else text_cols
            i = min(pool, key=lambda j: abs(centres[j] - c))
            cells[hdr[i][2] or "_other"].append(s)
        row = {"page": page}
        spill: list[str] = []
        for k in keys[:6]:
            row[k] = " ".join(cells.get(k, []))
        for k in ["lat", "lon", "year", *params]:
            vals = cells.get(k, [])
            good = [v for v in vals if FLAG.match(v.replace(",", ""))]
            spill += [v for v in vals if not FLAG.match(v.replace(",", "")) and v not in ("-", "—")]
            row[k] = good[-1].replace(",", "") if good else ""
        if spill:  # long place names run into the next (numeric) column
            row["location"] = (row["location"] + " " + " ".join(spill)).strip()
        if not row["lat"] and (m := DMS.search(row["location"])):  # Odisha 2019 prints 20°48'18" N 84°13'28" E
            d = [float(x or 0) for x in m.groups()]
            row["lat"], row["lon"] = f"{d[0] + d[1] / 60 + d[2] / 3600:.5f}", f"{d[3] + d[4] / 60 + d[5] / 3600:.5f}"
            row["location"] = (row["location"][:m.start()] + row["location"][m.end():]).strip()
        try:
            lat, lon = float(row["lat"]), float(row["lon"])
        except ValueError:
            lat = lon = None
        if not row["state"] and lat is None:
            continue  # title, footer or page furniture
        if not (row["district"] or lat is not None):
            continue
        row["year"] = str(year)  # the file's year; a few rows misprint it
        row["seq"] = len(out) + 1
        out.append(row)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["seq", "page", *keys, *params])
        w.writeheader()
        w.writerows(out)
    missing = [p for p in params if p not in factors]
    return {"year": year, "rows": len(out), "factors": factors, "missing": missing,
            "headers": sorted(headers_seen)}


# ---------------------------------------------------------------- build

def build() -> None:
    files = []
    for f in CGWB_FILES:
        pdf = RAW_IN / "cgwb" / f["file"]
        if not pdf.exists():
            continue
        info = parse_pdf(pdf, f["year"], WORK / f"cgwb_{f['year']}.csv")
        meta_path = pdf.with_suffix(pdf.suffix + ".meta.json")
        info |= json.loads(meta_path.read_text()) if meta_path.exists() else {}
        info["file"] = f["file"]
        print(f"  parsed CGWB {f['year']}: {info['rows']:,} rows; not in this file: {', '.join(info['missing']) or 'none'}")
        files.append(info)
    if not files:
        raise SystemExit("no CGWB data file on disk; run fetch")

    if DB_IN.exists():
        DB_IN.unlink()
    DB_IN.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_IN))
    con.execute("INSTALL spatial; LOAD spatial; SET geometry_always_xy = true")

    con.execute("""CREATE TABLE param (key VARCHAR PRIMARY KEY, name VARCHAR, unit VARCHAR,
                   acceptable DOUBLE, permissible DOUBLE, ref VARCHAR, ord INTEGER)""")
    con.executemany("INSERT INTO param VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [(p["key"], p["name"], p["unit"], p["acceptable"], p["permissible"], p["ref"], i)
                     for i, p in enumerate(PARAMS)])
    con.execute("""CREATE TABLE source_file (year INTEGER, file VARCHAR, url VARCHAR, official BOOLEAN,
                   vintage VARCHAR, rows INTEGER, missing VARCHAR[])""")
    con.execute("CREATE TABLE unit_factor (year INTEGER, param VARCHAR, factor DOUBLE)")
    for info in files:
        con.execute("INSERT INTO source_file VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [info["year"], info["file"], info.get("url"), info.get("official"),
                     info.get("vintage"), info["rows"], info["missing"]])
        con.executemany("INSERT INTO unit_factor VALUES (?, ?, ?)",
                        [(info["year"], k, v) for k, v in info["factors"].items()])
    con.execute("CREATE TABLE meta (key VARCHAR PRIMARY KEY, value VARCHAR)")
    con.execute("INSERT INTO meta VALUES ('built', ?)", [dt.date.today().isoformat()])

    shp = next((RAW_IN / "boundary").glob("*.shp"))
    run(con, "intl/in/01_district", shp=shp)
    run(con, "intl/in/02_sample", csv_glob=WORK / "cgwb_*.csv")
    run(con, "intl/in/03_sample_district")
    run(con, "intl/in/04_summary", min_national=MIN_NATIONAL, window=WINDOW_YEARS)
    pin = RAW_IN / "pincode" / PINCODE["file"]
    if pin.exists():
        run(con, "intl/in/05_pincode", pin_csv=pin, min_share=PIN_MIN_SHARE, max_targets=PIN_MAX_TARGETS)
        meta_path = pin.with_suffix(pin.suffix + ".meta.json")
        for k, v in (json.loads(meta_path.read_text()) if meta_path.exists() else {}).items():
            con.execute("INSERT INTO meta VALUES (?, ?)", [f"pin_{k}", json.dumps(v)])
    con.close()


# ---------------------------------------------------------------- check

INF = float("inf")
CHECKS = [
    ("district.code is unique", "SELECT count(*) - count(DISTINCT code) FROM district", 0, 0),
    ("districts loaded (SoI, with LGD code)", "SELECT count(*) FROM district WHERE has_page", 700, 800),
    ("states and UTs", "SELECT count(DISTINCT state_code) FROM district", 34, 37),
    ("district polygons valid after repair", "SELECT count(*) FROM district WHERE NOT ST_IsValid(geom)", 0, 0),
    ("sample key is unique", "SELECT count(*) - count(DISTINCT sample_id) FROM sample", 0, 0),
    ("wells per loaded year", "SELECT min(n) FROM (SELECT count(*) n FROM sample GROUP BY year)", 10000, 20000),
    ("wells with usable coordinates (%)", "SELECT 100.0 * count(*) FILTER (lat IS NOT NULL) / count(*) FROM sample", 95, 100),
    ("wells matched to a district (%)", "SELECT 100.0 * count(*) FILTER (district_code IS NOT NULL) / count(*) FROM sample", 97, 100),
    ("point and name agree where both exist (%)", """SELECT 100.0 * count(*) FILTER (point_code = name_code)
        / count(*) FROM sample WHERE point_code IS NOT NULL AND name_code IS NOT NULL""", 85, 100),
    ("result key is unique", "SELECT count(*) FROM (SELECT 1 FROM result GROUP BY sample_id, param HAVING count(*) > 1)", 0, 0),
    ("no negative values", "SELECT count(*) FROM result WHERE value < 0", 0, 0),
    ("unreadable value strings (%)", "SELECT 100.0 * count(*) FILTER (kind = 'unreadable') / count(*) FROM result", 0, 1),
    ("over-limit counts never exceed tested", "SELECT count(*) FROM district_param WHERE n_over > n_tested OR n_over_acc > n_tested", 0, 0),
    ("over-permissible is a subset of over-acceptable", "SELECT count(*) FROM district_param WHERE n_over > n_over_acc", 0, 0),
    ("every parameter has a map year or is marked absent", "SELECT count(*) FROM param WHERE map_year IS NULL AND key NOT IN ('arsenic', 'iron')", 0, 0),
    # Plausibility against CGWB's own national figures (AGWQR 2024 for 2023 data:
    # nitrate 19.8 %, fluoride 9.0 %; AGWQR 2025 for 2024 data). Wide bands: other years differ.
    ("national nitrate share over 45 mg/L (%)", "SELECT pct FROM national_param WHERE param = 'nitrate' AND year = (SELECT map_year FROM param WHERE key = 'nitrate')", 10, 30),
    ("national fluoride share over 1.5 mg/L (%)", "SELECT pct FROM national_param WHERE param = 'fluoride' AND year = (SELECT map_year FROM param WHERE key = 'fluoride')", 4, 16),
    ("national uranium share over 30 ppb (%)", "SELECT coalesce(max(pct), 5) FROM national_param WHERE param = 'uranium' AND year = (SELECT map_year FROM param WHERE key = 'uranium')", 1, 15),
    ("median fluoride is plausible (mg/L)", "SELECT median(value) FROM result WHERE param = 'fluoride' AND value > 0", 0.2, 1.2),
    ("median nitrate is plausible (mg/L as NO3)", "SELECT median(value) FROM result WHERE param = 'nitrate' AND value > 0", 3, 40),
    # known places
    ("Nagaur RJ (110): fluoride over 1.5 in some wells", "SELECT n_over FROM district_param WHERE code = '110' AND param = 'fluoride' AND year = (SELECT map_year FROM param WHERE key = 'fluoride')", 1, INF),
    ("Nagaur RJ (110): tested for fluoride", "SELECT n_tested FROM district_param WHERE code = '110' AND param = 'fluoride' AND year = (SELECT map_year FROM param WHERE key = 'fluoride')", 10, INF),
    ("Punjab 2022 uranium (printed as all zeros) is treated as not analysed", "SELECT count(*) FROM classified WHERE state_code = '03' AND param = 'uranium' AND year = 2022", 0, 0),
    ("placeholder zeros found (2022 uranium in several states)", "SELECT count(*) FROM result WHERE kind = 'placeholder'", 1000, 8000),
    ("most districts have a fluoride result in the map year (%)", """SELECT 100.0 * count(*) / (SELECT count(*) FROM district WHERE has_page)
        FROM district_param WHERE param = 'fluoride' AND year = (SELECT map_year FROM param WHERE key = 'fluoride')""", 80, 100),
]

# Run only when the PIN code directory was built (it is optional: search only).
PIN_CHECKS = [
    ("post offices loaded", "SELECT count(*) FROM post_office", 140000, 180000),
    ("distinct PIN codes", "SELECT count(DISTINCT pin) FROM post_office", 18500, 20500),
    ("offices with a usable point (%)", "SELECT 100.0 * count(*) FILTER (lat IS NOT NULL) / count(*) FROM post_office", 75, 100),
    ("offices placed in a district (%)", "SELECT 100.0 * count(*) FILTER (district_code IS NOT NULL) / count(*) FROM office_district", 98, 100),
    ("offices placed by their printed district (%)", "SELECT 100.0 * count(*) FILTER (match = 'name') / count(*) FROM office_district", 80, 100),
    ("point and printed district agree where both exist (%)", """SELECT 100.0 * count(*) FILTER (point_code = name_code)
        / count(*) FROM office_district WHERE point_code IS NOT NULL AND name_code IS NOT NULL""", 85, 100),
    ("PIN codes that lead to a district (%)", """SELECT 100.0 * (SELECT count(DISTINCT pin) FROM pin_district)
        / count(DISTINCT pin) FROM post_office""", 98, 100),
    ("every target district has a page", "SELECT count(*) FROM pin_district WHERE code NOT IN (SELECT code FROM district WHERE has_page)", 0, 0),
    ("no PIN has more than the maximum targets", "SELECT max(n) FROM (SELECT count(*) n FROM pin_district GROUP BY pin)", 1, PIN_MAX_TARGETS),
    ("PIN codes leading to one district (%)", """SELECT 100.0 * count(*) FILTER (n = 1) / count(*)
        FROM (SELECT count(*) n FROM pin_district GROUP BY pin)""", 70, 100),
    # known places: first target
    ("341001 (Nagaur) -> Nagaur, Rajasthan", "SELECT count(*) FROM pin_district WHERE pin = '341001' AND rank = 1 AND code = '110'", 1, 1),
    ("110001 (Connaught Place) -> a Delhi district", "SELECT count(*) FROM pin_district p JOIN district d USING (code) WHERE pin = '110001' AND rank = 1 AND d.state_code = '07'", 1, 1),
    ("560001 (Bengaluru GPO) -> Bengaluru Urban", "SELECT count(*) FROM pin_district WHERE pin = '560001' AND rank = 1 AND name ILIKE '%bengaluru urban%'", 1, 1),
    ("700001 (Kolkata GPO) -> Kolkata", "SELECT count(*) FROM pin_district WHERE pin = '700001' AND rank = 1 AND name ILIKE '%kolkata%'", 1, 1),
    ("506333 (directory: Warangal Rural) -> Warangal, by alias", "SELECT count(*) FROM pin_district WHERE pin = '506333' AND rank = 1 AND code = '522'", 1, 1),
    ("742101 (Berhampore) -> Murshidabad", "SELECT count(*) FROM pin_district WHERE pin = '742101' AND rank = 1 AND name ILIKE '%murshidabad%'", 1, 1),
]


def check() -> bool:
    con = duckdb.connect(str(DB_IN), read_only=True)
    con.execute("LOAD spatial")
    ok = True
    has_pin = con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = 'pin_district'").fetchone()[0]
    if not has_pin:
        print("  skip PIN code checks: the directory was not built")
    for name, sql, lo, hi in CHECKS + (PIN_CHECKS if has_pin else []):
        try:
            v = con.execute(sql).fetchone()[0]
        except duckdb.Error as e:
            v, err = None, str(e).splitlines()[0]
        else:
            err = ""
        good = v is not None and lo <= v <= hi
        ok &= good
        shown = f"{v:,.2f}" if isinstance(v, float) else str(v)
        print(f"  {'ok  ' if good else 'FAIL'} {name}: {shown}  [{lo}, {hi}] {err}")
    con.close()
    return ok


# ---------------------------------------------------------------- export

SIMPLIFY = 0.006  # degrees; keeps districts.geojson small
STATES_SIMPLIFY = 0.01


def export() -> None:
    con = duckdb.connect(str(DB_IN), read_only=True)
    con.execute("LOAD spatial; SET geometry_always_xy = true")
    if OUT_IN.exists():
        shutil.rmtree(OUT_IN)
    OUT_IN.mkdir(parents=True)
    today = dt.date.today().isoformat()

    params = rows(con, "SELECT * FROM param ORDER BY ord")
    files = rows(con, "SELECT * FROM source_file ORDER BY year DESC")
    dp = defaultdict(list)
    for r in rows(con, "SELECT * FROM district_param ORDER BY code, ord, year DESC"):
        dp[r["code"]].append(r)
    state_pct = {(r["state_code"], r["param"], r["year"]): r for r in rows(con, "SELECT * FROM state_param")}
    national = {(r["param"], r["year"]): r for r in rows(con, "SELECT * FROM national_param")}
    wells = {r["code"]: r for r in rows(con, "SELECT * FROM district_wells")}
    placeholder = {(c, p): y for c, p, y in con.execute("""
        SELECT s.district_code, r.param, max(s.year) FROM result r JOIN sample s USING (sample_id)
        WHERE r.kind = 'placeholder' AND s.district_code IS NOT NULL GROUP BY ALL""").fetchall()}
    match = rows(con, """SELECT count(*) AS wells, count(*) FILTER (match = 'point') AS point,
                                count(*) FILTER (match = 'name') AS name,
                                count(*) FILTER (district_code IS NULL) AS unmatched,
                                count(*) FILTER (point_code IS NOT NULL AND name_code IS NOT NULL) AS both_known,
                                count(*) FILTER (point_code = name_code) AS agree
                         FROM sample""")[0]

    def lim(p):
        return {"acceptable": p["acceptable"], "permissible": p["permissible"]}

    # ---- districts.geojson ----------------------------------------------
    feats = []
    for r in rows(con, f"""
            SELECT code, name, state_code, state_name, has_page,
                   ST_AsGeoJSON(ST_SimplifyPreserveTopology(geom, {SIMPLIFY})) AS gj
            FROM district ORDER BY code"""):
        g = json.loads(r["gj"])
        g["coordinates"] = round_coords(g["coordinates"], 3)
        props = {"code": r["code"], "name": r["name"], "st": r["state_name"], "page": r["has_page"]}
        for p in params:
            cur = next((x for x in dp.get(r["code"], ()) if x["param"] == p["key"] and x["year"] == p["map_year"]), None)
            if cur:
                props[f"{p['key']}_pct"] = round(cur["pct"], 1)
                props[f"{p['key']}_n"] = cur["n_tested"]
                props[f"{p['key']}_over"] = cur["n_over"]
        feats.append({"type": "Feature", "geometry": g, "properties": clean(props)})
    write(OUT_IN / "districts.geojson", {"type": "FeatureCollection", "features": feats})

    st = []
    for code, name, gj in con.execute(f"""
            SELECT state_code, any_value(state_name),
                   ST_AsGeoJSON(ST_SimplifyPreserveTopology(ST_Union_Agg(geom), {STATES_SIMPLIFY}))
            FROM district GROUP BY state_code ORDER BY 1""").fetchall():
        g = json.loads(gj)
        g["coordinates"] = round_coords(g["coordinates"], 3)
        st.append({"type": "Feature", "geometry": g, "properties": {"code": code, "name": name}})
    write(OUT_IN / "states.geojson", {"type": "FeatureCollection", "features": st})

    # ---- one file per district ------------------------------------------
    districts = rows(con, "SELECT code, name, state_code, state_name FROM district WHERE has_page ORDER BY state_name, name")
    for d in districts:
        out_params = []
        for p in params:
            hist = [x for x in dp.get(d["code"], ()) if x["param"] == p["key"]]
            years = []
            for x in hist:
                s = state_pct.get((d["state_code"], p["key"], x["year"]))
                n = national.get((p["key"], x["year"]))
                years.append(clean({
                    "year": x["year"], "n_tested": x["n_tested"], "n_over": x["n_over"],
                    "n_over_acc": x["n_over_acc"] if p["permissible"] is not None else None,
                    "pct": round(x["pct"], 1), "max": x["max_value"], "n_nd": x["n_below_dl"],
                    "state_pct": round(s["pct"], 1) if s else None, "state_n": s["n_tested"] if s else None,
                    "india_pct": round(n["pct"], 1) if n else None}))
            out_params.append(clean({
                "key": p["key"], "name": p["name"], "unit": p["unit"], **lim(p), "ref": p["ref"],
                "map_year": p["map_year"], "years": years,
                "zeros_year": placeholder.get((d["code"], p["key"]))}))
        w = wells.get(d["code"], {})
        write(OUT_IN / "district" / f"{d['code']}.json", clean({
            "code": d["code"], "name": d["name"], "state": d["state_name"], "state_code": d["state_code"],
            "wells": w.get("wells"), "wells_year": w.get("year"), "params": out_params}))

    # ---- search, prerender, meta -----------------------------------------
    search = [{"id": d["code"], "name": d["name"], "kind": "district", "sub": d["state_name"]} for d in districts]
    for code, name in sorted({(d["state_code"], d["state_name"]) for d in districts}, key=lambda x: x[1]):
        search.append({"id": code, "name": name, "kind": "state", "sub": "State or union territory"})
    write(OUT_IN / "search.json", search)
    write(OUT_IN / "prerender.json", ["/in", *[f"/in/district/{d['code']}" for d in districts]])

    official = all(f["official"] for f in files if f["official"] is not None)
    cgwb_years = ", ".join(str(f["year"]) for f in files)
    sources = [
        {"name": f"Ground Water Quality Data ({cgwb_years})", "publisher": "Central Ground Water Board (CGWB), Ministry of Jal Shakti",
         "url": CGWB_PAGE, "licence": "CGWB website copyright policy (reproduction free of charge, with acknowledgement)",
         "licence_url": CGWB_POLICY,
         "attribution": "Source: Central Ground Water Board, Ministry of Jal Shakti, Government of India.",
         "retrieved": today,
         "files": [clean({"year": f["year"], "url": f["url"], "official_url": f["official"], "vintage": f["vintage"]})
                   for f in files]},
        {"name": "District Boundary", "publisher": "National Water Informatics Centre (NWIC); boundaries by Survey of India",
         "url": NWDP_BOUNDARY_PAGE, "licence": "NWDP copyright policy (reproduction free of charge, with acknowledgement)",
         "licence_url": NWDP_POLICY,
         "attribution": "District boundaries: Survey of India, via the National Water Data Portal (NWIC), Ministry of Jal Shakti.",
         "retrieved": today},
        {"name": "IS 10500:2012 Drinking Water — Specification (with Amendments 1–4)", "publisher": "Bureau of Indian Standards",
         "url": BIS_PAGE, "licence": "Limit values quoted as facts; the standard itself is not redistributed",
         "licence_url": BIS_PAGE, "retrieved": today},
    ]
    pin = _export_pincodes(con)
    if pin:
        sources.append(clean({
            "name": "All India Pincode Directory (postcode search only)",
            "publisher": "Department of Posts, Ministry of Communications",
            "url": PIN_CATALOG, "licence": "Government Open Data License – India (GODL-India)", "licence_url": GODL,
            "attribution": "Data has been published by the Department of Posts and sourced from the Open Government "
                           "Data (OGD) Platform India: All India Pincode Directory. Published under the Government "
                           f"Open Data License – India: {GODL}.",
            "retrieved": today, "file_url": pin.get("url"), "official_url": pin.get("official"),
            "vintage": pin.get("vintage")}))
    meta = {
        "country": CC, "name": "India", "built": today,
        "data_through": str(max(f["year"] for f in files)),
        "unit": "district", "units": "districts",
        "status_rule": (
            "There is no bottom line for India. The figures come from monitoring wells that the Central Ground "
            "Water Board samples about once a year to study aquifers; they are not taps, and no utility or "
            "household is tested. India also has no public, licensed register of what each water scheme "
            "supplies or of its test results, so a verdict like \u201cneeds attention\u201d or \u201cno concerns on record\u201d "
            "could not be tied to anyone\u2019s water. Each district page instead shows, substance by substance, how "
            "many wells were tested and how many were above the limit in India\u2019s drinking-water standard (IS 10500)."),
        "sources": sources,
        "limits": [{"key": p["key"], "name": p["name"], "unit": p["unit"], **lim(p), "ref": p["ref"],
                    "map_year": p["map_year"]} for p in params],
        "national": [clean({"param": r["param"], "year": r["year"], "n_tested": r["n_tested"], "n_over": r["n_over"],
                            "pct": round(r["pct"], 1), "districts_over": r["districts_over"]})
                     for r in sorted(national.values(), key=lambda r: (r["param"], -r["year"]))],
        "counts": {
            "districts": len(districts), "states": len({d["state_code"] for d in districts}),
            "wells": match["wells"], "matched_point": match["point"], "matched_name": match["name"],
            "unmatched": match["unmatched"],
            "match_pct": round(100 * (match["wells"] - match["unmatched"]) / match["wells"], 2),
            "point_name_agree_pct": round(100 * match["agree"] / match["both_known"], 1) if match["both_known"] else None,
        },
        "mirrored": not official,
    }
    write(OUT_IN / "meta.json", clean(meta))
    con.close()
    n = sum(1 for f in OUT_IN.rglob("*") if f.is_file())
    size = (OUT_IN / "districts.geojson").stat().st_size / 1e6
    print(f"  {OUT_IN}: {n:,} files; districts.geojson {size:.2f} MB; pre-render {len(districts) + 1} pages")


def _export_pincodes(con) -> dict | None:
    """postcodes.json (docs/INTERNATIONAL.md, "Postcode search"). Returns the source's fetch record."""
    if not con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = 'pin_district'").fetchone()[0]:
        return None
    codes: dict[str, list] = defaultdict(list)
    for r in rows(con, "SELECT pin, code, name, state_name, share FROM pin_district ORDER BY pin, rank"):
        codes[r["pin"]].append([f"/in/district/{r['code']}", r["name"], r["state_name"], r["share"]])
    out = {}
    for pin, ts in codes.items():
        if len(ts) == 1:
            out[pin] = [[h, n, st] for h, n, st, _ in ts]
        else:
            out[pin] = [[h, n, f"{st} · {round(100 * s)}% of its post offices"] for h, n, st, s in ts]
    write(OUT_IN / "postcodes.json", {
        "name": "PIN code", "pattern": "^[1-9]\\d{5}$", "example": "341001",
        "note": ("District figures come from groundwater monitoring wells: context for the area, not a test of "
                 "anyone's tap water. Districts are placed from the Department of Posts' post office list; "
                 "a PIN code that spans districts lists them by share of its post offices."),
        "codes": out})
    print(f"  postcodes.json: {len(out):,} PIN codes, {(OUT_IN / 'postcodes.json').stat().st_size / 1e6:.2f} MB")
    return {k[4:]: json.loads(v) for k, v in con.execute("SELECT key, value FROM meta WHERE key LIKE 'pin_%'").fetchall()}


# ---------------------------------------------------------------- main

def main(argv: list[str]) -> None:
    force = "--refresh" in argv
    steps = [a for a in argv if not a.startswith("-")] or ["fetch", "build", "check", "export"]
    for step in steps:
        print(f"\n== in: {step}", flush=True)
        if step == "fetch":
            fetch(force)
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

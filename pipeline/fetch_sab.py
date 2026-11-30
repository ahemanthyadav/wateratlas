"""Download EPA's Community Water System Service Area Boundaries.

Usage:  uv run python -m pipeline.fetch_sab [--force]

Source: EPA ORD "Water System Boundaries" ArcGIS feature service (~44.6k
community water systems). The service pages at 2000 features, so this walks it
by OBJECTID and writes one GeoJSON file per page into data/raw/sab/.
Geometry is generalised server-side to ~50 m, which is plenty for working out
which counties a system reaches.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
import urllib.parse
import urllib.request
import zipfile

from .config import RAW, SNAPSHOTS

OUT = RAW / "sab"
BASE = ("https://services.arcgis.com/cJ9YHowT8TU7DUyn/arcgis/rest/services/"
        "Water_System_Boundaries/FeatureServer/0/query")
FIELDS = ("OBJECTID,PWSID,PWS_Name,Population_Served_Count,Data_Provider_Type,"
          "Model_Method,Service_Area_Type,Verification_Status,Area_SqKM")
PAGE = 1000


def get(params: dict) -> dict:
    url = BASE + "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = json.load(r)
            if "error" in data:
                raise RuntimeError(data["error"])
            return data
        except Exception as e:  # noqa: BLE001 - retry anything transient
            print(f"    retry {attempt + 1}: {e}")
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"gave up on {url}")


def main(argv: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if "--force" in argv:
        for p in OUT.glob("page_*.geojson"):
            p.unlink()
    done = sorted(OUT.glob("page_*.geojson"))
    last = 0
    if done:  # resume after the highest OBJECTID already saved
        feats = json.loads(done[-1].read_text())["features"]
        last = max(f["properties"]["OBJECTID"] for f in feats)
    page = len(done)
    while True:
        data = get({
            "where": f"OBJECTID > {last}", "outFields": FIELDS,
            "orderByFields": "OBJECTID", "resultRecordCount": PAGE,
            "outSR": 4326, "maxAllowableOffset": 0.0005, "geometryPrecision": 5,
            "f": "geojson",
        })
        feats = data.get("features", [])
        if not feats:
            break
        (OUT / f"page_{page:04d}.geojson").write_text(json.dumps(data))
        last = max(f["properties"]["OBJECTID"] for f in feats)
        print(f"  page {page:3d}: {len(feats)} features (through OBJECTID {last})", flush=True)
        page += 1
    print(f"done: {page} pages in {OUT}", flush=True)
    archive()


def archive() -> None:
    """Keep the downloaded pages as one dated zip under data/snapshots/sab/."""
    pages = sorted(OUT.glob("page_*.geojson"))
    if not pages:
        return
    vintage = dt.date.fromtimestamp(max(p.stat().st_mtime for p in pages)).isoformat()
    dest = SNAPSHOTS / "sab" / vintage / "pages.zip"
    if dest.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for p in pages:
            z.write(p, p.name)
    dest.chmod(0o444)
    print(f"[snap] sab/{vintage}/pages.zip")


if __name__ == "__main__":
    main(sys.argv[1:])

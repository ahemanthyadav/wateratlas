"""Download every raw public source into data/raw/.

Usage:  uv run python -m pipeline.fetch [--force] [name ...]

Each source is a plain HTTPS download from a US government site. Nothing here
needs an API key. Files are skipped when already present unless --force.

Every download is also kept, unmodified, under data/snapshots/<source>/<date>/
(date = the server's Last-Modified). data/raw/ is only the working copy of the
latest version; the snapshots are the record of what each source said when.
"""
from __future__ import annotations

import datetime as dt
import email.utils
import json
import os
import shutil
import sys
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

from .config import RAW, SNAPSHOTS

UA = "Mozilla/5.0 (compatible; water-atlas-pipeline)"


@dataclass(frozen=True)
class Source:
    name: str
    url: str
    dest: str  # relative to data/raw
    unzip: bool = False
    about: str = ""


SOURCES = [
    Source(
        "sdwa",
        "https://echo.epa.gov/files/echodownloads/SDWA_latest_downloads.zip",
        "sdwa/SDWA_latest_downloads.zip",
        unzip=True,
        about="EPA SDWIS national extract (ECHO): water systems, counties served, "
        "facilities, violations, lead/copper samples. Refreshed quarterly.",
    ),
    Source(
        "ucmr5",
        "https://www.epa.gov/system/files/other-files/2023-08/ucmr5-occurrence-data.zip",
        "ucmr5/ucmr5-occurrence-data.zip",
        unzip=True,
        about="EPA UCMR 5 occurrence data: PFAS + lithium sampling, 2023-2025.",
    ),
    Source(
        "syr4_inorganics_a",
        "https://www.epa.gov/system/files/other-files/2024-03/_syr4_phasechem_1-111-trichloroethane-to-atrazine.zip",
        "syr4/syr4_phasechem_1-111-trichloroethane-to-atrazine.zip",
        unzip=True,
        about="EPA Six-Year Review 4: measured levels from routine compliance testing, 2012-2019.",
    ),
    Source(
        "syr4_inorganics_b",
        "https://www.epa.gov/system/files/other-files/2024-03/_syr4_phasechem_3-dalapon-to-hexachlorocyclopentadiene.zip",
        "syr4/syr4_phasechem_3-dalapon-to-hexachlorocyclopentadiene.zip",
        unzip=True,
        about="EPA Six-Year Review 4: measured levels from routine compliance testing, 2012-2019.",
    ),
    Source(
        "syr4_nitrate",
        "https://www.epa.gov/system/files/other-files/2024-03/_syr4_phasechem_4-hybrid-nitrate-to-nitrate.zip",
        "syr4/syr4_phasechem_4-hybrid-nitrate-to-nitrate.zip",
        unzip=True,
        about="EPA Six-Year Review 4: measured levels from routine compliance testing, 2012-2019.",
    ),
    Source(
        "syr4_rads",
        "https://www.epa.gov/system/files/other-files/2024-03/_syr4_rads.zip",
        "syr4/syr4_rads.zip",
        unzip=True,
        about="EPA Six-Year Review 4: measured levels from routine compliance testing, 2012-2019.",
    ),
    Source(
        "syr4_thms",
        "https://www.epa.gov/system/files/other-files/2024-03/syr4_thms.zip",
        "syr4/syr4_thms.zip",
        unzip=True,
        about="EPA Six-Year Review 4: measured levels from routine compliance testing, 2012-2019.",
    ),
    Source(
        "syr4_haas",
        "https://www.epa.gov/system/files/other-files/2024-03/syr4_haas.zip",
        "syr4/syr4_haas.zip",
        unzip=True,
        about="EPA Six-Year Review 4: measured levels from routine compliance testing, 2012-2019.",
    ),
    Source(
        "counties_20m",
        "https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_county_20m.zip",
        "census/cb_2023_us_county_20m.zip",
        unzip=True,
        about="Census cartographic county boundaries, 1:20m (national map layer).",
    ),
    Source(
        "ct_towns",
        "https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_09_cousub_500k.zip",
        "census/cb_2023_09_cousub_500k.zip",
        unzip=True,
        about="Connecticut towns -> planning regions (SDWIS still uses the old CT counties).",
    ),
    Source(
        "population",
        "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv",
        "census/co-est2024-alldata.csv",
        about="Census county population estimates, vintage 2024.",
    ),
    Source(
        "zcta",
        "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_zcta_national.zip",
        "census/2024_Gaz_zcta_national.zip",
        unzip=True,
        about="Census Gazetteer: ZIP Code Tabulation Areas with an interior point, for ZIP search.",
    ),
    Source(
        "usgs_wateruse",
        "https://www.sciencebase.gov/catalog/file/get/5af3311be4b0da30c1b245d8?name=usco2015v2.0.csv",
        "usgs/usco2015v2.0.csv",
        about="USGS estimated use of water by county, 2015 (public supply vs "
        "self-supplied, groundwater vs surface water).",
    ),
]


def snapshot(name: str, file: Path, vintage: str) -> None:
    """Keep an immutable copy of a downloaded file. Hard link, so no extra disk."""
    dest = SNAPSHOTS / name / vintage / file.name
    if dest.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(file, dest)
    except OSError:  # different filesystem
        shutil.copy2(file, dest)
    dest.chmod(0o444)
    print(f"[snap] {name}/{vintage}/{file.name}")


def fetch(src: Source, force: bool = False) -> None:
    dest = RAW / src.dest
    meta_path = dest.with_suffix(dest.suffix + ".meta.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not force:
        print(f"[skip] {src.name}: {dest.relative_to(RAW)} already present")
    else:
        print(f"[get ] {src.name}: {src.url}")
        tmp = dest.with_suffix(dest.suffix + ".part")
        req = urllib.request.Request(src.url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
            modified = r.headers.get("Last-Modified")
            while chunk := r.read(1 << 20):
                f.write(chunk)
        # Replace (new inode) rather than overwrite, so an earlier snapshot's
        # hard link keeps the old bytes.
        tmp.replace(dest)
        when = email.utils.parsedate_to_datetime(modified).date() if modified else dt.date.today()
        meta_path.write_text(json.dumps({"url": src.url, "vintage": when.isoformat(),
                                         "fetched": dt.date.today().isoformat()}))
    if meta_path.exists():
        vintage = json.loads(meta_path.read_text())["vintage"]
    else:  # downloaded before snapshots existed: fall back to the file's date
        vintage = dt.date.fromtimestamp(dest.stat().st_mtime).isoformat()
        meta_path.write_text(json.dumps({"url": src.url, "vintage": vintage, "fetched": vintage}))
    snapshot(src.name, dest, vintage)
    if src.unzip:
        with zipfile.ZipFile(dest) as z:
            for info in z.infolist():
                # Refuse path traversal; only extract into the source's own folder.
                target = (dest.parent / info.filename).resolve()
                if dest.parent.resolve() not in target.parents:
                    raise RuntimeError(f"unsafe path in {dest.name}: {info.filename}")
                if not target.exists() or force or target.stat().st_size != info.file_size:
                    z.extract(info, dest.parent)


def main(argv: list[str]) -> None:
    force = "--force" in argv
    names = [a for a in argv if not a.startswith("-")]
    for src in SOURCES:
        if not names or src.name in names:
            fetch(src, force)


if __name__ == "__main__":
    main(sys.argv[1:])

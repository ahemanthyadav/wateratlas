"""Paths and thresholds shared by every pipeline step."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"              # working copy of the latest download of each source
SNAPSHOTS = ROOT / "data" / "snapshots"  # immutable, dated copies of every download
HISTORY = ROOT / "data" / "history"      # compact per-build state, used for change records
DB = ROOT / "data" / "water.duckdb"
SQL = Path(__file__).resolve().parent / "sql"
OUT = ROOT / "site" / "static" / "v1"    # the published data files ("the API")

LEAD_ACTION_LEVEL = 0.015   # mg/L, 90th-percentile tap sample
PFOA_PFOS_LIMIT = 0.004     # ug/L (= 4 ng/L), EPA 2024 limit

"""Run the whole pipeline:  uv run python -m pipeline  [--refresh]

--refresh re-downloads every source (otherwise existing raw files are reused).
Stops before export if a data check fails, so a bad build is never published.
"""
import sys

from . import build_db, check, export, fetch, fetch_sab, summarize

refresh = ["--force"] if "--refresh" in sys.argv else []
steps = [
    ("fetch", lambda: fetch.main(refresh)),
    ("fetch service areas", lambda: fetch_sab.main(refresh)),
    ("build database", build_db.build),
    ("summarize", summarize.summarize),
    ("check", check.check),
    ("export", export.export),
]
for name, fn in steps:
    print(f"\n== {name}", flush=True)
    if fn() is False:
        sys.exit(f"\n{name} failed; nothing was exported.")

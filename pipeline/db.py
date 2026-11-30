"""Small helpers for running the SQL files in pipeline/sql/."""
from __future__ import annotations

import time
from string import Template

import duckdb

from .config import DB, SQL


def connect(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(str(DB), read_only=read_only)
    con.execute("INSTALL spatial; LOAD spatial;")
    return con


def run(con: duckdb.DuckDBPyConnection, name: str, **params) -> None:
    """Run pipeline/sql/<name>.sql. `${key}` placeholders are filled from params.

    Placeholders are for file paths, dates and thresholds the pipeline itself
    supplies - never for outside input.
    """
    text = Template((SQL / f"{name}.sql").read_text()).substitute(
        {k: str(v) for k, v in params.items()})
    t = time.time()
    con.execute(text)
    print(f"  {name:<34} {time.time() - t:6.1f}s")


def rows(con, sql: str) -> list[dict]:
    cur = con.execute(sql)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]

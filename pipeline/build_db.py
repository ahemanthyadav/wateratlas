"""Build data/water.duckdb from the raw downloads.

Usage:  uv run python -m pipeline.build_db

The database is rebuilt from scratch every run (raw files are the source of
truth). The SQL lives in pipeline/sql/build/, run in the order listed here.
"""
from __future__ import annotations

import time

from .config import DB, RAW
from .db import connect, run

# 50 states + DC + Puerto Rico. Other territories have no county shapes.
STATE_FIPS = {
    "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA", "08": "CO", "09": "CT",
    "10": "DE", "11": "DC", "12": "FL", "13": "GA", "15": "HI", "16": "ID", "17": "IL",
    "18": "IN", "19": "IA", "20": "KS", "21": "KY", "22": "LA", "23": "ME", "24": "MD",
    "25": "MA", "26": "MI", "27": "MN", "28": "MS", "29": "MO", "30": "MT", "31": "NE",
    "32": "NV", "33": "NH", "34": "NJ", "35": "NM", "36": "NY", "37": "NC", "38": "ND",
    "39": "OH", "40": "OK", "41": "OR", "42": "PA", "44": "RI", "45": "SC", "46": "SD",
    "47": "TN", "48": "TX", "49": "UT", "50": "VT", "51": "VA", "53": "WA", "54": "WV",
    "55": "WI", "56": "WY", "72": "PR",
}


def load_service_area_pages(con) -> None:
    """ST_Read takes one file at a time, so the pages are appended in a loop."""
    pages = sorted((RAW / "sab").glob("page_*.geojson"))
    if not pages:
        raise SystemExit("no service-area files: run `python -m pipeline.fetch_sab` first")
    con.execute("""CREATE TEMP TABLE sab_raw (pwsid VARCHAR, name VARCHAR, provider_type VARCHAR,
                   method VARCHAR, verification VARCHAR, geom GEOMETRY)""")
    t = time.time()
    for page in pages:
        con.execute(f"""
            INSERT INTO sab_raw
            SELECT PWSID, PWS_Name, Data_Provider_Type, Model_Method, Verification_Status, geom
            FROM ST_Read('{page}') WHERE PWSID IS NOT NULL AND geom IS NOT NULL""")
    print(f"  {'(service-area pages)':<34} {time.time() - t:6.1f}s")


def build() -> None:
    for p in (DB, DB.with_suffix(".duckdb.wal")):
        p.unlink(missing_ok=True)
    con = connect()
    con.execute("SET preserve_insertion_order = false")
    con.execute("CREATE TABLE state (state_fips VARCHAR PRIMARY KEY, state VARCHAR)")
    con.executemany("INSERT INTO state VALUES (?, ?)", list(STATE_FIPS.items()))

    for name in ("01_reference", "02_water_system", "03_sdwis_county"):
        run(con, f"build/{name}", raw=RAW)
    load_service_area_pages(con)
    for name in ("04_service_area", "05_facility", "06_violation", "07_samples", "08_usgs",
                 "09_measured_levels", "10_zcta"):
        run(con, f"build/{name}", raw=RAW)

    print()
    for (t,) in con.execute("""SELECT table_name FROM information_schema.tables
                               WHERE table_schema = 'main' ORDER BY 1""").fetchall():
        n = con.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
        print(f"  {t:<24} {n:>12,}")
    con.close()
    print(f"\n{DB}  {DB.stat().st_size / 1e6:,.0f} MB")


if __name__ == "__main__":
    build()

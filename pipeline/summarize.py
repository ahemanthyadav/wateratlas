"""Derive the summary tables inside data/water.duckdb.

Usage:  uv run python -m pipeline.summarize

Creates meta, system_summary, county_summary, peer_group and change. Every
number shown on the site comes from these tables; the definitions are the
comments at the top of each file in pipeline/sql/summarize/.

Also saves a compact copy of this build's state under data/history/<quarter>/
so the next quarter's build can say what changed.
"""
from __future__ import annotations

import datetime as dt
import json

from .config import HISTORY, LEAD_ACTION_LEVEL, PFOA_PFOS_LIMIT
from .db import connect, run


def quarter_end(q: str) -> dt.date:
    y, n = int(q[:4]), int(q[-1])
    return dt.date(y + (n == 4), (n * 3) % 12 + 1, 1) - dt.timedelta(days=1)


def previous_quarter(q: str) -> str:
    y, n = int(q[:4]), int(q[-1])
    return f"{y - 1}Q4" if n == 1 else f"{y}Q{n - 1}"


def summarize() -> None:
    con = connect()
    quarter = con.execute("SELECT max(sdwis_quarter) FROM water_system").fetchone()[0]
    asof = quarter_end(quarter)
    since = asof.replace(year=asof.year - 5) + dt.timedelta(days=1)
    prev_end = quarter_end(previous_quarter(quarter))
    ucmr_to = con.execute("SELECT max(collection_date) FROM ucmr5_result").fetchone()[0]

    # The most recent earlier build, if any.
    earlier = sorted(p.name for p in HISTORY.glob("*Q*") if p.name < quarter
                     and (p / "system_state.parquet").exists())
    prev = earlier[-1] if earlier else None

    con.execute("CREATE OR REPLACE TABLE meta (key VARCHAR, value VARCHAR)")
    con.executemany("INSERT INTO meta VALUES (?, ?)", [
        ("built", dt.date.today().isoformat()),
        ("sdwis_quarter", quarter), ("sdwis_asof", asof.isoformat()),
        ("recent_since", since.isoformat()),
        ("changes_since", prev_end.isoformat()),
        ("compared_with", prev or ""),
        ("ucmr5_through", str(ucmr_to)),
        ("lead_action_level_mg_l", str(LEAD_ACTION_LEVEL)),
        ("pfoa_pfos_limit_ug_l", str(PFOA_PFOS_LIMIT)),
    ])

    params = dict(since=since, asof=asof, lead_al=LEAD_ACTION_LEVEL, pfas_limit=PFOA_PFOS_LIMIT)
    run(con, "summarize/system_summary", **params)
    run(con, "summarize/county_summary")
    run(con, "summarize/peer_group")

    state_cols = "pwsid, hb5_n, mcl5_n, open_hb_n, lead_over, pfas_over, status"
    if prev:
        con.execute(f"""CREATE OR REPLACE TEMP TABLE prev_state AS
                        SELECT * FROM read_parquet('{HISTORY / prev / 'system_state.parquet'}')""")
    else:
        con.execute(f"CREATE OR REPLACE TEMP TABLE prev_state AS SELECT {state_cols} FROM system_summary LIMIT 0")
    run(con, "summarize/change", asof=asof, prev_quarter_end=prev_end)

    # Save this build's state for the next comparison.
    out = HISTORY / quarter
    out.mkdir(parents=True, exist_ok=True)
    con.execute(f"COPY (SELECT {state_cols} FROM system_summary) TO '{out / 'system_state.parquet'}' (FORMAT PARQUET)")
    con.execute(f"COPY county_summary TO '{out / 'county_summary.parquet'}' (FORMAT PARQUET)")
    totals = totals_of(con)
    (out / "totals.json").write_text(json.dumps(totals, indent=1))

    for t in ("system_summary", "county_summary", "peer_group", "change"):
        print(f"  {t:<16} {con.execute(f'SELECT count(*) FROM {t}').fetchone()[0]:>9,}")
    print("  totals:", totals)
    con.close()


def totals_of(con) -> dict:
    """Headline numbers; check.py compares them with the previous build."""
    cur = con.execute("""
        SELECT (SELECT count(*) FROM water_system WHERE is_active) AS systems,
               count(*) AS cws, sum(w.population_served) AS cws_pop,
               count(*) FILTER (s.status = 'act') AS cws_act,
               count(*) FILTER (s.status = 'watch') AS cws_watch,
               count(*) FILTER (s.mcl5_n > 0) AS cws_mcl5,
               count(*) FILTER (s.hb5_n > 0) AS cws_hb5,
               count(*) FILTER (s.lead_over) AS cws_lead_over,
               count(*) FILTER (s.pfas_tested) AS cws_pfas_tested,
               count(*) FILTER (s.pfas_over) AS cws_pfas_over
        FROM water_system w JOIN system_summary s USING (pwsid) WHERE w.type = 'CWS'""")
    return dict(zip([c[0] for c in cur.description], cur.fetchone()))


if __name__ == "__main__":
    summarize()

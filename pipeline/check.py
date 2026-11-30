"""Data tests. Run after summarize; a failure stops the pipeline before export.

Usage:  uv run python -m pipeline.check

Each check is a SQL query returning one value plus the range it must fall in.
They guard the things that have gone wrong before (county matching, duplicated
keys, population splits) and compare headline totals with the previous build.
"""
from __future__ import annotations

import json
import sys

from .config import HISTORY
from .db import connect
from .summarize import totals_of

INF = float("inf")

# (name, sql returning a single number, min, max)
CHECKS = [
    # keys
    ("water_system.pwsid is unique", "SELECT count(*) - count(DISTINCT pwsid) FROM water_system", 0, 0),
    ("county.fips is unique", "SELECT count(*) - count(DISTINCT fips) FROM county", 0, 0),
    ("violation key is unique", "SELECT count(*) FROM (SELECT 1 FROM violation GROUP BY pwsid, violation_id HAVING count(*) > 1)", 0, 0),
    ("system_county key is unique", "SELECT count(*) FROM (SELECT 1 FROM system_county GROUP BY pwsid, fips HAVING count(*) > 1)", 0, 0),
    ("system_summary covers active systems", "SELECT (SELECT count(*) FROM water_system WHERE is_active) - (SELECT count(*) FROM system_summary)", 0, 0),
    # shape of the data
    ("counties loaded", "SELECT count(*) FROM county", 3200, 3250),
    ("active community systems", "SELECT count(*) FROM water_system WHERE is_active AND type = 'CWS'", 45000, 56000),
    ("people on community systems (millions)", "SELECT sum(population_served) / 1e6 FROM water_system WHERE is_active AND type = 'CWS'", 290, 370),
    ("service-area polygons", "SELECT count(*) FROM service_area", 40000, INF),
    ("violations loaded (millions)", "SELECT count(*) / 1e6 FROM violation", 5, INF),
    ("ZIP areas (ZCTAs) with a point", "SELECT count(*) FROM zcta WHERE lat BETWEEN -15 AND 72 AND lon BETWEEN -180 AND 146", 33000, 34500),
    ("ZIP 48502 (Flint, MI) is placed in Michigan", "SELECT count(*) FROM zcta WHERE zip = '48502' AND lat BETWEEN 41 AND 48 AND lon BETWEEN -91 AND -82", 1, 1),
    ("PFAS results loaded (millions)", "SELECT count(*) / 1e6 FROM ucmr5_result", 1.5, INF),
    ("systems with a known state (%)", "SELECT 100.0 * count(state) / count(*) FROM water_system WHERE is_active", 99, 100),
    # county matching
    ("active CWS matched to a county (%)", """SELECT 100.0 * count(*) FILTER (n_counties > 0) / count(*)
        FROM system_summary JOIN water_system USING (pwsid) WHERE type = 'CWS'""", 98.5, 100),
    ("pop_share sums to 1 per system", "SELECT count(*) FROM (SELECT 1 FROM system_county GROUP BY pwsid HAVING abs(sum(pop_share) - 1) > 1e-6)", 0, 0),
    ("counties with no community system", "SELECT count(*) FROM county_summary WHERE n_cws = 0", 0, 15),
    ("county-allocated population matches (%)", """SELECT 100.0 * (SELECT sum(cws_pop) FROM county_summary) /
        (SELECT sum(population_served) FROM water_system WHERE is_active AND type = 'CWS')""", 98, 100.01),
    # known places (each one broke at some point during development)
    ("Genesee MI has its systems", "SELECT n_cws FROM county_summary WHERE fips = '26049'", 30, 80),
    ("New York County is served by NYC", "SELECT count(*) FROM system_county WHERE fips = '36061' AND pwsid = 'NY7003493'", 1, 1),
    ("Virginia Beach (independent city) matched", "SELECT n_cws FROM county_summary WHERE fips = '51810'", 1, 50),
    ("Fairfax city (inside a larger utility) matched", "SELECT n_cws FROM county_summary WHERE fips = '51600'", 1, 20),
    ("Connecticut planning regions all matched", "SELECT count(*) FROM county_summary WHERE state = 'CT' AND n_cws >= 3", 9, 9),
    ("Oglala Lakota SD (renamed county) matched", "SELECT n_cws FROM county_summary WHERE fips = '46102'", 1, 100),
    # definitions
    ("limit exceedances are a subset of health-based", "SELECT count(*) FROM system_summary WHERE mcl5_n > hb5_n", 0, 0),
    ("health-based is a subset of all violations", "SELECT count(*) FROM system_summary WHERE hb5_n > viol5_n", 0, 0),
    ("no lead result dated after the extract", "SELECT count(*) FROM system_summary WHERE pb90_date > (SELECT value::DATE FROM meta WHERE key = 'sdwis_asof')", 0, 0),
    ("measured levels loaded for most community systems (%)", """SELECT 100.0 * count(DISTINCT m.pwsid) / (SELECT count(*) FROM water_system WHERE is_active AND type = 'CWS')
        FROM measured_level m JOIN water_system w USING (pwsid) WHERE w.is_active AND w.type = 'CWS'""", 70, 100),
    ("measured levels are non-negative and dated 2012-2019", "SELECT count(*) FROM measured_level WHERE avg_value < 0 OR year NOT BETWEEN 2012 AND 2019", 0, 0),
    ("median measured arsenic is plausible (ppb)", "SELECT median(avg_value) FROM measured_level WHERE analyte = 'arsenic' AND avg_value > 0", 0.5, 10),
    ("median measured nitrate is plausible (mg/L)", "SELECT median(avg_value) FROM measured_level WHERE analyte = 'nitrate' AND avg_value > 0", 0.2, 5),
    ("status is one of act / watch / ok", "SELECT count(*) FROM system_summary WHERE status NOT IN ('act', 'watch', 'ok') OR status IS NULL", 0, 0),
    ("every open health-based violation is status act", "SELECT count(*) FROM system_summary WHERE open_hb_n > 0 AND status <> 'act'", 0, 0),
    ("community systems needing attention (%)", """SELECT 100.0 * count(*) FILTER (s.status = 'act') / count(*)
        FROM system_summary s JOIN water_system w USING (pwsid) WHERE w.type = 'CWS'""", 0.5, 15),
    ("pfas_over implies tested", "SELECT count(*) FROM system_summary WHERE pfas_over AND NOT pfas_tested", 0, 0),
    ("percentages within 0-100", """SELECT count(*) FROM county_summary WHERE NOT (
        coalesce(mcl5_pop_pct, 0) BETWEEN 0 AND 100.05 AND coalesce(hb5_pop_pct, 0) BETWEEN 0 AND 100.05
        AND coalesce(surface_pct, 0) BETWEEN 0 AND 100.05 AND coalesce(pfas_over_pop_pct, 0) BETWEEN 0 AND 100.05)""", 0, 0),
    ("peer groups: five national size classes", "SELECT count(*) FROM peer_group WHERE state = 'US'", 5, 5),
]

DRIFT = 0.15  # headline totals may move this much between consecutive builds


def check() -> bool:
    con = connect(read_only=True)
    failed = 0
    for name, sql, lo, hi in CHECKS:
        v = con.execute(sql).fetchone()[0]
        ok = v is not None and lo <= v <= hi
        failed += not ok
        shown = f"{v:,.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else v
        print(f"  {'ok  ' if ok else 'FAIL'} {name}: {shown}" + ("" if ok else f"  (expected {lo}..{hi})"))

    quarter = con.execute("SELECT value FROM meta WHERE key = 'sdwis_quarter'").fetchone()[0]
    earlier = sorted(p.name for p in HISTORY.glob("*Q*") if p.name < quarter and (p / "totals.json").exists())
    if earlier:
        before = json.loads((HISTORY / earlier[-1] / "totals.json").read_text())
        for k, now in totals_of(con).items():
            was = before.get(k)
            if not was:
                continue
            ok = abs(now - was) / was <= DRIFT
            failed += not ok
            print(f"  {'ok  ' if ok else 'FAIL'} {k} vs {earlier[-1]}: {was:,} -> {now:,}")
    else:
        print("  (no earlier build to compare totals with)")
    con.close()
    print(f"\n  {len(CHECKS) - failed if failed <= len(CHECKS) else 0} passed, {failed} failed" if failed else f"\n  all checks passed")
    return failed == 0


if __name__ == "__main__":
    sys.exit(0 if check() else 1)

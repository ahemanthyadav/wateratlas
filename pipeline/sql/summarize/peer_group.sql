-- Comparison context: how community systems of the same size class do, per
-- state and nationally (state = 'US'). A system is compared with its peers,
-- never ranked individually.
CREATE OR REPLACE TABLE peer_group AS
WITH s AS (
    SELECT ws.state, ws.pop_cat, ss.*
    FROM water_system ws JOIN system_summary ss USING (pwsid)
    WHERE ws.type = 'CWS' AND ws.pop_cat IS NOT NULL
)
SELECT coalesce(state, 'US') AS state, pop_cat,
       count(*) AS n,
       round(100.0 * count(*) FILTER (mcl5_n > 0) / count(*), 1) AS mcl5_pct,
       round(100.0 * count(*) FILTER (hb5_n > 0) / count(*), 1) AS hb5_pct,
       count(*) FILTER (pb90_latest IS NOT NULL) AS lead_tested,
       round(100.0 * count(*) FILTER (lead_over) / nullif(count(*) FILTER (pb90_latest IS NOT NULL), 0), 1) AS lead_over_pct,
       round(1000 * median(pb90_latest), 1) AS pb90_median_ppb,
       count(*) FILTER (pfas_tested) AS pfas_tested,
       round(100.0 * count(*) FILTER (pfas_over) / nullif(count(*) FILTER (pfas_tested), 0), 1) AS pfas_over_pct
FROM s
GROUP BY GROUPING SETS ((state, pop_cat), (pop_cat))
HAVING state IS NOT NULL OR grouping(state) = 1;

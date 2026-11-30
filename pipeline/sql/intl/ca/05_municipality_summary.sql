-- municipality_summary: one row per lower- or single-tier municipality in the
-- boundary file, with how many of the systems placed in it (system_muni) are at
-- each status.
--
-- A municipality has no bottom line of its own: its page lists the systems,
-- because the water differs by system. Counts cover current systems only (see
-- system_summary.current); n_old counts systems with no result in the latest
-- fiscal year.
--
-- Map colour (map_status), from the current RESIDENTIAL systems placed in the
-- municipality (municipal residential, and non-municipal year-round or seasonal
-- residential: the ones that supply homes):
--   the most serious status among them; 'unknown' when there are none.
-- n_res / n_res_act are published as the map's zones / zones_act, so the map
-- can show "only some need attention". Systems serving designated facilities
-- (camps, care homes, businesses) are listed on the page but do not colour the
-- map.

CREATE TABLE municipality_summary AS
WITH s AS (
    SELECT sm.munid,
           count(*) FILTER (ss.current) AS n_systems,
           count(*) FILTER (NOT ss.current) AS n_old,
           count(*) FILTER (ss.current AND ss.status = 'act') AS n_act,
           count(*) FILTER (ss.current AND ss.status = 'watch') AS n_watch,
           count(*) FILTER (ss.current AND ss.status = 'ok') AS n_ok,
           count(*) FILTER (ss.current AND ss.status = 'unknown') AS n_unknown,
           count(*) FILTER (ss.current AND ss.residential) AS n_res,
           count(*) FILTER (ss.current AND ss.residential AND ss.status = 'act') AS n_res_act,
           count(*) FILTER (ss.current AND ss.residential AND ss.status = 'watch') AS n_res_watch,
           count(*) FILTER (ss.current AND ss.residential AND ss.status = 'ok') AS n_res_ok,
           count(*) FILTER (ss.current AND ss.category IN ('LMRS', 'SMRS')) AS n_municipal,
           max(ss.last_sample) FILTER (ss.current) AS last_sample
    FROM system_muni sm JOIN system_summary ss ON ss.id = sm.dws
    GROUP BY 1
)
SELECT m.munid, m.name, m.official, m.upper_tier,
       CASE WHEN m.tier ILIKE 'Lower%' THEN 'lower' ELSE 'single' END AS tier,
       coalesce(s.n_systems, 0) AS n_systems, coalesce(s.n_old, 0) AS n_old,
       coalesce(s.n_act, 0) AS n_act, coalesce(s.n_watch, 0) AS n_watch, coalesce(s.n_ok, 0) AS n_ok,
       coalesce(s.n_unknown, 0) AS n_unknown,
       coalesce(s.n_res, 0) AS n_res, coalesce(s.n_res_act, 0) AS n_res_act, coalesce(s.n_municipal, 0) AS n_municipal,
       s.last_sample,
       CASE WHEN s.n_res_act > 0 THEN 'act' WHEN s.n_res_watch > 0 THEN 'watch'
            WHEN s.n_res_ok > 0 THEN 'ok' ELSE 'unknown' END AS map_status,
       CASE WHEN s.n_act > 0 THEN 'act' WHEN s.n_watch > 0 THEN 'watch'
            WHEN s.n_ok > 0 THEN 'ok' ELSE 'unknown' END AS worst
FROM municipality m LEFT JOIN s USING (munid);

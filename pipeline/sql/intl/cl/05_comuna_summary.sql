-- comuna_summary: one row per comuna with at least one SISS service area placed
-- in it (02_geo.sql). No status of its own: the page lists the services and
-- their bottom lines. For the map, worst = the most serious service status
-- (act > watch > ok > unknown); zones / zones_act count the services and those
-- that need attention. A service can be placed in several comunas (the Gran
-- Santiago system is in 28), so comuna counts do not add up to national totals.

CREATE TABLE comuna_summary AS
SELECT c.code, c.name, c.province, c.region, c.region_name,
       count(*) AS n_services,
       count(*) FILTER (s.status = 'act') AS n_act,
       count(*) FILTER (s.status = 'watch') AS n_watch,
       count(*) FILTER (s.status = 'ok') AS n_ok,
       count(*) FILTER (s.status = 'unknown') AS n_unknown,
       CASE WHEN count(*) FILTER (s.status = 'act') > 0 THEN 'act'
            WHEN count(*) FILTER (s.status = 'watch') > 0 THEN 'watch'
            WHEN count(*) FILTER (s.status = 'ok') > 0 THEN 'ok'
            ELSE 'unknown' END AS worst
FROM comuna c
JOIN (SELECT id, unnest(comunas) AS code, status FROM service_summary WHERE comunas IS NOT NULL) s USING (code)
GROUP BY ALL;

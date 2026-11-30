-- commune_summary: one row per commune that appears in the commune <-> zone
-- links, with how many of the zones serving it are at each status.
--
-- A commune is served by one or more zones (large towns by several, each
-- covering some quartiers). The commune itself has no bottom line: the page
-- lists its zones, because the water differs by zone. "worst" is only used to
-- order and colour the list, never shown as a verdict for the commune.
-- Counts cover current zones only (see zone_summary.current); n_old counts
-- zones that served the commune in an older list only.
--
-- Names and populations come from INSEE (populations légales, via
-- geo.api.gouv.fr). Former communes merged into another one get the name from
-- the links file, their parent's département, and no population.

CREATE TABLE commune_summary AS
WITH z AS (
    SELECT zc.insee AS code, any_value(zc.commune) AS link_name,
           count(*) FILTER (zs.current) AS n_zones,
           count(*) FILTER (NOT zs.current) AS n_old,
           count(*) FILTER (zs.current AND zs.status = 'act') AS n_act,
           count(*) FILTER (zs.current AND zs.status = 'watch') AS n_watch,
           count(*) FILTER (zs.current AND zs.status = 'ok') AS n_ok,
           count(*) FILTER (zs.current AND zs.status = 'unknown') AS n_unknown,
           max(zs.last_sample) FILTER (zs.current) AS last_sample
    FROM zone_commune zc JOIN zone_summary zs ON zs.id = zc.cdreseau
    GROUP BY 1
)
SELECT z.code,
       coalesce(cr.name, co.name, z.link_name) AS name,
       cr.pop,
       coalesce(cr.dept, co.dept) AS dept, d.name AS dept_name,
       coalesce(cr.region, co.region) AS region, rg.name AS region_name,
       cr.code IS NULL AS merged,
       z.n_zones, z.n_old, z.n_act, z.n_watch, z.n_ok, z.n_unknown, z.last_sample,
       CASE WHEN z.n_act > 0 THEN 'act' WHEN z.n_watch > 0 THEN 'watch'
            WHEN z.n_ok > 0 THEN 'ok' ELSE 'unknown' END AS worst
FROM z
LEFT JOIN commune_ref cr ON cr.code = z.code
LEFT JOIN commune_old co ON co.code = z.code AND cr.code IS NULL
LEFT JOIN departement d ON d.code = coalesce(cr.dept, co.dept)
LEFT JOIN region rg ON rg.code = coalesce(cr.region, co.region);

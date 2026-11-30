-- muni_summary: one row per municipality in IGN's list (INE code).
--
-- A municipality's networks are those whose results name it (network_muni).
-- Only current networks (sampled in the latest data year) are counted;
-- n_old counts networks seen only in the earlier year (probably renamed,
-- merged or closed). worst = the most serious status among the current
-- networks (act > watch > ok > unknown); 'unknown' also when the SINAC files
-- name no network in the municipality at all (n_networks = 0).

CREATE OR REPLACE TABLE muni_summary AS
WITH l AS (
    SELECT nm.code, s.*
    FROM network_muni nm JOIN network_summary s USING (id)
), c AS (
    SELECT code,
           count(*) FILTER (current) AS n_networks,
           count(*) FILTER (NOT current) AS n_old,
           count(*) FILTER (current AND status = 'act') AS n_act,
           count(*) FILTER (current AND status = 'watch') AS n_watch,
           count(*) FILTER (current AND status = 'ok') AS n_ok,
           count(*) FILTER (current AND status = 'unknown') AS n_unknown,
           max(last_sample) AS last_sample,
           sum(n_samples) AS n_samples
    FROM l GROUP BY 1
)
SELECT m.code, m.name, m.prov, p.name AS prov_name, m.ccaa_code, m.ccaa_name,
       coalesce(c.n_networks, 0) AS n_networks, coalesce(c.n_old, 0) AS n_old,
       coalesce(c.n_act, 0) AS n_act, coalesce(c.n_watch, 0) AS n_watch,
       coalesce(c.n_ok, 0) AS n_ok, coalesce(c.n_unknown, 0) AS n_unknown,
       c.last_sample, coalesce(c.n_samples, 0) AS n_samples,
       CASE WHEN c.n_act > 0 THEN 'act' WHEN c.n_watch > 0 THEN 'watch'
            WHEN c.n_ok > 0 THEN 'ok' ELSE 'unknown' END AS worst
FROM muni_ref m
LEFT JOIN c USING (code)
LEFT JOIN prov_ref p ON p.prov = m.prov;

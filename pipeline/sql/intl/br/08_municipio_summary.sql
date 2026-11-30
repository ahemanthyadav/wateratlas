-- municipio_summary: one row per IBGE município, with the systems that serve
-- it (sys_mun) counted by status. worst = the most serious status among them
-- (not a verdict on the município); NULL when no system is on record.
-- pop_served sums the register's estimates for the município; SISAGUA caps the
-- sum of SAA, SAC and individual supplies at the IBGE reference population.

CREATE TABLE municipio_summary AS
WITH s AS (
    SELECT sm.mun AS code, count(*) AS n_sys,
           count(*) FILTER (ss.tipo = 'SAA') AS n_saa, count(*) FILTER (ss.tipo = 'SAC') AS n_sac,
           count(*) FILTER (ss.status = 'act') AS n_act, count(*) FILTER (ss.status = 'watch') AS n_watch,
           count(*) FILTER (ss.status = 'ok') AS n_ok, count(*) FILTER (ss.status = 'unknown') AS n_unknown,
           sum(sm.pop) AS pop_served,
           sum(sm.pop) FILTER (ss.status = 'act') AS pop_act,
           max(ss.last_test) AS last_test
    FROM sys_mun sm JOIN system_summary ss ON ss.id = sm.code
    GROUP BY 1
)
SELECT mr.code, mr.name, mr.uf, mr.uf_name, mr.region, mr.pop,
       coalesce(s.n_sys, 0) AS n_sys, coalesce(s.n_saa, 0) AS n_saa, coalesce(s.n_sac, 0) AS n_sac,
       coalesce(s.n_act, 0) AS n_act, coalesce(s.n_watch, 0) AS n_watch,
       coalesce(s.n_ok, 0) AS n_ok, coalesce(s.n_unknown, 0) AS n_unknown,
       round(s.pop_served) AS pop_served, round(s.pop_act) AS pop_act, s.last_test,
       CASE WHEN s.n_act > 0 THEN 'act' WHEN s.n_watch > 0 THEN 'watch' WHEN s.n_ok > 0 THEN 'ok'
            WHEN s.n_sys > 0 THEN 'unknown' END AS worst
FROM municipio_ref mr LEFT JOIN s USING (code);

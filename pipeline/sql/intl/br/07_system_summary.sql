-- system_summary: one row per water system (SAA) or collective alternative
-- supply (SAC), identified by its SISAGUA code.
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Window: window_start (1 January of the latest full year) to data_through;
-- see 05_prepare.sql. Tests are the operator's own monitoring (controle) and
-- the health sector's surveillance samples (vigilância) together; intake
-- (raw water) and pre-disinfection samples are not used. Health-based
-- parameters and limits: see 06_results.sql (param.health).
--
--   act      n_open > 0: for at least one health-based parameter, a test on
--            the system's latest test date for that parameter, outside a
--            building, failed its legal limit (E. coli present in 100 mL, or
--            a result above the VMP). For the operators' monthly counts the
--            "test date" is the last day of the month, and a month fails when
--            any sample in it failed. In other words a failure not yet
--            followed by a passing test of the same parameter.
--            Disinfection by-products (trihalomethanes, haloacetic acids ...)
--            count only when their 12-month average is above the limit, as
--            the Portaria judges them (06_results.sql, dbp_avg); a single
--            result over the limit with a lower average is "watch".
--            A failure whose result is more than 100 times its limit ("odd",
--            06_results.sql) does not count here: such values are usually a
--            unit typed wrongly in the source (owner decision 2026-11-28).
--   watch    otherwise, if any of:
--            n_open_odd > 0   the latest test failed, but only with an "odd"
--                             result (possible unit error), shown as such;
--            n_over_lim > 0   a health-based limit failed outside a building
--                             in the window and a later test passed;
--            n_building > 0   a health-based limit failed in a sample from a
--                             tap or tank inside a building (it may come from
--                             the building's own pipes or storage);
--            n_coli_plant > 0 total coliform bacteria were found in treated
--                             water at the treatment outlet, where they must
--                             be absent, in the last 12 months (recent_start
--                             .. data_through).
--   ok       at least one health-based test in the window and none of the above.
--   unknown  no health-based test in the window (registered, but no E. coli,
--            fluoride or chemical result reported).
--
-- Other indicator failures (turbidity, free chlorine, colour, pH, total
-- coliforms in the network, aluminium, iron, manganese ...) do NOT set the
-- level; they are counted (n_ind_recent) and listed on the system page.
--
-- registered: the system is in SISAGUA's register of population served for
-- the latest full year or later. Systems with tests but no such entry keep a
-- page and a status, with a note.

CREATE TABLE system_summary AS
WITH ids AS (
    SELECT code FROM cadastro UNION SELECT code FROM test
), cad AS (
    SELECT code, any_value(tipo) AS tipo, max(year) AS reg_year,
           arg_max(name, pop) AS name, arg_max(inst, pop) AS inst, arg_max(inst_short, pop) AS inst_short,
           sum(pop) AS pop, count(*) AS n_mun, arg_max(mun6, pop) AS main_mun6,
           bool_or(filtration) AS filtration, bool_or(disinfection) AS disinfection,
           bool_or(surface) AS surface, bool_or(ground) AS ground
    FROM cadastro GROUP BY 1
), t AS (
    SELECT code, any_value(tipo) AS tipo, mode(mun6) AS mun6,
           count(DISTINCT sid) FILTER (NOT monthly) AS n_samples,
           count(DISTINCT sid) FILTER (NOT monthly AND src = 'vigilancia') AS n_vig,
           count(DISTINCT sid) FILTER (NOT monthly AND src = 'controle') AS n_ctl,
           count(DISTINCT date) FILTER (monthly) AS n_months,
           count(*) FILTER (health) AS n_health,
           min(date) AS first_test, max(date) AS last_test
    FROM test GROUP BY 1
), names AS (
    SELECT code, arg_max(sys_name, date) AS name, arg_max(inst, date) FILTER (inst IS NOT NULL) AS inst
    FROM result GROUP BY 1
), cm AS (
    SELECT code, arg_max(sys_name, make_date(year, month, 1)) AS name, arg_max(inst, make_date(year, month, 1)) AS inst
    FROM ctl_month GROUP BY 1
), f AS (
    SELECT code,
           count(DISTINCT param) FILTER (open AND NOT odd) AS n_open,
           count(DISTINCT param) FILTER (open AND odd) AS n_open_odd,
           count(*) FILTER (health AND point <> 'building' AND NOT param_open) AS n_over_lim,
           max(date) FILTER (health AND point <> 'building') AS last_over_lim,
           list(DISTINCT param ORDER BY param) FILTER (health AND point <> 'building' AND NOT param_open)[1:6] AS past_names,
           count(*) FILTER (health AND point = 'building') AS n_building,
           list(DISTINCT param ORDER BY param) FILTER (health AND point = 'building')[1:6] AS building_names,
           count(*) FILTER (param = 'Coliformes totais' AND point = 'plant'
                            AND date >= (SELECT recent_start FROM meta_window)) AS n_coli_plant,
           count(*) FILTER (NOT health AND date >= (SELECT recent_start FROM meta_window)) AS n_ind_recent,
           list(DISTINCT param ORDER BY param) FILTER (NOT health AND date >= (SELECT recent_start FROM meta_window))[1:8] AS ind_names,
           bool_or(odd) AS odd
    FROM failure GROUP BY 1
)
SELECT ids.code AS id,
       coalesce(cad.name, names.name, cm.name, ids.code) AS name,
       coalesce(cad.tipo, t.tipo) AS tipo,
       coalesce(cad.inst, cm.inst, names.inst) AS operator, cad.inst_short,
       mr.code AS mun, mr.name AS mun_name, mr.uf, mr.uf_name, mr.region,
       cad.pop, coalesce(cad.n_mun, 0) AS n_mun, cad.reg_year,
       cad.reg_year IS NOT NULL AS registered,
       cad.filtration, cad.disinfection, cad.surface, cad.ground,
       coalesce(t.n_samples, 0) AS n_samples, coalesce(t.n_vig, 0) AS n_vig, coalesce(t.n_ctl, 0) AS n_ctl,
       coalesce(t.n_months, 0) AS n_months, t.first_test, t.last_test,
       coalesce(f.n_open, 0) AS n_open, coalesce(f.n_open_odd, 0) AS n_open_odd,
       coalesce(f.n_over_lim, 0) AS n_over_lim, f.last_over_lim, f.past_names,
       coalesce(f.n_building, 0) AS n_building, f.building_names,
       coalesce(f.n_coli_plant, 0) AS n_coli_plant,
       coalesce(f.n_ind_recent, 0) AS n_ind_recent, f.ind_names,
       coalesce(f.odd, false) AS odd,
       CASE
         WHEN coalesce(t.n_health, 0) = 0 THEN 'unknown'
         WHEN coalesce(f.n_open, 0) > 0 THEN 'act'
         WHEN coalesce(f.n_open_odd, 0) + coalesce(f.n_over_lim, 0) + coalesce(f.n_building, 0) + coalesce(f.n_coli_plant, 0) > 0 THEN 'watch'
         ELSE 'ok'
       END AS status
FROM ids
LEFT JOIN cad USING (code) LEFT JOIN t USING (code) LEFT JOIN names USING (code)
LEFT JOIN cm USING (code) LEFT JOIN f USING (code)
LEFT JOIN municipio_ref mr ON mr.mun6 = coalesce(cad.main_mun6, t.mun6);

-- sys_mun: the municípios each system serves (register), plus those where it
-- was sampled when it has no register entry.
CREATE TABLE sys_mun AS
SELECT c.code, mr.code AS mun, c.pop FROM cadastro c JOIN municipio_ref mr ON mr.mun6 = c.mun6
UNION ALL
SELECT DISTINCT t.code, mr.code, NULL::DOUBLE FROM test t JOIN municipio_ref mr ON mr.mun6 = t.mun6
WHERE t.code NOT IN (SELECT code FROM cadastro);

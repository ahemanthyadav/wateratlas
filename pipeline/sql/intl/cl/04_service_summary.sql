-- service_summary: one row per SISS service area (company + localidad).
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Source: SISS's monthly verdict per service and NCh409/1 parameter (see
-- 03_result.sql). A "test" is a month in which the parameter carries a value
-- (the average of the company's own samples that month) or a failure.
-- Window: the 12 months ending with the latest SISS file (window_start ..
-- data_through, meta_window). Health-based = NCh409/1 Type I microbiological
-- (total coliforms) and Type II (chemicals "of importance for health":
-- arsenic, lead, nitrate, metals, solvents, pesticides, disinfection
-- by-products).
--
--   act      n_open > 0: for at least one health-based parameter, the latest
--            test in the window was judged "No Cumple" by SISS. In other
--            words a failure that has not yet been followed by a passing test
--            of the same parameter.
--   watch    otherwise, if any of:
--            n_past > 0   a health-based parameter failed in the window and a
--                         later test passed;
--            n_ind > 0    an indicator failed in the window: turbidity, free
--                         chlorine (Type V) or an organoleptic parameter
--                         (Type IV: colour, odour, taste, chloride, pH ...).
--   ok       tested in the window and none of the above.
--   unknown  no test of any parameter in the window (e.g. no water delivered).
--
-- "No Informado" (the company did not report a parameter) and pending
-- evaluations do not set the level; they are counted (n_not_reported) and
-- shown on the page.

CREATE TABLE param_window AS
WITH w AS (SELECT window_start, data_through FROM meta_window),
r AS (SELECT * FROM result WHERE month >= (SELECT window_start FROM w))
SELECT id, param, any_value(name) AS name, any_value(grp) AS grp, any_value(grp_order) AS grp_order,
       any_value(health) AS health, any_value(nch_type) AS nch_type,
       count(*) FILTER (measured) AS n_tests,
       count(*) FILTER (verdict = 'fail') AS n_fail,
       count(*) FILTER (verdict = 'not_reported') AS n_not_reported,
       count(*) FILTER (verdict = 'pending') AS n_pending,
       max(month) FILTER (measured) AS last_test,
       max(month) FILTER (verdict = 'fail') AS last_fail,
       arg_max(verdict, month) FILTER (measured) AS last_verdict,
       arg_max(value_raw, month) FILTER (measured) AS last_value_raw,
       arg_max(value, month) FILTER (measured) AS last_value,
       arg_max(unit, month) AS unit,
       arg_max(lim, month) AS lim
FROM r GROUP BY id, param;

ALTER TABLE param_window ADD COLUMN open BOOLEAN;
UPDATE param_window SET open = coalesce(health AND last_verdict = 'fail', false) WHERE true;

CREATE TABLE service_summary AS
WITH p AS (
    SELECT id,
           sum(n_tests) AS n_tests,
           count(*) FILTER (open) AS n_open,
           count(*) FILTER (health AND n_fail > 0 AND NOT open) AS n_past,
           count(*) FILTER (NOT health AND n_fail > 0) AS n_ind,
           sum(n_not_reported) AS n_not_reported,
           list(name ORDER BY grp_order, name) FILTER (open) AS open_names,
           list(name ORDER BY grp_order, name) FILTER (health AND n_fail > 0 AND NOT open) AS past_names,
           list(name ORDER BY grp_order, name) FILTER (NOT health AND n_fail > 0) AS ind_names,
           list(name ORDER BY grp_order, name) FILTER (n_not_reported > 0) AS not_reported_names,
           max(last_test) AS last_test,
           max(last_fail) AS last_fail
    FROM param_window GROUP BY id
), m AS (
    SELECT id,
           count(DISTINCT month) FILTER (measured AND month >= (SELECT window_start FROM meta_window)) AS months_tested,
           count(DISTINCT month) FILTER (verdict = 'no_service' AND month >= (SELECT window_start FROM meta_window)) AS months_no_service,
           count(*) FILTER (verdict = 'fail') AS n_fail_history,
           min(month) AS first_month
    FROM result GROUP BY id
), loc AS (
    SELECT sc.company, sc.service, list(sc.code ORDER BY c.name) AS comunas,
           any_value(sc.method) AS loc_method,
           list(DISTINCT c.region) AS regions
    FROM service_comuna sc JOIN comuna c USING (code) GROUP BY 1, 2
)
SELECT s.id, s.service AS name, s.company, s.company_short,
       loc.comunas, loc.loc_method,
       -- region: the comuna's; for services not placed, the company's only region if it has one
       coalesce(loc.regions[1], (SELECT any_value(region) FROM company_region cr WHERE cr.company = s.company
                                 GROUP BY cr.company HAVING count(*) = 1)) AS region,
       m.first_month, p.last_test, coalesce(m.months_tested, 0) AS months_tested,
       coalesce(m.months_no_service, 0) AS months_no_service,
       coalesce(p.n_tests, 0) AS n_tests,
       coalesce(p.n_open, 0) AS n_open, p.open_names,
       coalesce(p.n_past, 0) AS n_past, p.past_names,
       coalesce(p.n_ind, 0) AS n_ind, p.ind_names,
       p.last_fail, coalesce(m.n_fail_history, 0) AS n_fail_history,
       coalesce(p.n_not_reported, 0) AS n_not_reported, p.not_reported_names,
       CASE
         WHEN coalesce(p.n_tests, 0) = 0 THEN 'unknown'
         WHEN p.n_open > 0 THEN 'act'
         WHEN p.n_past + p.n_ind > 0 THEN 'watch'
         ELSE 'ok'
       END AS status
FROM service s
LEFT JOIN p USING (id) LEFT JOIN m USING (id)
LEFT JOIN loc ON loc.company = s.company AND loc.service = s.service;

-- service_card: one row per service x parameter group, for "What's in the water".
-- Group status follows the same rule restricted to the group: act (an open
-- health-based failure), watch (an earlier failure in the window, or any
-- failure of an indicator group), ok (tested, no failure), unknown (no test in
-- the window). The headline parameter is the open failure, else the latest
-- failure, else the parameter whose latest value is closest to its limit.
CREATE TABLE service_card AS
WITH ranked AS (
    SELECT *,
           try_cast(lim AS DOUBLE) AS lim_num,
           row_number() OVER (PARTITION BY id, grp ORDER BY
               open DESC, (n_fail > 0) DESC, last_fail DESC NULLS LAST,
               (last_value / nullif(try_cast(lim AS DOUBLE), 0)) DESC NULLS LAST,
               last_test DESC NULLS LAST, name) AS rn
    FROM param_window
), g AS (
    SELECT id, grp, min(grp_order) AS grp_order,
           count(*) AS n_params,
           count(*) FILTER (n_tests > 0) AS n_params_tested,
           sum(n_tests) AS n_tests,
           bool_or(open) AS any_open, bool_or(n_fail > 0) AS any_fail,
           list(name ORDER BY name) FILTER (n_fail > 0) AS fail_names
    FROM param_window GROUP BY id, grp
)
SELECT g.id, g.grp, g.grp_order, g.n_params, g.n_params_tested, g.n_tests, g.fail_names,
       CASE WHEN g.n_tests = 0 THEN 'unknown' WHEN g.any_open THEN 'act'
            WHEN g.any_fail THEN 'watch' ELSE 'ok' END AS status,
       r.name, r.last_value_raw AS value_raw, r.last_value AS value, r.unit, r.lim,
       r.last_test AS month, r.last_verdict AS verdict, r.n_fail
FROM g JOIN ranked r ON r.id = g.id AND r.grp = g.grp AND r.rn = 1;

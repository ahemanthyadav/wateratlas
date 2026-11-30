-- Exceedances per system, lead in household plumbing, and one card per
-- parameter group.
--
-- failure       every result in the window the ministry flagged as over its
--               standard (Exceedance = 'Y').
--   health      false for total coliform only (an indicator; see 01_prepare.sql).
--   plumbing    a lead sample from household or building plumbing. These are
--               judged as a set per year (plumbing_lead), not one by one.
--   open        health-based, not a plumbing sample, and on the system's latest
--               test date for that parameter (plumbing samples excluded): nothing
--               has passed since.
-- plumbing_lead per system: lead samples from plumbing in the window, and in the
--               latest fiscal year in which the system took any.
--   act         more than 1 in 10 of that year's plumbing samples were over the
--               standard (10 µg/L).
-- system_card   per system and group: latest headline value (not plumbing),
--               number of results, exceedances, state (act / watch / ok, same rule
--               as the system). No row = no result of that group in the window.

CREATE TABLE failure AS
SELECT r.dws, r.sample_date, r.fy, r.param, r.result_text, r.value_std, r.unit, r.lim, r.sample_type,
       r.location, r.health, r.plumbing, r.grp, false AS open
FROM result r WHERE r.over;

CREATE TEMP TABLE last_test AS
SELECT dws, param, max(sample_date) AS last_date
FROM result WHERE health AND NOT plumbing
GROUP BY 1, 2;

UPDATE failure f SET open = true
FROM last_test l
WHERE f.dws = l.dws AND f.param = l.param AND f.sample_date = l.last_date AND f.health AND NOT f.plumbing;

-- param_open: this parameter is currently over in this system (its earlier
-- exceedances are not "resolved").
CREATE OR REPLACE TABLE failure AS
SELECT *, bool_or(open) OVER (PARTITION BY dws, param) AS param_open FROM failure;

CREATE TABLE plumbing_lead AS
WITH y AS (
    SELECT dws, fy, count(*) AS n, count(*) FILTER (over) AS n_over, max(value_std) * 1000 AS max_ugl,
           max(sample_date) AS last_date
    FROM result WHERE plumbing GROUP BY 1, 2
), latest AS (
    SELECT * FROM y QUALIFY row_number() OVER (PARTITION BY dws ORDER BY fy DESC) = 1
), tot AS (
    SELECT dws, sum(n) AS n_window, sum(n_over) AS n_over_window FROM y GROUP BY 1
)
SELECT l.dws, l.fy, l.n, l.n_over, l.max_ugl, l.last_date, t.n_window, t.n_over_window,
       l.n_over * 10 > l.n AS act
FROM latest l JOIN tot t USING (dws);

CREATE TABLE system_card AS
WITH g AS (
    SELECT dws AS id, grp, count(*) AS n, count(DISTINCT param) AS n_params,
           arg_max(struct_pack(value := value_std, rq := result_text, unit := unit, lim := lim, date := sample_date,
                               name := param, over := over, stype := sample_type),
                   (sample_date, coalesce(value_std, -1)))
             FILTER (NOT plumbing AND param IN ('Lead', 'Escherichia Coli', 'Total coliform', 'NITRATE (as nitrogen)',
                                                'Arsenic', 'Trihalomethanes (total)')) AS h
    FROM result WHERE grp IS NOT NULL
    GROUP BY 1, 2
), f AS (
    SELECT dws AS id, grp, count(*) FILTER (NOT plumbing) AS n_over, max(sample_date) FILTER (NOT plumbing) AS last_over,
           bool_or(open) AS open,
           count(*) FILTER (sample_date >= (SELECT recent_start FROM meta_window)) AS n_over_recent,
           list(DISTINCT param ORDER BY param) FILTER (NOT plumbing)[1:6] AS over_names
    FROM failure GROUP BY 1, 2
)
SELECT g.id, g.grp,
       list_position(['lead', 'pfas', 'nitrate', 'arsenic', 'bacteria', 'coliform', 'byproducts', 'organics', 'other'], g.grp) AS grp_order,
       CASE WHEN g.grp = 'coliform' THEN CASE WHEN coalesce(f.n_over_recent, 0) > 0 THEN 'watch' ELSE 'ok' END
            WHEN coalesce(f.open, false) OR (g.grp = 'lead' AND coalesce(p.act, false)) THEN 'act'
            WHEN coalesce(f.n_over, 0) > 0 OR (g.grp = 'lead' AND coalesce(p.n_over_window, 0) > 0) THEN 'watch'
            ELSE 'ok' END AS state,
       g.n, g.n_params,
       g.h.name AS name, g.h.value AS value, g.h.rq AS rq, g.h.unit AS unit, g.h.lim AS lim,
       g.h.date AS date, g.h.over AS over,
       coalesce(f.n_over, 0) AS n_over, f.last_over, coalesce(f.n_over_recent, 0) AS n_over_recent, f.over_names,
       CASE WHEN g.grp = 'lead' THEN p.n END AS pl_n,
       CASE WHEN g.grp = 'lead' THEN p.n_over END AS pl_over,
       CASE WHEN g.grp = 'lead' THEN p.fy END AS pl_fy,
       CASE WHEN g.grp = 'lead' THEN p.max_ugl END AS pl_max
FROM g LEFT JOIN f USING (id, grp) LEFT JOIN plumbing_lead p ON p.dws = g.id AND g.grp = 'lead';

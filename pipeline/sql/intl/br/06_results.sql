-- Tests, failures, unresolved failures and one card per parameter group.
--
-- param      one row per parameter name: health-based or indicator, and the
--            card group.
--   health   true for the parameters with a health-based legal maximum in
--            Portaria GM/MS 888/2021: E. coli, fluoride and every parameter
--            in the groups Substâncias inorgânicas, Substâncias orgânicas,
--            Agrotóxicos (pesticides), Produtos secundários de desinfecção
--            (disinfection by-products) and the specific radionuclides.
--            Indicators (not health-based): total coliforms, turbidity, free
--            chlorine, colour, pH, the organoleptic group (aluminium, iron,
--            manganese, hardness ...) and the gross alpha / beta screening
--            values, which only trigger further analysis.
-- test       one row per sample-level result (n_tests = 1) or per monthly
--            operator count (monthly = true; n_tests samples analysed, n_over
--            outside the limit), in the window, for SAA and SAC.
--            Monthly counts are dated to the last day of their month.
--   over     present (E. coli / coliforms), above vmp or below vmin.
--   odd      a result more than 100 times its limit: often a unit error in
--            the source (mg/L entered as µg/L). Still counted; flagged on the page.
-- failure    every test with over = true.
--   open     health-based, not inside a building, and on the system's latest
--            test date for that parameter (outside buildings): nothing has
--            passed since. Disinfection by-products instead: the 12-month
--            average is above the limit (dbp_avg; Art. 40 of the Portaria),
--            and the failure is inside those 12 months.

DELETE FROM result WHERE date IS NULL OR date < (SELECT window_start FROM meta_window)
                         OR date > (SELECT data_through FROM meta_window);
DELETE FROM ctl_month WHERE make_date(year, month, 1) < (SELECT window_start FROM meta_window)
                         OR last_day(make_date(year, month, 1)) > (SELECT data_through FROM meta_window) + INTERVAL 31 DAY;

CREATE TABLE param AS
WITH p AS (
    SELECT param, mode(grp_src) AS grp_src FROM result GROUP BY 1
    UNION ALL SELECT DISTINCT param, 'Parâmetros básicos' FROM ctl_month WHERE param NOT IN (SELECT param FROM result)
)
SELECT param, grp_src,
       (param IN ('Escherichia coli', 'Fluoreto')
        OR grp_src ILIKE 'Subst%ncias Inorg%' OR grp_src ILIKE 'Subst%ncias Org%'
        OR grp_src ILIKE 'Agrot%' OR grp_src ILIKE 'Produtos secund%'
        OR (grp_src ILIKE 'Radioatividade%' AND param NOT ILIKE 'Atividade%total%')) AS health,
       CASE WHEN param ILIKE 'Chumbo%' THEN 'lead'
            WHEN param ILIKE 'Ars%nio%' THEN 'arsenic'
            WHEN param ILIKE 'Nitrato%' OR param ILIKE 'Nitrito%' THEN 'nitrate'
            WHEN param = 'Escherichia coli' THEN 'bacteria'
            WHEN param = 'Fluoreto' THEN 'fluoride'
            WHEN grp_src ILIKE 'Agrot%' THEN 'pesticides'
            WHEN grp_src ILIKE 'Produtos secund%' THEN 'byproducts'
       END AS grp
FROM p;
UPDATE param SET grp = 'other' WHERE health AND grp IS NULL;

CREATE TABLE test AS
SELECT r.code, r.tipo, r.mun6, r.src, r.sid, r.date, r.point, r.point_label, r.param, p.grp, p.health,
       r.rq, r.value, r.unit, r.vmp, r.vmin,
       coalesce(r.present, false) OR coalesce(r.value > r.vmp, false) OR coalesce(r.value < r.vmin, false) AS over,
       coalesce(r.value > 100 * r.vmp, false) AS odd,
       1 AS n_tests, false AS monthly
FROM result r JOIN param p USING (param)
WHERE r.present IS NOT NULL OR r.vmp IS NOT NULL OR r.vmin IS NOT NULL;

-- Monthly operator counts: one row per (system, month, point, parameter).
INSERT INTO test
WITH m AS (
    SELECT code, any_value(tipo) AS tipo, any_value(mun6) AS mun6, year, month, point,
           any_value(point_label) AS point_label, param,
           sum(valor) FILTER (campo ILIKE 'N%mero de amostras analisadas') AS n,
           sum(valor) FILTER (campo NOT ILIKE 'N%mero de amostras analisadas'
                              AND NOT (param = 'Cloro residual livre' AND campo LIKE '%< 0,2%' AND point = 'plant')) AS bad
    FROM ctl_month GROUP BY code, year, month, point, param
)
SELECT m.code, m.tipo, m.mun6, 'controle', NULL, last_day(make_date(year, month, 1)), point, point_label,
       m.param, p.grp, p.health,
       format('{} of {}', coalesce(bad, 0)::BIGINT, n::BIGINT), NULL,
       NULL, NULL, NULL,
       coalesce(bad, 0) > 0, false, n::INTEGER, true
FROM m JOIN param p USING (param)
WHERE n > 0;
UPDATE test SET date = (SELECT data_through FROM meta_window) WHERE date > (SELECT data_through FROM meta_window);

-- Latest test date per (system, parameter), outside buildings.
CREATE TEMP TABLE last_test AS
SELECT code, param, max(date) AS last_date FROM test WHERE point <> 'building' GROUP BY 1, 2;

-- Disinfection by-products are judged on the average of the last 12 months'
-- results (Portaria GM/MS 888/2021, Art. 40), per sampling point. The files
-- do not identify sampling points, so the average is taken over the system's
-- results outside buildings in the 12 months up to its latest test of that
-- parameter, non-detects counted as zero.
CREATE TABLE dbp_avg AS
SELECT t.code, t.param, avg(coalesce(t.value, 0)) AS avg12, max(t.vmp) AS vmp, count(*) AS n
FROM test t JOIN last_test l USING (code, param)
WHERE t.grp = 'byproducts' AND t.point <> 'building' AND NOT t.monthly
  AND t.date > l.last_date - INTERVAL 12 MONTH
GROUP BY 1, 2;

CREATE TABLE failure AS
SELECT t.*,
       CASE WHEN t.grp = 'byproducts'
            THEN t.point <> 'building' AND coalesce(d.avg12 > d.vmp, false) AND t.date > l.last_date - INTERVAL 12 MONTH
            ELSE t.health AND t.point <> 'building' AND t.date = l.last_date END AS open
FROM test t LEFT JOIN last_test l USING (code, param) LEFT JOIN dbp_avg d USING (code, param)
WHERE t.over;

CREATE TABLE failure2 AS
SELECT *, bool_or(open) OVER (PARTITION BY code, param) AS param_open FROM failure;
DROP TABLE failure;
ALTER TABLE failure2 RENAME TO failure;

CREATE TABLE open_failure AS SELECT * FROM failure WHERE open;

-- Cards: per system and health group. Building samples count (they are tests
-- of the system's water at a tap) but cannot make a card "act" on their own.
CREATE TABLE sys_card AS
WITH g AS (
    SELECT code, grp, sum(n_tests) AS n, count(*) FILTER (NOT monthly) AS n_samples,
           arg_max(struct_pack(name := param, rq := rq, value := value, unit := unit, vmp := vmp,
                               date := date, over := over, monthly := monthly, src := src, point := point),
                   (date, NOT monthly, over, coalesce(value, -1))) AS h
    FROM test WHERE health GROUP BY 1, 2
), f AS (
    SELECT code, grp, sum(CASE WHEN monthly THEN 1 ELSE n_tests END) AS n_over, max(date) AS last_over,
           bool_or(open) AS open, bool_or(open AND NOT odd) AS open_real, bool_or(point = 'building') AS in_building,
           bool_or(point <> 'building') AS outside, bool_or(odd) AS odd,
           list(DISTINCT param ORDER BY param)[1:6] AS over_names
    FROM failure WHERE health GROUP BY 1, 2
)
SELECT g.code, g.grp,
       list_position(['bacteria', 'lead', 'arsenic', 'nitrate', 'fluoride', 'pesticides', 'byproducts', 'other'], g.grp) AS grp_order,
       CASE WHEN f.open_real THEN 'act' WHEN f.n_over > 0 THEN 'watch' ELSE 'ok' END AS state,
       g.n, g.n_samples,
       g.h.name AS name, g.h.rq AS rq, g.h.value AS value, g.h.unit AS unit, g.h.vmp AS vmp,
       g.h.date AS date, g.h.over AS over, g.h.monthly AS monthly, g.h.src AS src, g.h.point AS point,
       coalesce(f.n_over, 0) AS n_over, f.last_over, f.over_names, f.odd,
       coalesce(f.in_building AND NOT f.outside, false) AS building_only,
       d.param AS avg_name, d.avg12, d.vmp AS avg_vmp
FROM g LEFT JOIN f USING (code, grp)
LEFT JOIN (SELECT code, 'byproducts' AS grp, arg_max(param, avg12 / vmp) AS param,
                  arg_max(avg12, avg12 / vmp) AS avg12, arg_max(vmp, avg12 / vmp) AS vmp
           FROM dbp_avg WHERE vmp > 0 GROUP BY 1) d USING (code, grp);

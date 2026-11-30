-- plant_param: one row per plant x parameter: latest result, highest result and
-- failures in the window, and the level the parameter contributes.
-- plant_summary: one row per treatment plant, with the bottom line (status).
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Results are the legally required tests at the treatment plant (정수장), i.e.
-- the water as it leaves the plant, not at anyone's tap. Each row of the K-water
-- file is one plant x month: one sample date and up to 60 parameters.
-- Window: the 12 calendar months ending with the latest month in the file
-- (window_start .. data_through in meta_window).
-- Pass/fail: 02_prepare.sql (result.over), against 별표 1 of the Korean
-- drinking-water quality rules; a result equal to the limit passes.
-- Health-based parameters: E. coli / faecal coliforms; lead, fluoride, arsenic,
-- selenium, mercury, cyanide, chromium, ammonia nitrogen, nitrate nitrogen,
-- cadmium, boron, bromate, uranium (groundwater-fed plants only); phenol, four
-- pesticides, DBCP and the eleven solvents / VOCs; residual chlorine and the
-- disinfection by-products (THMs, chloroform, BDCM, DBCM, chloral hydrate,
-- haloacetonitriles, haloacetic acids, formaldehyde).
-- Indicators: total coliforms, general bacteria and the aesthetic parameters
-- (hardness, permanganate consumption, odour, taste, copper, colour, detergents,
-- pH, zinc, chloride, dissolved solids, iron, manganese, turbidity, sulfate,
-- aluminium).
--
-- Parameter level:
--   act      health-based, and the latest result in the window failed (no
--            passing result since).
--   watch    health-based, failed earlier in the window and the latest result
--            passed; or an indicator that failed at least once in the window.
--   ok       tested in the window, never failed.
-- Plant status:
--   act      any parameter act
--   watch    otherwise any parameter watch
--   ok       otherwise at least one health-based result in the window
--   unknown  otherwise (no health-based result in the window)
-- A failed result is a test result, not a legal violation.

CREATE TABLE plant_param AS
WITH w AS (SELECT * FROM result WHERE date BETWEEN (SELECT window_start FROM meta_window)
                                               AND (SELECT data_through FROM meta_window)),
agg AS (
    SELECT plant, key, any_value(cls) AS cls, any_value(card) AS card, any_value(ord) AS ord,
           bool_or(lim_applies) AS lim_applies,
           count(*) AS n, count(*) FILTER (over) AS n_over,
           max(date) AS last_date,
           arg_max(value, date) AS last_value, arg_max(text, date) AS last_text, arg_max(over, date) AS last_over,
           max(value) AS max_value, arg_max(date, (value, date)) AS max_date,
           count(*) FILTER (value > 0) AS n_found,
           max(date) FILTER (over) AS last_over_date,
           arg_max(value, date) FILTER (over) AS last_over_value,
           arg_max(text, date) FILTER (over) AS last_over_text
    FROM w GROUP BY plant, key
)
SELECT *,
       CASE WHEN cls = 'health' AND last_over THEN 'act'
            WHEN n_over > 0 THEN 'watch'
            ELSE 'ok' END AS level
FROM agg;

CREATE TABLE plant_summary AS
WITH lv AS (
    SELECT pp.plant,
           list(p.en ORDER BY pp.ord) FILTER (pp.level = 'act') AS act_params,
           list(p.en ORDER BY pp.ord) FILTER (pp.level = 'watch' AND pp.cls = 'health') AS past_params,
           list(p.en ORDER BY pp.ord) FILTER (pp.level = 'watch' AND pp.cls = 'indicator') AS indicator_params,
           count(*) FILTER (pp.cls = 'health') AS n_health,
           count(*) AS n_params,
           max(pp.last_date) FILTER (pp.cls = 'health') AS last_health
    FROM plant_param pp JOIN param p USING (key)
    GROUP BY pp.plant
)
SELECT pl.*, a.en AS area_en, a.ko AS area_ko, a.province, a.province_ko,
       coalesce(lv.n_health, 0) AS n_health, coalesce(lv.n_params, 0) AS n_params, lv.last_health,
       lv.act_params, lv.past_params, lv.indicator_params,
       CASE WHEN len(lv.act_params) > 0 THEN 'act'
            WHEN len(lv.past_params) > 0 OR len(lv.indicator_params) > 0 THEN 'watch'
            WHEN lv.n_health > 0 THEN 'ok'
            ELSE 'unknown' END AS status
FROM plant pl
LEFT JOIN lv ON lv.plant = pl.id
LEFT JOIN area a ON a.id = pl.area;

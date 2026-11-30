-- finding: one row per waterworks x parameter (or parameter group), the latest
-- result GEUS publishes, with the level it contributes to the bottom line.
-- waterworks_summary: one row per waterworks, with the bottom line (status).
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Source of pass/fail: GEUS's own status per waterworks x parameter
-- (stof_status), which compares the waterworks' most recent drinking-water
-- sample of that parameter, and its earlier ones, with the limit:
--   over          "Aktuelt over kravværdi": latest sample over the limit
--   over_before   "Aktuelt fund - tidl. over kravværdi": latest sample found the
--                 substance below the limit; an earlier sample was over it
--   found / found_before / none: below the limit, or not found
-- The latest sample is the "current" one, so a failure that was followed by a
-- passing sample is never "over".
-- Window: window_start = extract date minus 5 years .. extract date (GEUS's
-- extract date, udtraeksdato, the day the data was read). recent_start = extract
-- date minus 12 months.
-- Health-based parameters (cls = 'health', see 02_prepare.sql): Bilag 1 a/1 b of
-- BEK 1272/2025: E. coli, nitrate, arsenic, nickel, fluoride, boron, chromium,
-- copper, uranium, zinc, benzene, the chlorinated solvents and vinyl chloride,
-- the pesticides atrazine and chloridazon, and three group results: pesticides
-- (any), chlorinated solvents (any), PFAS sum of 4 and PFAS sum of 22.
--
-- Row level:
--   act      health-based, latest result over the limit, sampled in the window.
--   watch    health-based, latest result over the limit but sampled before the
--            window (no newer test); or health-based over_before with the
--            highest result (peak_date) in the window; or a national precautionary
--            parameter (Bilag 1 d: BAM, desphenyl-chloridazon, methyl-desphenyl-
--            chloridazon, TFA) currently over and sampled in the window; or an
--            indicator parameter (Bilag 1 c: coliform bacteria, iron, manganese,
--            ammonium, pH, ...) currently over and sampled in the last 12 months.
--            For parameters whose limit is "not detectable" (E. coli, coliforms)
--            an earlier finding (found_before) counts as an earlier failure.
--   ok       sampled in the window, none of the above.
--   unknown  not sampled in the window.
--   NULL     no legal limit (calcium, strontium, ...): shown, never assessed.
-- The pesticides group result does not say which substance set it. When a
-- current pesticide-group exceedance has the same value and date as a current
-- exceedance of a national-precautionary breakdown product at the same
-- waterworks, it is treated as that product (watch), not as act.
--
-- Waterworks status:
--   act      any row act
--   watch    otherwise any row watch
--   ok       otherwise at least one health-based row sampled in the window
--   unknown  otherwise (no health-based test in the window)
-- Lead (Bly) is shown on the page but does not set the status: GEUS publishes no
-- status for it, most lead samples are taken at consumers' taps, and in Denmark
-- (BEK 1272 § 15 stk. 2) a failure caused by a building's own pipes is the
-- building owner's responsibility, not the waterworks'.

CREATE TABLE finding AS
WITH w AS (SELECT * FROM meta_window),
rows_ AS (
    SELECT id, 'substance' AS src, stofnr AS code, key, en, da, cls, lim, lim_text, card, ord,
           value, unit, date, peak_date, NULL::DOUBLE AS peak_value, gstatus, gstatus_da, series_url
    FROM result
    UNION ALL
    SELECT id, 'group', stofgruppe, key, en, da, cls, lim, lim_text, card, ord,
           value, unit, date, peak_date, peak_value, gstatus, gstatus_da, NULL
    FROM gresult
),
explained AS (  -- pesticide-group exceedances matched to a national breakdown product
    SELECT g.id FROM gresult g JOIN result r
      ON r.id = g.id AND r.cls = 'national' AND r.card = 'pesticides' AND r.gstatus = 'over'
     AND r.date = g.date AND abs(r.value - g.value) < 1e-9
    WHERE g.key = 'pesticides' AND g.gstatus = 'over'
),
classed AS (
    SELECT r.*,
           CASE WHEN r.key = 'pesticides' AND r.gstatus = 'over' AND r.id IN (SELECT id FROM explained)
                THEN 'national' ELSE r.cls END AS eff_cls,
           (r.gstatus = 'over_before' OR (r.lim = 0 AND r.gstatus = 'found_before')) AS failed_before
    FROM rows_ r
)
SELECT c.* EXCLUDE (failed_before), c.failed_before,
       c.date >= w.window_start AS in_window,
       CASE
         WHEN c.eff_cls = 'other' THEN NULL
         WHEN c.eff_cls = 'health' AND c.gstatus = 'over' AND c.date >= w.window_start THEN 'act'
         WHEN c.eff_cls = 'health' AND c.gstatus = 'over' THEN 'watch'
         WHEN c.eff_cls = 'health' AND c.failed_before AND c.peak_date >= w.window_start THEN 'watch'
         WHEN c.eff_cls = 'national' AND c.gstatus = 'over' AND c.date >= w.window_start THEN 'watch'
         WHEN c.eff_cls = 'indicator' AND c.gstatus = 'over' AND c.date >= w.recent_start THEN 'watch'
         WHEN c.date >= w.window_start THEN 'ok'
         ELSE 'unknown'
       END AS level,
       CASE
         WHEN c.eff_cls = 'health' AND c.gstatus = 'over' AND c.date >= w.window_start THEN 'over'
         WHEN c.eff_cls = 'health' AND c.gstatus = 'over' THEN 'over_old'
         WHEN c.eff_cls = 'health' AND c.failed_before AND c.peak_date >= w.window_start THEN 'over_before'
         WHEN c.eff_cls = 'national' AND c.gstatus = 'over' AND c.date >= w.window_start THEN 'over_national'
         WHEN c.eff_cls = 'indicator' AND c.gstatus = 'over' AND c.date >= w.recent_start THEN 'over_indicator'
       END AS why
FROM classed c, w;

CREATE TABLE lead_latest AS
SELECT id, arg_max(value, (date, value)) AS value, arg_max(below_detection, (date, value)) AS below_detection,
       arg_max(site, (date, value)) AS site, max(date) AS date, count(*) AS n,
       count(*) FILTER (NOT below_detection AND value > 5) AS n_over, max(value) FILTER (NOT below_detection) AS max_value
FROM lead_result WHERE date >= (SELECT window_start FROM meta_window)
GROUP BY id;

CREATE TABLE waterworks_summary AS
WITH f AS (
    SELECT id,
           list(DISTINCT en ORDER BY en) FILTER (level = 'act') AS act_params,
           list(DISTINCT en ORDER BY en) FILTER (why = 'over_old') AS old_params,
           list(DISTINCT en ORDER BY en) FILTER (why = 'over_before') AS past_params,
           list(DISTINCT en ORDER BY en) FILTER (why = 'over_national') AS national_params,
           list(DISTINCT en ORDER BY en) FILTER (why = 'over_indicator') AS indicator_params,
           count(*) FILTER (eff_cls = 'health' AND in_window) AS n_health_tested,
           count(*) FILTER (in_window) AS n_tested,
           max(date) AS last_sample,
           max(date) FILTER (eff_cls = 'health') AS last_health_sample,
           bool_or(level = 'act') AS any_act, bool_or(level = 'watch') AS any_watch,
           bool_or(card = 'pfas' AND src = 'group' AND key IN ('pfas4', 'pfas22') AND in_window) AS pfas_tested,
           max(date) FILTER (card = 'pfas') AS pfas_last
    FROM finding GROUP BY id
)
SELECT w.id, w.name, w.muni_code, w.muni_name, w.region, w.company_type, w.water_type,
       w.abstraction_m3, w.abstraction_year, w.permit_m3, w.control_programme, w.geus_url, w.www,
       CASE WHEN f.any_act THEN 'act' WHEN f.any_watch THEN 'watch'
            WHEN f.n_health_tested > 0 THEN 'ok' ELSE 'unknown' END AS status,
       f.act_params, f.old_params, f.past_params, f.national_params, f.indicator_params,
       coalesce(f.n_health_tested, 0) AS n_health_tested, coalesce(f.n_tested, 0) AS n_tested,
       f.last_sample, f.last_health_sample, coalesce(f.pfas_tested, false) AS pfas_tested, f.pfas_last
FROM waterworks w LEFT JOIN f USING (id);

CREATE TABLE muni_summary AS
SELECT m.code, m.name, m.region,
       count(s.id) AS n_waterworks,
       count(s.id) FILTER (s.status = 'act') AS n_act,
       count(s.id) FILTER (s.status = 'watch') AS n_watch,
       count(s.id) FILTER (s.status = 'ok') AS n_ok,
       count(s.id) FILTER (s.status = 'unknown') AS n_unknown,
       sum(s.abstraction_m3) AS abstraction_m3,
       (SELECT count(*) FROM plant p WHERE p.muni_code = m.code AND NOT p.has_samples) AS n_other_plants
FROM municipality m LEFT JOIN waterworks_summary s ON s.muni_code = m.code
GROUP BY ALL;

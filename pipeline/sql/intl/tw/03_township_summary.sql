-- township_summary: one row per township (鄉鎮市區), with the bottom line.
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Data: MOENV's monthly tap-water inspections (DWS_P_28): local environmental
-- agencies sample taps across each township, each sample is tied to the treatment
-- plant (淨水場) or booster station that supplies it, and every result is printed
-- with the legal standard. A result is "over" when it is outside that standard
-- (see 02_prepare.sql). Classes (health / pfas / indicator) are in 02_prepare.sql.
-- Window: the 36 months ending at the end of the month of the latest sample in the
-- data (window_start .. data_through); "recent" = the last 12 of those months.
-- A failure is "open" when it is the latest result of that parameter for that
-- supplying plant within the township: no later sample from the same plant has
-- passed it. Different plants serve different parts of a township, so a pass at
-- one plant does not clear a failure at another.
--
--   act      at least one health-based parameter (bacteriological standards,
--            substances affecting or possibly affecting health) has an open
--            failure in the window. From 2027-07-01 the two PFAS sums count too.
--   watch    otherwise: a health-based failure earlier in the window that later
--            samples from the same plant passed; or a PFAS sum over its standard
--            before that standard applies (2027-07-01); or an indicator (turbidity,
--            colour, free chlorine, pH, iron, manganese, aluminium, TDS ...) outside
--            its standard in the recent 12 months; or a sample MOENV marked as
--            failing (PASS = 0) with no failing result in the published rows.
--   ok       at least one health-based result in the window, none of the above.
--   unknown  no health-based result in the window ("no recent tests"; never shown
--            as ok). A few townships had samples tested for indicators only.
-- A failed sample is a test result at one tap, not a legal finding against the
-- supplier.

CREATE TABLE wresult AS
SELECT r.*, r.date >= w.recent_start AS recent,
       CASE WHEN r.cls = 'health' OR (r.cls = 'pfas' AND w.pfas_in_force) THEN 'health' ELSE r.cls END AS eff_cls,
       row_number() OVER (PARTITION BY r.town, r.plant, r.itemid ORDER BY r.date DESC, r.over DESC, r.ckid DESC) = 1 AS latest
FROM result r, meta_window w
WHERE r.town IS NOT NULL AND r.date BETWEEN w.window_start AND w.data_through AND r.cls <> 'none';

CREATE TABLE failure AS
SELECT town, ckid, plant, date, itemid, item, en, unit, eff_cls AS cls, grp, rq, value, lim, recent,
       latest AND eff_cls = 'health' AS open
FROM wresult WHERE over;

CREATE TABLE wsample AS
SELECT s.*, s.date >= w.recent_start AS recent,
       s.pass = '0' AND NOT EXISTS (SELECT 1 FROM result r WHERE r.ckid = s.ckid AND r.over) AS flag_only
FROM sample s, meta_window w
WHERE s.town IS NOT NULL AND s.date BETWEEN w.window_start AND w.data_through;

CREATE TABLE plant_summary AS
SELECT s.town, s.plant, count(*) AS n_samples, min(s.date) AS first_sample, max(s.date) AS last_sample,
       (SELECT count(*) FROM failure f WHERE f.town = s.town AND f.plant = s.plant AND f.cls = 'health') AS n_over,
       (SELECT count(*) FROM failure f WHERE f.town = s.town AND f.plant = s.plant AND f.open) AS n_open
FROM wsample s GROUP BY s.town, s.plant;

CREATE TABLE township_summary AS
WITH s AS (
    SELECT town, count(*) AS n_samples, min(date) AS first_sample, max(date) AS last_sample,
           count(DISTINCT address) AS n_points, count(DISTINCT plant) AS n_plants,
           count(*) FILTER (flag_only) AS n_flag_only, max(date) FILTER (flag_only) AS last_flag_only
    FROM wsample GROUP BY town
), f AS (
    SELECT town,
           count(*) FILTER (open) AS n_open,
           count(*) FILTER (cls = 'health') AS n_over,
           max(date) FILTER (cls = 'health') AS last_over,
           count(*) FILTER (cls = 'pfas') AS n_pfas_over,
           count(*) FILTER (cls = 'indicator' AND recent) AS n_ind_recent,
           count(*) FILTER (cls = 'indicator') AS n_ind,
           list(DISTINCT en ORDER BY en) FILTER (cls = 'health' AND NOT open) AS past_names,
           list(DISTINCT en ORDER BY en) FILTER (cls = 'indicator' AND recent) AS ind_names
    FROM failure GROUP BY town
), h AS (
    SELECT DISTINCT town FROM wresult WHERE eff_cls = 'health'
)
SELECT t.code AS id, t.name, t.name_en, t.county, t.county_en, t.county_code,
       s.n_samples, s.first_sample, s.last_sample, s.n_points, s.n_plants,
       f.n_open, f.n_over, f.last_over, f.n_pfas_over, f.n_ind_recent, f.n_ind, f.past_names, f.ind_names,
       s.n_flag_only, s.last_flag_only,
       CASE
         WHEN coalesce(f.n_open, 0) > 0 THEN 'act'
         WHEN coalesce(f.n_over, 0) > 0 OR coalesce(f.n_pfas_over, 0) > 0 OR coalesce(f.n_ind_recent, 0) > 0
              OR coalesce(s.n_flag_only, 0) > 0 THEN 'watch'
         WHEN h.town IS NOT NULL THEN 'ok'
         ELSE 'unknown'
       END AS status
FROM township t
LEFT JOIN s ON s.town = t.code
LEFT JOIN f ON f.town = t.code
LEFT JOIN h ON h.town = t.code;

-- township_card: one row per township x parameter group tested in the window.
-- The headline is the group's first parameter (lead, arsenic, nitrate, coliform
-- group, trihalomethanes, PFOA+PFOS): its latest result in the township, and the
-- highest in the window. Groups without a single headline (metals, organics,
-- other, indicators) show counts and the names of anything over.
-- state: act = an open health-based failure in the group; watch = any other
-- health-based or PFAS failure in the window, or (indicators) any failure in the
-- recent 12 months; ok = tested, none of that.
CREATE TABLE township_card AS
WITH head AS (
    SELECT * FROM wresult
    WHERE (grp, ord) IN (SELECT (grp, min(ord)) FROM param WHERE grp NOT IN ('metals', 'organics', 'other', 'indicators') GROUP BY grp)
), latest AS (
    SELECT town, grp, en AS name, rq, value, unit, lim, date, over, nd
    FROM head QUALIFY row_number() OVER (PARTITION BY town, grp ORDER BY date DESC, over DESC, value DESC NULLS LAST, ckid) = 1
), peak AS (
    SELECT town, grp, max(value) AS max_value, arg_max(date, value) AS max_date FROM head GROUP BY 1, 2
), g AS (
    SELECT town, grp, min(CASE grp WHEN 'lead' THEN 1 WHEN 'bacteria' THEN 2 WHEN 'nitrate' THEN 3 WHEN 'arsenic' THEN 4
                               WHEN 'byproducts' THEN 5 WHEN 'metals' THEN 6 WHEN 'organics' THEN 7 WHEN 'pfas' THEN 8
                               WHEN 'other' THEN 9 ELSE 10 END) AS grp_order,
           count(DISTINCT ckid) AS n, count(DISTINCT itemid) AS n_params, max(date) AS last_tested
    FROM wresult GROUP BY 1, 2
), f AS (
    SELECT town, grp, count(*) FILTER (open) AS n_open,
           count(*) AS n_over,
           count(*) FILTER (cls = 'indicator' AND recent) AS n_over_recent,
           max(date) AS last_over, list(DISTINCT en ORDER BY en) AS over_names
    FROM failure GROUP BY 1, 2
)
SELECT g.town AS id, g.grp, g.grp_order, g.n, g.n_params, g.last_tested,
       l.name, l.rq, l.value, l.unit, l.lim, l.date, l.over, l.nd,
       p.max_value, p.max_date,
       f.n_over, f.last_over, f.over_names, f.n_open,
       CASE WHEN coalesce(f.n_open, 0) > 0 THEN 'act'
            WHEN g.grp = 'indicators' AND coalesce(f.n_over_recent, 0) > 0 THEN 'watch'
            WHEN g.grp <> 'indicators' AND coalesce(f.n_over, 0) > 0 THEN 'watch'
            ELSE 'ok' END AS state
FROM g
LEFT JOIN latest l USING (town, grp)
LEFT JOIN peak p USING (town, grp)
LEFT JOIN f USING (town, grp);

CREATE TABLE meta_counts AS
SELECT (SELECT count(*) FROM wsample) AS n_samples,
       (SELECT count(*) FROM wresult) AS n_results,
       (SELECT count(*) FROM sample) AS n_samples_all,
       (SELECT count(*) FROM sample WHERE town IS NULL) AS n_unassigned,
       (SELECT count(DISTINCT plant) FROM wsample) AS n_plants,
       (SELECT count(DISTINCT address) FROM wsample) AS n_points,
       (SELECT count(*) FROM wresult WHERE itemid = 'PB') AS n_lead,
       (SELECT count(*) FROM wresult WHERE grp = 'pfas') AS n_pfas;

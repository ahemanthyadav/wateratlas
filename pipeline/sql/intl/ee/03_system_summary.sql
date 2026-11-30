-- system_summary: one row per water system (veevärk).
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Window: every drinking-water sampling dated from window_start (1 January,
-- three years before the latest year) to data_through (latest sampling date);
-- see 02_prepare.sql. A result "fails" when the Health Board inspector's
-- verdict on it is "ei vasta nõuetele" (does not meet the requirements); the
-- verdict is taken as published, never recomputed from the value. Parameter
-- classes (health / indicator / radio / other) are in param_class.
--
--   act      n_open > 0: for at least one health-based parameter (pkey), a
--            result on the system's most recent test date for that parameter
--            failed. In other words a failure that has not yet been followed
--            by a passing result of the same parameter in the same system
--            (at any of its sampling points).
--   watch    otherwise, if any of:
--            n_past > 0          a health-based result failed in the window
--                                and a later result of that parameter passed;
--            n_micro_recent > 0  a microbiological indicator (coliform
--                                bacteria, Clostridium perfringens, colony
--                                counts, and microbiological tests that have
--                                no § 4 limit) failed in the last 12 months
--                                (recent_start .. data_through);
--            n_radio > 0         a radiological screening value (§ 7) was
--                                exceeded in the window;
--            n_flag_only > 0     the inspector marked a lab report as failing
--                                but no result in it is marked as failing;
--            rating = 'mittevastav'  the Health Board's latest overall rating
--                                of the system in the register is "does not
--                                comply", whatever its date or cause.
--   ok       sampled in the window and none of the above.
--   unknown  no drinking-water sampling in the window (and no non-compliant
--            rating).
--
-- Chemical and physical indicator failures (iron, manganese, ammonium,
-- chloride, sodium, residual chlorine, turbidity, colour, odour ...) do NOT
-- set the level: they mostly describe the natural character of Estonian
-- groundwater or the running of the plant. They are counted (n_ind,
-- n_ind_recent) and listed on the system page.
--
-- in_register: the system is in the current register (veevargid.xml).
-- Systems seen only in samples have probably been closed or merged; they keep
-- a page but are left out of national counts and the map.
--
-- Location (lon, lat, loc_kind), first available of:
--   'register'         the system's coordinate in the register (L-EST97 ->
--                      WGS84);
--   'sampling_points'  the mean of its sampling points' coordinates;
--   'settlement'       a point inside the first settlement (küla, alevik,
--                      linn ...) named in its area served, from the Land
--                      Board's settlement units (approximate);
--   'municipality'     the mean of the settlement points of the municipality
--                      named in its area served (approximate).

CREATE TABLE failure AS
SELECT system_id, sample_id, sampled, purpose, point, report, name, rq, value, unit, kind, grp, lim, micro, pkey,
       false AS open
FROM result WHERE verdict = 'fail';

CREATE TEMP TABLE last_test AS
SELECT r.system_id, r.pkey, max(r.sampled) AS last_date
FROM result r
SEMI JOIN (SELECT DISTINCT system_id, pkey FROM failure WHERE kind = 'health') f USING (system_id, pkey)
GROUP BY 1, 2;

UPDATE failure f SET open = true
FROM last_test l
WHERE f.system_id = l.system_id AND f.pkey = l.pkey AND f.sampled = l.last_date AND f.kind = 'health';

CREATE OR REPLACE TABLE failure AS
SELECT *, bool_or(open) OVER (PARTITION BY system_id, pkey) AS param_open FROM failure;

CREATE TABLE system_card AS
WITH g AS (
    SELECT system_id AS id, grp,
           count(DISTINCT sample_id) AS n,
           count(DISTINCT pkey) AS n_params,
           arg_max(struct_pack(value := value, rq := rq, unit := unit, lim := lim, date := sampled,
                               name := name, fail := verdict = 'fail', point := point),
                   (sampled, pkey = 'pfas_sum', coalesce(value, -1))) FILTER (headline) AS h
    FROM result WHERE grp IS NOT NULL
    GROUP BY 1, 2
), f AS (
    SELECT system_id AS id, grp, count(*) AS n_over, max(sampled) AS last_over,
           bool_or(open) AS open,
           list(DISTINCT name ORDER BY name)[1:6] AS over_names
    FROM failure WHERE grp IS NOT NULL GROUP BY 1, 2
)
SELECT g.id, g.grp,
       list_position(['lead', 'pfas', 'nitrate', 'arsenic', 'fluoride', 'bacteria', 'pesticides', 'byproducts', 'other', 'radio'], g.grp) AS grp_order,
       CASE WHEN f.open THEN 'act' WHEN f.n_over > 0 THEN 'watch' ELSE 'ok' END AS state,
       g.n, g.n_params,
       g.h.name AS name, g.h.value AS value, g.h.rq AS rq, g.h.unit AS unit, g.h.lim AS lim,
       g.h.date AS date, g.h.fail AS fail, g.h.point AS point,
       coalesce(f.n_over, 0) AS n_over, f.last_over, f.over_names
FROM g LEFT JOIN f USING (id, grp);

-- Areas served: "Aa hooldekodu, Aa küla, Lüganuse vald, Ida-Viru maakond"
-- -> settlement "Aa küla", municipality "Lüganuse vald", county "Ida-Viru maakond".
CREATE TEMP TABLE sys_area AS
WITH a AS (
    SELECT id, unnest(string_split(areas, chr(10))) AS area,
           generate_subscripts(string_split(areas, chr(10)), 1) AS ord
    FROM system_raw WHERE areas IS NOT NULL
), p AS (
    -- "Kalda tn 12e, 20103 Narva linn": drop the postcode
    SELECT *, list_transform(string_split(area, ', '), lambda x: regexp_replace(trim(x), '^\d{5}\s+', '')) AS parts FROM a
)
SELECT id, ord, area,
       CASE WHEN parts[-1] LIKE '%maakond' THEN parts[-1] END AS county,
       CASE WHEN parts[-1] LIKE '%maakond' THEN (CASE WHEN len(parts) >= 2 THEN parts[-2] END)
            ELSE parts[-1] END AS municipality,
       CASE WHEN parts[-1] LIKE '%maakond' AND len(parts) >= 3 THEN parts[-3]
            WHEN parts[-1] NOT LIKE '%maakond' AND len(parts) >= 2 THEN parts[-2] END AS settlement
FROM p;

CREATE TEMP TABLE sys_loc AS
WITH reg AS (
    SELECT id, 'register' AS loc_kind, 1 AS pri,
           ST_Transform(ST_Point(y, x), 'EPSG:3301', 'EPSG:4326') AS pt
    FROM system_raw WHERE x IS NOT NULL
    UNION ALL
    SELECT id, 'sampling_points', 2, ST_Transform(ST_Point(sp_y, sp_x), 'EPSG:3301', 'EPSG:4326')
    FROM system_raw WHERE sp_x IS NOT NULL
), st AS (
    SELECT a.id, 'settlement' AS loc_kind, 3 AS pri, arg_min(s.pt, a.ord) AS pt
    FROM sys_area a JOIN settlement s ON s.name = a.settlement AND s.municipality = a.municipality
    GROUP BY a.id
), mun AS (
    SELECT a.id, 'municipality' AS loc_kind, 4 AS pri,
           arg_min(m.pt, a.ord) AS pt
    FROM sys_area a
    JOIN (SELECT municipality, ST_Point(avg(ST_X(pt)), avg(ST_Y(pt))) AS pt FROM settlement GROUP BY 1) m
      ON m.municipality = a.municipality
    GROUP BY a.id
)
SELECT id, arg_min(loc_kind, pri) AS loc_kind, ST_X(arg_min(pt, pri)) AS lon, ST_Y(arg_min(pt, pri)) AS lat
FROM (SELECT * FROM reg UNION ALL SELECT * FROM st UNION ALL SELECT * FROM mun)
GROUP BY id;

CREATE TABLE system_summary AS
WITH ids AS (
    SELECT id FROM system_raw UNION SELECT DISTINCT system_id FROM sample
), s AS (
    SELECT system_id AS id, count(*) AS n_samples, min(sampled) AS first_sample, max(sampled) AS last_sample,
           arg_max(system_name, sampled) AS sample_name, count(DISTINCT point_id) AS n_points_sampled
    FROM sample GROUP BY 1
), r AS (
    SELECT system_id AS id, count(*) AS n_results FROM result GROUP BY 1
), f AS (
    SELECT system_id AS id,
           count(DISTINCT pkey) FILTER (open) AS n_open,
           count(*) FILTER (kind = 'health' AND NOT param_open) AS n_past,
           max(sampled) FILTER (kind = 'health') AS last_health,
           list(DISTINCT name ORDER BY name) FILTER (kind = 'health' AND NOT param_open)[1:6] AS past_names,
           count(*) FILTER (micro AND sampled >= (SELECT recent_start FROM meta_window)) AS n_micro_recent,
           list(DISTINCT name ORDER BY name) FILTER (micro AND sampled >= (SELECT recent_start FROM meta_window))[1:6] AS micro_names,
           max(sampled) FILTER (micro) AS last_micro,
           count(*) FILTER (kind = 'radio') AS n_radio,
           list(DISTINCT name ORDER BY name) FILTER (kind = 'radio')[1:4] AS radio_names,
           count(*) FILTER (kind = 'indicator' AND NOT micro) AS n_ind,
           count(*) FILTER (kind = 'indicator' AND NOT micro AND sampled >= (SELECT recent_start FROM meta_window)) AS n_ind_recent,
           list(DISTINCT name ORDER BY name) FILTER (kind = 'indicator' AND NOT micro)[1:8] AS ind_names,
           max(sampled) FILTER (kind = 'indicator') AS last_ind
    FROM failure GROUP BY 1
), flag AS (
    SELECT system_id AS id, count(*) AS n_flag_only, max(sampled) AS last_flag_only
    FROM (SELECT system_id, sample_id, report, any_value(sampled) AS sampled
          FROM result WHERE report_verdict = 'fail'
          GROUP BY 1, 2, 3 HAVING count(*) FILTER (verdict = 'fail') = 0)
    GROUP BY 1
), area AS (
    -- "Tallinn" alone names no county: take it from the settlement units.
    SELECT id, coalesce(arg_min(sys_area.county, ord) FILTER (sys_area.county IS NOT NULL),
                        arg_min(mc.county, ord) FILTER (mc.county IS NOT NULL)) AS county,
           arg_min(municipality, ord) FILTER (municipality IS NOT NULL) AS municipality,
           list(DISTINCT coalesce(settlement, municipality)) FILTER (coalesce(settlement, municipality) IS NOT NULL) AS places,
           list(area ORDER BY ord) AS areas
    FROM sys_area LEFT JOIN (SELECT DISTINCT municipality AS m, county FROM settlement) mc ON mc.m = sys_area.municipality
    GROUP BY 1
)
SELECT ids.id,
       coalesce(sr.name, s.sample_name, ids.id::VARCHAR) AS name,
       sr.id IS NOT NULL AS in_register,
       sr.operator, sr.consumers, sr.m3_day,
       area.county, area.municipality, area.places, area.areas,
       sr.types, sr.last_inspection, sr.rating, sr.rating_date, sr.notes,
       sr.n_points, sr.control_plan = '1' AS control_plan, sr.control_plan_until,
       coalesce(s.n_samples, 0) AS n_samples, s.first_sample, s.last_sample, s.n_points_sampled,
       coalesce(r.n_results, 0) AS n_results,
       coalesce(f.n_open, 0) AS n_open,
       coalesce(f.n_past, 0) AS n_past, f.past_names,
       coalesce(f.n_micro_recent, 0) AS n_micro_recent, f.micro_names, f.last_micro,
       coalesce(f.n_radio, 0) AS n_radio, f.radio_names,
       coalesce(flag.n_flag_only, 0) AS n_flag_only, flag.last_flag_only,
       coalesce(f.n_ind, 0) AS n_ind, coalesce(f.n_ind_recent, 0) AS n_ind_recent, f.ind_names, f.last_ind,
       CASE
         WHEN coalesce(f.n_open, 0) > 0 THEN 'act'
         WHEN coalesce(f.n_past, 0) + coalesce(f.n_micro_recent, 0) + coalesce(f.n_radio, 0)
              + coalesce(flag.n_flag_only, 0) > 0 OR sr.rating = 'mittevastav' THEN 'watch'
         WHEN coalesce(s.n_samples, 0) = 0 THEN 'unknown'
         ELSE 'ok'
       END AS status,
       l.lon, l.lat, l.loc_kind
FROM ids
LEFT JOIN system_raw sr USING (id)
LEFT JOIN s USING (id) LEFT JOIN r USING (id) LEFT JOIN f USING (id) LEFT JOIN flag USING (id)
LEFT JOIN area USING (id) LEFT JOIN sys_loc l USING (id);

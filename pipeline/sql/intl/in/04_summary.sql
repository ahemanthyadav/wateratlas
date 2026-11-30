-- District, state and national figures per parameter and year.
--
-- A result is "classifiable" when it is a number, or below the detection limit with that
-- limit at or under the standard's acceptable limit (or no limit printed). A '<x' with x
-- above the acceptable limit says nothing about the limit and is left out.
--
--   n_tested    wells with a classifiable result (blank cells are "not tested" and never count)
--   n_over      wells above the permissible limit in the absence of alternate source, or above
--               the acceptable limit where IS 10500 allows no relaxation (arsenic, nitrate,
--               uranium, iron) -- i.e. above the limit beyond which a source "will have to be
--               rejected"
--   n_over_acc  wells above the acceptable limit (differs from n_over only for fluoride and TDS)
--   n_below_dl  wells reported below the detection limit
--   pct         100 * n_over / n_tested
--   max_value   highest measured value (mg/L)
--
-- Years: every loaded year from (latest loaded year - ${window}) on.
-- param.map_year: the latest year in which at least ${min_national} wells were tested
-- nationally for that parameter; the map shows that year only, so districts are compared
-- within one sampling round. NULL when no loaded year qualifies (e.g. arsenic and iron are
-- absent from the 2019 and 2022 tables) -- the map then shows "not tested" everywhere.
--
-- district_wells: distinct wells sampled in the district in its latest loaded year.
CREATE TABLE classified AS
SELECT r.sample_id, s.year, s.district_code AS code, d.state_code, r.param, r.kind, r.value,
       r.value > coalesce(p.permissible, p.acceptable)   AS over,
       r.value > p.acceptable                             AS over_acc
FROM result r
JOIN sample s USING (sample_id)
JOIN param p ON p.key = r.param
LEFT JOIN district d ON d.code = s.district_code
WHERE r.kind = 'value' OR (r.kind = 'below_dl' AND (r.dl IS NULL OR r.dl <= p.acceptable));

CREATE TABLE district_param AS
SELECT c.code, c.param, p.ord, c.year,
       count(*)                                        AS n_tested,
       count(*) FILTER (coalesce(c.over, false))       AS n_over,
       count(*) FILTER (coalesce(c.over_acc, false))   AS n_over_acc,
       count(*) FILTER (c.kind = 'below_dl')           AS n_below_dl,
       100.0 * count(*) FILTER (coalesce(c.over, false)) / count(*) AS pct,
       max(c.value)                                    AS max_value
FROM classified c JOIN param p ON p.key = c.param
WHERE c.code IS NOT NULL AND c.year >= (SELECT max(year) FROM sample) - ${window}
GROUP BY ALL;

CREATE TABLE state_param AS
SELECT state_code, param, year, count(*) AS n_tested,
       count(*) FILTER (coalesce(over, false)) AS n_over,
       100.0 * count(*) FILTER (coalesce(over, false)) / count(*) AS pct
FROM classified WHERE state_code IS NOT NULL
GROUP BY ALL;

CREATE TABLE national_param AS
SELECT param, year, count(*) AS n_tested,
       count(*) FILTER (coalesce(over, false)) AS n_over,
       100.0 * count(*) FILTER (coalesce(over, false)) / count(*) AS pct,
       count(DISTINCT code) FILTER (coalesce(over, false)) AS districts_over
FROM classified
GROUP BY ALL;

ALTER TABLE param ADD COLUMN map_year INTEGER;
UPDATE param SET map_year = (
    SELECT max(year) FROM national_param n WHERE n.param = param.key AND n.n_tested >= ${min_national});

CREATE TABLE district_wells AS
SELECT district_code AS code, max(year) AS year,
       arg_max(n, year) AS wells
FROM (SELECT district_code, year, count(*) AS n FROM sample
      WHERE district_code IS NOT NULL GROUP BY ALL)
GROUP BY district_code;

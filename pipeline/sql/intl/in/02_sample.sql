-- Samples and results from the CGWB yearly tables (parsed from PDF by in_.py, one CSV per year).
--
-- sample: one row per monitoring well per year (pre-monsoon sampling only).
--   Where a file has a season column, post-monsoon rows are dropped: CGWB samples its whole
--   baseline network before the monsoon and only a subset of "trend" wells after it.
--   Coordinates: kept when inside India's bounding box (lat 6-38, lon 68-98); a pair that is
--   only inside it with latitude and longitude swapped is swapped back; anything else is NULL.
--
-- result: one row per sample and parameter that has an entry. A blank or '-' cell is "not
--   tested" and has no row, so "not tested" never counts as "below the limit".
--   kind = 'value'      a number (converted to mg/L with unit_factor, e.g. ppb -> mg/L)
--          'below_dl'   below the lab's detection limit: BDL, ND, Nil, or '<x' (dl = x)
--          'unreadable' anything else (counted by a check, never used)
--          'placeholder' a zero in a state column that is (almost) all zeros -- see below
--
-- Placeholder zeros: in some files a state's whole column holds 0 where the parameter was not
-- analysed (2022 uranium: Punjab, Rajasthan, Haryana, Uttar Pradesh, Odisha and others, all
-- states where CGWB's own reports find uranium above 30 ppb). A year x printed-state x parameter
-- group with at least 5 entries of which 95 % or more are exactly 0 is treated as not analysed.
-- Laboratory results at trace level are rarely exactly 0 across a whole state.
CREATE TABLE raw_row AS
SELECT * FROM read_csv('${csv_glob}', all_varchar = true, header = true, union_by_name = true);

CREATE TABLE sample AS
WITH r AS (
    SELECT *, CAST(year AS INTEGER) AS y,
           TRY_CAST(lat AS DOUBLE) AS la, TRY_CAST(lon AS DOUBLE) AS lo
    FROM raw_row
    WHERE season IS NULL OR NOT regexp_matches(lower(season), 'post')
)
SELECT
    y * 100000 + CAST(seq AS INTEGER)                                   AS sample_id,
    y                                                                   AS year,
    nullif(trim(well), '')                                              AS well,
    trim(state)                                                         AS state,
    trim(district)                                                      AS district,
    nullif(trim(block), '')                                             AS block,
    nullif(trim(location), '')                                          AS location,
    CASE WHEN la BETWEEN 6 AND 38 AND lo BETWEEN 68 AND 98 THEN la
         WHEN lo BETWEEN 6 AND 38 AND la BETWEEN 68 AND 98 THEN lo END   AS lat,
    CASE WHEN la BETWEEN 6 AND 38 AND lo BETWEEN 68 AND 98 THEN lo
         WHEN lo BETWEEN 6 AND 38 AND la BETWEEN 68 AND 98 THEN la END   AS lon,
    lo BETWEEN 6 AND 38 AND la BETWEEN 68 AND 98                        AS swapped
FROM r;

CREATE TABLE result AS
WITH u AS (
    UNPIVOT (SELECT CAST(year AS INTEGER) * 100000 + CAST(seq AS INTEGER) AS sample_id, CAST(year AS INTEGER) AS year,
                    arsenic, fluoride, nitrate, uranium, iron, tds
             FROM raw_row
             WHERE season IS NULL OR NOT regexp_matches(lower(season), 'post'))
    ON arsenic, fluoride, nitrate, uranium, iron, tds INTO NAME param VALUE raw
), c AS (
    SELECT u.sample_id, u.param, trim(u.raw) AS raw, coalesce(f.factor, 1) AS factor,
           CASE WHEN regexp_full_match(trim(u.raw), '[0-9]*\.?[0-9]+') THEN 'value'
                WHEN regexp_full_match(upper(trim(u.raw)), 'BDL|ND|N\.?D\.?|NIL|<\s*[0-9]*\.?[0-9]+') THEN 'below_dl'
                ELSE 'unreadable' END AS kind
    FROM u LEFT JOIN unit_factor f ON f.year = u.year AND f.param = u.param
    WHERE trim(u.raw) <> ''
)
SELECT sample_id, param, raw, kind,
       CASE WHEN kind = 'value' THEN CAST(raw AS DOUBLE) * factor END                        AS value,
       TRY_CAST(regexp_extract(raw, '<\s*([0-9]*\.?[0-9]+)', 1) AS DOUBLE) * factor           AS dl
FROM c
WHERE sample_id IN (SELECT sample_id FROM sample);

UPDATE result SET kind = 'placeholder'
FROM (
    SELECT s.year, s.state, r.param
    FROM result r JOIN sample s USING (sample_id)
    GROUP BY ALL
    HAVING count(*) >= 5 AND count(*) FILTER (r.value = 0) >= 0.95 * count(*)
) z, sample s
WHERE s.sample_id = result.sample_id AND s.year = z.year AND s.state IS NOT DISTINCT FROM z.state
  AND result.param = z.param AND result.value = 0;

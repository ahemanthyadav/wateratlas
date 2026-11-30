-- Which district each well is in.
--
-- 1. point_code: the district polygon containing the well's coordinates. Wells on the coast
--    or a border whose rounded coordinates fall just outside every polygon take the nearest
--    district within 0.05 degrees (about 5 km).
-- 2. name_code: the district whose name matches the well's printed district name, within the
--    printed state (names compared as lower-case letters only, plus the aliases below).
-- 3. district_code: point_code when its state is the printed state (match = 'point');
--    otherwise name_code (match = 'name'); otherwise point_code (match = 'point_other_state',
--    coordinates trusted over a printed state we could not resolve); otherwise NULL.
-- The share of wells where point_code and name_code agree is reported as a quality measure.
CREATE MACRO skey(s) AS regexp_replace(lower(replace(s, '&', ' and ')), '[^a-z]|and', '', 'g');
CREATE MACRO dkey(s) AS regexp_replace(lower(s), '[^a-z]', '', 'g');

CREATE TABLE state_alias AS
SELECT DISTINCT skey(state_name) AS key, state_code FROM district
UNION
SELECT skey(k), c FROM (VALUES
    ('Arunanchal Pradesh', '12'), ('Andaman & Nicobar', '35'), ('Andaman and Nicobar Islands', '35'),
    ('Orissa', '21'), ('Pondicherry', '34'), ('Uttaranchal', '05'), ('Chattisgarh', '22'),
    ('Chhatisgarh', '22'), ('Telengana', '36'), ('NCT of Delhi', '07'), ('Delhi NCT', '07'),
    ('Jammu & Kashmir', '01'), ('J&K', '01'), ('Dadra & Nagar Haveli', '38'), ('Daman & Diu', '38'),
    ('Dadra and Nagar Haveli and Daman and Diu', '38'), ('DNH & DD', '38'), ('Daman', '38'),
    ('Tamilnadu', '33'), ('Leh', '37'), ('A&N Islands', '35'), ('A.P.', '28'), ('M P', '23'),
    ('U P', '09'), ('U.P', '09'), ('H.P.', '02'), ('W.B.', '19'), ('Chandigarh UT', '04'),
    ('Dadra and Nagar', '38')
) t(k, c)
WHERE c IN (SELECT state_code FROM district);

CREATE TABLE district_alias AS
SELECT state_code, dkey(name) AS key, code FROM district WHERE has_page;

CREATE TABLE sample_district AS
WITH pt AS (
    SELECT s.sample_id, min(d.code) AS code, min(d.state_code) AS state_code
    FROM sample s JOIN district d ON d.has_page AND ST_Contains(d.geom, ST_Point(s.lon, s.lat))
    WHERE s.lat IS NOT NULL
    GROUP BY s.sample_id
), near AS (
    SELECT s.sample_id, arg_min(d.code, ST_Distance(d.geom, ST_Point(s.lon, s.lat))) AS code,
           arg_min(d.state_code, ST_Distance(d.geom, ST_Point(s.lon, s.lat))) AS state_code
    FROM sample s JOIN district d
      ON d.has_page AND ST_DWithin(d.geom, ST_Point(s.lon, s.lat), 0.05)
    WHERE s.lat IS NOT NULL AND s.sample_id NOT IN (SELECT sample_id FROM pt)
    GROUP BY s.sample_id
), nm AS (
    SELECT s.sample_id, sa.state_code AS printed_state,
           CASE WHEN count(da.code) = 1 THEN min(da.code) END AS code
    FROM sample s
    LEFT JOIN state_alias sa ON sa.key = skey(s.state)
    LEFT JOIN district_alias da ON da.state_code = sa.state_code AND da.key = dkey(s.district)
    GROUP BY s.sample_id, sa.state_code
)
SELECT s.sample_id,
       coalesce(pt.code, near.code)               AS point_code,
       coalesce(pt.state_code, near.state_code)   AS point_state,
       near.code IS NOT NULL                      AS near_only,
       nm.printed_state,
       nm.code                                    AS name_code
FROM sample s
LEFT JOIN pt USING (sample_id)
LEFT JOIN near USING (sample_id)
LEFT JOIN nm USING (sample_id);

ALTER TABLE sample ADD COLUMN point_code VARCHAR;
ALTER TABLE sample ADD COLUMN name_code VARCHAR;
ALTER TABLE sample ADD COLUMN district_code VARCHAR;
ALTER TABLE sample ADD COLUMN match VARCHAR;

UPDATE sample SET
    point_code = sd.point_code,
    name_code = sd.name_code,
    district_code = CASE
        WHEN sd.point_code IS NOT NULL AND (sd.point_state = sd.printed_state OR sd.printed_state IS NULL) THEN sd.point_code
        WHEN sd.name_code IS NOT NULL THEN sd.name_code
        ELSE sd.point_code END,
    match = CASE
        WHEN sd.point_code IS NOT NULL AND (sd.point_state = sd.printed_state OR sd.printed_state IS NULL) THEN 'point'
        WHEN sd.name_code IS NOT NULL THEN 'name'
        WHEN sd.point_code IS NOT NULL THEN 'point_other_state' END
FROM sample_district sd
WHERE sd.sample_id = sample.sample_id;

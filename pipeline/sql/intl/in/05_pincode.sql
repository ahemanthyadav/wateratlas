-- PIN code -> district pages, for the search box only (docs/intl/in.md, "PIN code search").
--
-- Source: Department of Posts, All India Pincode Directory (data.gov.in, GODL-India): one
-- row per post office, with its PIN code, the district and state it reports, and a point.
--
-- 1. Each office's point is checked: kept if it falls inside India's bounding box, used with
--    latitude and longitude swapped if only the swapped pair does (a common slip in the file),
--    otherwise dropped (blank, 'NA', 1/1, 100/100 and similar placeholders). A point shared by
--    offices of three or more PIN codes is a stand-in and is dropped too.
-- 2. point_code: the Survey of India district containing the point, or the nearest one within
--    0.05 degrees (about 5 km) for points just off the coast or a border.
--    name_code: the district whose name matches the office's printed district within its
--    printed state (lower-case letters only, the state aliases of 03_sample_district, and
--    the district aliases below).
-- 3. district_code: name_code (match = 'name'); otherwise point_code when its state is the
--    printed state or the printed state is unknown (match = 'point'); otherwise NULL.
--    The printed district is the Department of Posts' own record and is preferred: many points
--    are rough (rounded, or geocoded to a nearby town across a district line). The point is
--    used for names the map does not have and no alias covers (districts created after Survey
--    of India's map from more than one parent, e.g. Saitual), so the office lands in the older
--    district that the map still shows. A point in another state is never used.
-- 4. Per PIN, districts are weighted by their number of delivery post offices (all offices
--    when a PIN has no delivery office with a district). A PIN leads to every district with at
--    least ${min_share} of its offices, largest share first, at most ${max_targets}; the
--    largest is always kept.
CREATE TABLE post_office AS
WITH raw AS (
    SELECT row_number() OVER () AS office_id,
           trim(Pincode) AS pin, trim(OfficeName) AS office, OfficeType AS office_type,
           Delivery = 'Delivery' AS delivery, trim(District) AS district, trim(StateName) AS state,
           TRY_CAST(Latitude AS DOUBLE) AS a, TRY_CAST(Longitude AS DOUBLE) AS b
    FROM read_csv('${pin_csv}', all_varchar = true, header = true)
)
SELECT office_id, pin, office, office_type, delivery, district, state,
       CASE WHEN a BETWEEN 6 AND 37.5 AND b BETWEEN 68 AND 98 THEN a
            WHEN b BETWEEN 6 AND 37.5 AND a BETWEEN 68 AND 98 THEN b END AS lat,
       CASE WHEN a BETWEEN 6 AND 37.5 AND b BETWEEN 68 AND 98 THEN b
            WHEN b BETWEEN 6 AND 37.5 AND a BETWEEN 68 AND 98 THEN a END AS lon,
       NOT (a BETWEEN 6 AND 37.5 AND b BETWEEN 68 AND 98)
           AND (b BETWEEN 6 AND 37.5 AND a BETWEEN 68 AND 98)       AS swapped
FROM raw
-- 9xxxxx is the Army Postal Service (no fixed place; the file's three rows include a test office).
WHERE regexp_full_match(pin, '[1-8][0-9]{5}');

-- One point repeated for offices of three or more PIN codes is a stand-in (often the
-- division's or district's headquarters), not the office's location: drop it.
ALTER TABLE post_office ADD COLUMN shared_point BOOLEAN DEFAULT false;
UPDATE post_office SET shared_point = true, lat = NULL, lon = NULL
FROM (SELECT lat, lon FROM post_office WHERE lat IS NOT NULL
      GROUP BY lat, lon HAVING count(DISTINCT pin) >= 3) s
WHERE post_office.lat = s.lat AND post_office.lon = s.lon;

-- Directory district names that Survey of India's map spells or names differently.
CREATE TABLE pin_district_alias AS
SELECT state_code, key, code FROM district_alias
UNION ALL
SELECT s, dkey(k), c FROM (VALUES
    ('36', 'Warangal Rural', '522'),   -- renamed Warangal in 2021
    ('36', 'Warangal Urban', '686'),   -- renamed Hanumakonda in 2021
    ('03', 'Firozepur', '31'),
    ('23', 'Hoshangabad', '409'),      -- renamed Narmadapuram in 2022
    ('11', 'East District', '225'),    -- Gangtok
    ('11', 'North District', '226'),   -- Mangan
    ('11', 'West District', '228'),    -- Gyalshing
    ('11', 'South District', '227'),   -- Namchi
    -- districts created after the map, each carved from one district the map still shows
    ('15', 'Hnahthial', '265'),        -- from Lunglei
    ('15', 'Khawzawl', '262'),         -- from Champhai
    ('13', 'Noklak', '249'),           -- from Tuensang
    ('33', 'Mayiladuthurai', '579'),   -- from Nagapattinam
    ('03', 'Malerkotla', '43')         -- from Sangrur
) t(s, k, c);

CREATE TABLE office_district AS
WITH pt AS (
    SELECT o.office_id, min(d.code) AS code, min(d.state_code) AS state_code
    FROM post_office o JOIN district d ON d.has_page AND ST_Contains(d.geom, ST_Point(o.lon, o.lat))
    WHERE o.lat IS NOT NULL
    GROUP BY o.office_id
), near AS (
    SELECT o.office_id, arg_min(d.code, ST_Distance(d.geom, ST_Point(o.lon, o.lat))) AS code,
           arg_min(d.state_code, ST_Distance(d.geom, ST_Point(o.lon, o.lat))) AS state_code
    FROM post_office o JOIN district d
      ON d.has_page AND ST_DWithin(d.geom, ST_Point(o.lon, o.lat), 0.05)
    WHERE o.lat IS NOT NULL AND o.office_id NOT IN (SELECT office_id FROM pt)
    GROUP BY o.office_id
), nm AS (
    SELECT o.office_id, sa.state_code AS printed_state,
           CASE WHEN count(da.code) = 1 THEN min(da.code) END AS code
    FROM post_office o
    LEFT JOIN state_alias sa ON sa.key = skey(regexp_replace(o.state, '^the ', '', 'i'))
    LEFT JOIN pin_district_alias da ON da.state_code = sa.state_code AND da.key = dkey(o.district)
    GROUP BY o.office_id, sa.state_code
), j AS (
    SELECT o.office_id,
           coalesce(pt.code, near.code)             AS point_code,
           coalesce(pt.state_code, near.state_code) AS point_state,
           nm.printed_state, nm.code                AS name_code
    FROM post_office o
    LEFT JOIN pt USING (office_id) LEFT JOIN near USING (office_id) LEFT JOIN nm USING (office_id)
)
SELECT office_id, point_code, name_code, printed_state,
       CASE WHEN name_code IS NOT NULL THEN name_code
            WHEN point_code IS NOT NULL AND (point_state = printed_state OR printed_state IS NULL) THEN point_code
            END AS district_code,
       CASE WHEN name_code IS NOT NULL THEN 'name'
            WHEN point_code IS NOT NULL AND (point_state = printed_state OR printed_state IS NULL) THEN 'point'
            END AS match
FROM j;

CREATE TABLE pin_district AS
WITH o AS (
    SELECT p.pin, p.delivery, od.district_code AS code
    FROM post_office p JOIN office_district od USING (office_id)
    WHERE od.district_code IS NOT NULL
), w AS (
    -- delivery offices only, unless the PIN has none with a district
    SELECT pin, code, count(*) AS offices
    FROM o
    WHERE delivery OR pin NOT IN (SELECT pin FROM o WHERE delivery)
    GROUP BY pin, code
), s AS (
    SELECT pin, code, offices, offices / sum(offices) OVER (PARTITION BY pin) AS share,
           row_number() OVER (PARTITION BY pin ORDER BY offices DESC, code) AS rank
    FROM w
)
SELECT s.pin, s.code, d.name, d.state_name, s.offices, s.share, s.rank
FROM s JOIN district d USING (code)
WHERE s.rank = 1 OR (s.share >= ${min_share} AND s.rank <= ${max_targets});

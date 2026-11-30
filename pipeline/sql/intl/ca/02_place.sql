-- One row per drinking-water system, and where each system is.
--
-- system      every Reg 170/03 system that appears in the window in the test
--             results, AWQIs, orders, inspections or municipal inspection
--             ratings. Names, owner and category come from the latest record.
-- system_muni which municipalities a system is placed in. The test results carry
--             no place, so this uses what the ministry's other files say:
--               'located'  the "municipal location" of the inspection-rating
--                          file (municipal residential systems), otherwise the
--                          municipality most often named on the system's AWQIs
--                          and orders;
--               'owner'    the owner is a municipal corporation ("X, THE
--                          CORPORATION OF THE TOWN OF") of a lower- or
--                          single-tier municipality, when that differs from the
--                          location.
--             This is where a system is, not the area it serves: a system can
--             supply neighbouring municipalities, and many homes (private
--             wells, First Nations systems under federal rules) are on no
--             system in this data.
-- place_unmatched   place names that matched no municipal boundary.
-- convictions       convictions matched to a system by its exact name.

-- Name key for matching places: "VAUGHAN, THE CORPORATION OF THE CITY OF",
-- "Township of Armour", "Otonabee-South Monaghan" -> "VAUGHAN", "ARMOUR",
-- "OTONABEE SOUTH MONAGHAN".
CREATE MACRO pkey(s) AS trim(regexp_replace(regexp_replace(regexp_replace(regexp_replace(regexp_replace(regexp_replace(
    upper(strip_accents(s)),
    ',\s*(THE\s+)?(CORPORATION|MUNICIPALITY|(UNITED\s+)?TOWNSHIPS?|TOWN|CITY|VILLAGE|COUNTY)\b.*$$', ''),
    '^(THE\s+)?(CORPORATION\s+OF\s+(THE\s+)?)?((UNITED\s+)?(SEPARATED\s+)?(TOWNSHIPS?|TOWN|CITY|VILLAGE|MUNICIPALITY|COUNTY)\s+OF\s+)?', ''),
    '\bSAINT\b', 'ST', 'g'),
    '\bAND\b', ' ', 'g'),
    '[^A-Z0-9 ]', ' ', 'g'),
    '\s+', ' ', 'g'));
-- The same without a trailing "City" / "Town" that some files add ("HAMILTON CITY").
CREATE MACRO pkey2(s) AS pkey(regexp_replace(s, '\s+(CITY|TOWN|TOWNSHIP|VILLAGE)$$', '', 'i'));

-- Names the ministry's files use for a municipality that the boundary file
-- names differently (former names before a merger or renaming, misspellings).
CREATE TABLE place_alias AS
SELECT * FROM (VALUES
    ('Michipicoten', '57076'),                      -- Wawa
    ('Hamilton City', '25005'),                     -- "Hamilton" alone is also a township
    ('Cavan-Millbrook-North Monaghan', '15012'),    -- now Cavan Monaghan
    ('Smith-Ennismore-Lakefield', '15017'),         -- now Selwyn
    ('East Luther Grand Valley', '22005'),          -- now Grand Valley
    ('Galway-Cavendish-Harvey', '15041'),           -- now Trent Lakes
    ('Northeast Manitoulin And The Islands', '51015'),
    ('Brudenell/Lynoch/Raglan', '47018'),
    ('New Liskeard', '54010')                       -- now part of Temiskaming Shores
) t(a, munid);

-- Keys for each municipality: its short name, its official name, and the short
-- name without a trailing "County"/"Township" word that some files add or drop.
CREATE TABLE muni_key AS
SELECT * FROM (SELECT DISTINCT munid, k FROM (
    SELECT munid, pkey(short_raw) AS k FROM municipality
    UNION ALL SELECT munid, pkey(official_raw) FROM municipality
    UNION ALL SELECT munid, pkey(regexp_replace(short_raw, '\s+(COUNTY|TOWNSHIP|TOWN|CITY)$$', '')) FROM municipality
    UNION ALL SELECT munid, pkey(short_raw) || ' COUNTY' FROM municipality WHERE official_raw ILIKE 'COUNTY OF%'
    UNION ALL SELECT munid, pkey(short_raw) || ' TOWNSHIP' FROM municipality WHERE official_raw ILIKE '%TOWNSHIP%'
) WHERE k <> '')
-- A key shared by two municipalities is ambiguous and not used.
QUALIFY count(*) OVER (PARTITION BY k) = 1
UNION ALL SELECT munid, pkey(a) FROM place_alias;

CREATE TABLE system AS
WITH src AS (
    SELECT dws, sample_date AS d, dws_name AS name, owner, category, phu, 1 AS pri FROM result
    UNION ALL SELECT dws, incident_date, dws_name, owner, category, phu, 2 FROM awqi WHERE dws IS NOT NULL
    UNION ALL SELECT dws, coalesce(closed, make_date(fy, 4, 1)), dws_name, owner, category, NULL, 3 FROM inspection WHERE dws IS NOT NULL
    UNION ALL SELECT dws, issued, dws_name, owner, category, NULL, 4 FROM orders WHERE dws IS NOT NULL
    UNION ALL SELECT dws, make_date(fy, 4, 1), dws_name, NULL, NULL, NULL, 5 FROM mrs
), mixed AS (
    -- Inspections, orders and ratings write names in mixed case; results in capitals.
    SELECT dws, regexp_replace(trim(arg_max(name, d)), '\s+', ' ', 'g') AS mixed_name FROM src
    WHERE pri >= 3 AND name IS NOT NULL AND name <> upper(name) GROUP BY 1
)
SELECT s.dws,
       regexp_replace(trim(arg_max(s.name, (s.pri = 1, s.d)) FILTER (s.name IS NOT NULL)), '\s+', ' ', 'g') AS name_caps,
       any_value(m.mixed_name) AS mixed_name,
       arg_max(s.owner, (s.pri = 1, s.d)) FILTER (s.owner IS NOT NULL) AS owner,
       arg_max(s.category, (s.pri = 1, s.d)) FILTER (s.category IN (SELECT code FROM category)) AS category,
       arg_max(s.phu, s.d) FILTER (s.phu IS NOT NULL) AS phu
FROM src s LEFT JOIN mixed m USING (dws)
GROUP BY s.dws
HAVING category IS NOT NULL;

CREATE TABLE system_place AS
WITH located AS (
    SELECT dws, municipality, 1 AS pri, fy AS d FROM mrs WHERE municipality IS NOT NULL
    UNION ALL SELECT dws, municipality, 2, year(incident_date) FROM awqi WHERE municipality IS NOT NULL
    UNION ALL SELECT dws, municipality, 2, year(issued) FROM orders WHERE municipality IS NOT NULL AND dws IS NOT NULL
), best AS (
    -- the rating file's location if there is one, else the name used most often
    SELECT dws, arg_max(municipality, (-pri, n, d)) AS place FROM (
        SELECT dws, municipality, pri, count(*) AS n, max(d) AS d FROM located GROUP BY ALL) GROUP BY 1
)
SELECT b.dws, b.place, 'located' AS how FROM best b
UNION ALL
SELECT s.dws, s.owner, 'owner' FROM system s
WHERE s.category IN ('LMRS', 'SMRS', 'LMNRS', 'SMNRS')
  AND regexp_matches(upper(s.owner), 'CORPORATION OF|^(THE\s+)?(TOWNSHIP|TOWN|CITY|VILLAGE|MUNICIPALITY)\s+OF')
  AND NOT regexp_matches(upper(s.owner), 'REGION|COUNTY OF|DISTRICT MUNICIPALITY|UNITED COUNTIES');

CREATE TABLE system_muni AS
SELECT dws, munid, CASE WHEN bool_or(how = 'located') THEN 'located' ELSE 'owner' END AS how,
       min(CASE how WHEN 'located' THEN 1 ELSE 2 END) AS rank
FROM system_place p JOIN muni_key k ON k.k = pkey(p.place) OR k.k = pkey2(p.place)
WHERE p.dws IN (SELECT dws FROM system)
GROUP BY dws, munid;

CREATE TABLE place_unmatched AS
SELECT p.place, p.how, count(*) AS systems FROM system_place p
WHERE p.dws IN (SELECT dws FROM system)
  AND NOT EXISTS (SELECT 1 FROM muni_key k WHERE k.k = pkey(p.place) OR k.k = pkey2(p.place))
  AND p.how = 'located'
GROUP BY ALL ORDER BY systems DESC;

CREATE TABLE convictions AS
WITH names AS (
    SELECT regexp_replace(upper(coalesce(mixed_name, name_caps)), '\s+', ' ', 'g') AS k, dws FROM system
    UNION SELECT regexp_replace(upper(name_caps), '\s+', ' ', 'g'), dws FROM system
), uniq AS (
    SELECT k, any_value(dws) AS dws FROM names GROUP BY k HAVING count(DISTINCT dws) = 1
)
SELECT c.*, u.dws
FROM conviction_raw c, meta_window w
LEFT JOIN uniq u ON u.k = regexp_replace(upper(trim(c.system_name)), '\s+', ' ', 'g')
WHERE coalesce(c.convicted, make_date(c.fy, 4, 1)) BETWEEN w.window_start AND w.data_through;

-- Municipal lead control strategies, matched to a municipality by name.
CREATE TABLE lead_strategy AS
SELECT k.munid, l.municipality AS name_in_file, l.identified, l.strategy, l.cc_status, l.lsl_status
FROM lead_raw_t l LEFT JOIN muni_key k ON k.k = pkey(l.municipality) OR k.k = pkey2(l.municipality)
WHERE k.munid IS NOT NULL
UNION ALL
-- "Hamilton, City of" -> "CITY OF HAMILTON", the boundary file's official name
-- (the short name alone is ambiguous).
SELECT m.munid, l.municipality, l.identified, l.strategy, l.cc_status, l.lsl_status
FROM lead_raw_t l
LEFT JOIN municipality m ON m.official_raw = upper(
    regexp_extract(l.municipality, ',\s*(?:the\s+)?(?:corporation of the\s+)?(?:separated\s+)?(.*)$$', 1, 'i')
    || ' ' || regexp_extract(l.municipality, '^([^,]+)', 1))
WHERE NOT EXISTS (SELECT 1 FROM muni_key k WHERE k.k = pkey(l.municipality) OR k.k = pkey2(l.municipality));

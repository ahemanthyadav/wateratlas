-- Postcode search: postcode (sihtnumber) -> the water systems that serve it.
--
-- Source: the Land Board's monthly extract of every current address in the
-- address data system (ADS) with its postcode (sihtnumbrid.csv: ADR_ID,
-- SIHTNUMBER, LAHIAADRESS, TAISAADRESS, VIITEPUNKT_X, VIITEPUNKT_Y in
-- L-EST97, X = easting). Postcodes are assigned by Omniva; ADS carries them.
-- Address texts are not kept: only counts per (postcode, settlement).
--
-- postcode_area     one row per (postcode, settlement unit): how many of the
--                   postcode's addresses lie in that settlement (point in the
--                   Land Board's settlement polygons). Apartment addresses
--                   count, so the count roughly follows dwellings.
-- postcode_target   one row per (postcode, water system), ranked:
--   direct    a register system whose area served names a settlement of the
--             postcode (same settlement and municipality), or names the whole
--             municipality (an area line with no settlement, e.g. "Tallinn",
--             "Viimsi vald, Harju maakond"); a line whose settlement part is
--             not a settlement unit (a street address) counts for the
--             municipality's settlement of the same name ("Võru linn").
--             Settlements with fewer than 3 of the postcode's addresses are
--             ignored (stray points). Ranked by the postcode's addresses in
--             the settlements the system names, then a named settlement
--             before a whole municipality, then by consumers.
--   fallback  when no system names any of the postcode's settlements: the
--             largest register systems in the municipality holding most of
--             the postcode's addresses (they may not reach the address).
-- Only register systems with consumers (consumers > 0 or not stated), and
-- not mineral-water bottling systems. At most ${max_targets} systems per
-- postcode, ${max_fallback} when they are fallbacks.

CREATE TEMP TABLE addr AS
SELECT SIHTNUMBER AS code, ST_Point(VIITEPUNKT_X::DOUBLE, VIITEPUNKT_Y::DOUBLE) AS pt
FROM read_csv('${postcodes}', delim = ';', header = true, all_varchar = true)
WHERE regexp_matches(SIHTNUMBER, '^\d{5}$$') AND try_cast(VIITEPUNKT_X AS DOUBLE) IS NOT NULL;

CREATE TEMP TABLE settlement_shape AS
SELECT ANIMI AS name, ONIMI AS municipality, geom
FROM ST_Read('${settlements}');

CREATE TABLE postcode_area AS
SELECT a.code, s.name AS settlement, s.municipality, count(*) AS n
FROM addr a JOIN settlement_shape s ON ST_Intersects(s.geom, a.pt)
GROUP BY ALL;

CREATE TABLE postcode_meta AS
SELECT (SELECT count(*) FROM addr) AS n_addr,
       (SELECT count(DISTINCT code) FROM addr) AS n_codes,
       (SELECT sum(n) FROM postcode_area) AS n_placed;

CREATE TEMP TABLE eligible AS
SELECT id, name, consumers, municipality FROM system_summary
WHERE in_register AND coalesce(consumers, 1) > 0 AND name NOT ILIKE '%mineraalvee%';

CREATE TEMP TABLE sys_cover AS
WITH a AS (
    SELECT id, unnest(string_split(areas, chr(10))) AS area FROM system_raw WHERE areas IS NOT NULL
), p AS (
    SELECT id, list_transform(string_split(area, ', '), lambda x: regexp_replace(trim(x), '^\d{5}\s+', '')) AS parts FROM a
), l AS (
    SELECT id,
           CASE WHEN parts[-1] LIKE '%maakond' THEN (CASE WHEN len(parts) >= 2 THEN parts[-2] END)
                ELSE parts[-1] END AS municipality,
           CASE WHEN parts[-1] LIKE '%maakond' AND len(parts) >= 3 THEN parts[-3]
                WHEN parts[-1] NOT LIKE '%maakond' AND len(parts) >= 2 THEN parts[-2] END AS settlement
    FROM p
)
SELECT DISTINCT l.id, l.municipality,
       CASE WHEN l.settlement IS NULL THEN NULL
            WHEN EXISTS (SELECT 1 FROM settlement s WHERE s.name = l.settlement AND s.municipality = l.municipality) THEN l.settlement
            ELSE l.municipality END AS settlement     -- street address: the town of the same name
FROM l
WHERE l.id IN (SELECT id FROM eligible) AND l.municipality IS NOT NULL;

CREATE TABLE postcode_target AS
WITH pa AS (
    SELECT *, n::DOUBLE / sum(n) OVER (PARTITION BY code) AS share FROM postcode_area
), direct AS (
    SELECT pa.code, c.id, sum(pa.n) AS n,
           CASE WHEN bool_and(c.settlement IS NULL) THEN any_value(pa.municipality)
                ELSE arg_max(pa.settlement, pa.n) FILTER (c.settlement IS NOT NULL) END AS place,
           bool_and(c.settlement IS NULL) AS whole_municipality
    FROM pa JOIN sys_cover c
      ON c.municipality = pa.municipality AND (c.settlement IS NULL OR c.settlement = pa.settlement)
    WHERE pa.n >= 3
    GROUP BY 1, 2
), main_mun AS (
    SELECT code, arg_max(municipality, n) AS municipality
    FROM (SELECT code, municipality, sum(n) AS n FROM postcode_area GROUP BY 1, 2) GROUP BY 1
), fallback AS (
    SELECT m.code, s.id, 0 AS n, m.municipality AS place
    FROM main_mun m JOIN eligible s ON s.municipality = m.municipality
    WHERE m.code NOT IN (SELECT code FROM direct)
), u AS (
    SELECT code, id, n, place, CASE WHEN whole_municipality THEN 'municipality' ELSE 'direct' END AS kind FROM direct
    UNION ALL
    SELECT code, id, n, place, 'fallback' FROM fallback
)
SELECT code, row_number() OVER (PARTITION BY code ORDER BY u.n DESC, u.kind = 'municipality', s.consumers DESC NULLS LAST, s.name) AS ord,
       u.id, s.name, s.consumers, u.place, u.kind
FROM u JOIN eligible s USING (id)
QUALIFY ord <= CASE WHEN u.kind = 'fallback' THEN ${max_fallback} ELSE ${max_targets} END;

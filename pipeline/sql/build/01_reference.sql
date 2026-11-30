-- Lookup tables and county shapes.

-- SDWIS dates are MM/DD/YYYY text; blank or malformed becomes NULL.
CREATE OR REPLACE MACRO us_date(s) AS try_strptime(s, '%m/%d/%Y')::DATE;

CREATE TABLE ref_code AS
SELECT VALUE_TYPE AS value_type, VALUE_CODE AS code, VALUE_DESCRIPTION AS description
FROM read_csv('${raw}/sdwa/SDWA_REF_CODE_VALUES.csv', all_varchar = true, header = true);

CREATE TABLE county AS
WITH pop AS (
    SELECT STATE || COUNTY AS fips, POPESTIMATE2024::BIGINT AS population
    FROM read_csv('${raw}/census/co-est2024-alldata.csv', all_varchar = true, encoding = 'latin-1')
    WHERE SUMLEV = '050'
)
SELECT s.GEOID AS fips, s.STATEFP AS state_fips, s.STUSPS AS state,
       s.STATE_NAME AS state_name, s.NAME AS name, s.NAMELSAD AS full_name,
       pop.population, s.ALAND::BIGINT AS land_m2, s.geom
FROM ST_Read('${raw}/census/cb_2023_us_county_20m.shp') s
LEFT JOIN pop ON pop.fips = s.GEOID;

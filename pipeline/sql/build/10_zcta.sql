-- ZIP Code Tabulation Areas (Census Gazetteer 2024): one interior point per ZCTA,
-- used only to place a ZIP typed into the search box. A ZCTA approximates a USPS
-- ZIP code area; PO-box-only and single-building ZIPs have no ZCTA.
CREATE TABLE zcta AS
SELECT trim(GEOID) AS zip,
       TRY_CAST(trim(INTPTLAT) AS DOUBLE) AS lat,
       -- the last column name carries trailing spaces in the Gazetteer file
       TRY_CAST(trim(COLUMNS('INTPTLONG.*')) AS DOUBLE) AS lon,
       TRY_CAST(ALAND AS BIGINT) AS aland
FROM read_csv('${raw}/census/2024_Gaz_zcta_national.txt', delim = '\t', header = true, all_varchar = true);

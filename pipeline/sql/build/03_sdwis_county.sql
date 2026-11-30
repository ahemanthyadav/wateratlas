-- Counties each system serves, as SDWIS reports them.
--
-- SDWIS gives a 3-digit county code but no state for it; the state comes from
-- the PWSID (see water_system.state). Special cases:
--   - Connecticut: SDWIS still uses the 8 old counties; the Census now uses 9
--     planning regions. Map through the towns each system serves.
--   - Virginia independent cities have no county row; the PWSID embeds the
--     city FIPS ('VA3810900' -> 51810 Virginia Beach).
--   - Renamed or split counties (Shannon SD, Wade Hampton AK, Valdez-Cordova AK).
CREATE TEMP TABLE sdwis_county AS
WITH geo AS (
    SELECT * FROM read_csv('${raw}/sdwa/SDWA_GEOGRAPHIC_AREAS.csv', all_varchar = true, header = true)
), cn AS (
    SELECT DISTINCT PWSID AS pwsid, ANSI_ENTITY_CODE AS county_code
    FROM geo
    WHERE AREA_TYPE_CODE = 'CN' AND ANSI_ENTITY_CODE IS NOT NULL AND PWSID NOT LIKE 'CT%'
), cand AS (
    SELECT cn.*, ws.mail_state,
           coalesce((SELECT state_fips FROM state WHERE state = substr(cn.pwsid, 1, 2)),
                    substr(cn.pwsid, 3, 2)) || cn.county_code AS raw_fips
    FROM cn LEFT JOIN water_system ws USING (pwsid)
), fixed AS (
    SELECT pwsid, county_code, mail_state,
           CASE raw_fips
                WHEN '46113' THEN '46102'      -- Shannon -> Oglala Lakota
                WHEN '02270' THEN '02158'      -- Wade Hampton -> Kusilvak
                WHEN '02261' THEN              -- Valdez-Cordova, split in 2019
                    CASE WHEN EXISTS (SELECT 1 FROM system_area a
                                      WHERE a.pwsid = cand.pwsid AND upper(a.city) IN
                                      ('VALDEZ', 'CORDOVA', 'WHITTIER', 'TATITLEK', 'CHENEGA BAY', 'CHENEGA'))
                         THEN '02063' ELSE '02066' END
                ELSE raw_fips END AS fips
    FROM cand
)
SELECT f.pwsid, coalesce(k1.fips, k2.fips) AS fips
FROM fixed f
LEFT JOIN county k1 ON k1.fips = f.fips
-- Last resort: the county code within the system's mailing state.
LEFT JOIN county k2 ON k1.fips IS NULL AND k2.state = f.mail_state
                   AND k2.fips = k2.state_fips || f.county_code
WHERE coalesce(k1.fips, k2.fips) IS NOT NULL
UNION
SELECT a.pwsid, '09' || t.COUNTYFP
FROM system_area a
JOIN ST_Read('${raw}/census/cb_2023_09_cousub_500k.shp') t ON upper(t.NAME) = upper(trim(a.city))
WHERE a.pwsid LIKE 'CT%' AND a.area_type = 'CT'
UNION
SELECT ws.pwsid, k.fips
FROM water_system ws JOIN county k ON k.fips = '51' || substr(ws.pwsid, 4, 3)
WHERE ws.pwsid LIKE 'VA%'
  AND ws.pwsid NOT IN (SELECT PWSID FROM geo WHERE AREA_TYPE_CODE = 'CN');

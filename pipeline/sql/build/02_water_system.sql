-- One row per public water system, active or not.
CREATE TABLE water_system AS
SELECT PWSID AS pwsid, PWS_NAME AS name,
       PWS_TYPE_CODE AS type,               -- CWS / NTNCWS / TNCWS
       PWS_ACTIVITY_CODE AS activity,       -- A = active
       PWS_ACTIVITY_CODE = 'A' AS is_active,
       -- The state a system belongs to is in its id: 'TX1700336' -> TX. Tribal and
       -- EPA-run ids ('084690479', 'NN0400123') carry the state FIPS in digits 3-4.
       coalesce((SELECT state FROM state WHERE state = substr(PWSID, 1, 2)),
                (SELECT state FROM state WHERE state_fips = substr(PWSID, 3, 2))) AS state,
       PRIMACY_AGENCY_CODE AS primacy_agency, EPA_REGION AS epa_region,
       PRIMARY_SOURCE_CODE AS primary_source, GW_SW_CODE AS gw_sw,
       OWNER_TYPE_CODE AS owner_type,
       TRY_CAST(POPULATION_SERVED_COUNT AS BIGINT) AS population_served,
       POP_CAT_5_CODE AS pop_cat,           -- 1 <=500, 2 <=3,300, 3 <=10,000, 4 <=100,000, 5 larger
       TRY_CAST(SERVICE_CONNECTIONS_COUNT AS BIGINT) AS service_connections,
       IS_WHOLESALER_IND = 'Y' AS is_wholesaler,
       IS_SCHOOL_OR_DAYCARE_IND = 'Y' AS is_school_or_daycare,
       ORG_NAME AS org_name, PHONE_NUMBER AS phone, EMAIL_ADDR AS email,
       CITY_NAME AS mail_city, STATE_CODE AS mail_state, ZIP_CODE AS mail_zip,
       us_date(PWS_DEACTIVATION_DATE) AS deactivation_date,
       us_date(FIRST_REPORTED_DATE) AS first_reported,
       us_date(LAST_REPORTED_DATE) AS last_reported,
       SUBMISSIONYEARQUARTER AS sdwis_quarter
FROM read_csv('${raw}/sdwa/SDWA_PUB_WATER_SYSTEMS.csv', all_varchar = true, header = true);

-- Cities, ZIP codes and tribal areas a system reports serving (not counties).
CREATE TABLE system_area AS
SELECT DISTINCT PWSID AS pwsid, AREA_TYPE_CODE AS area_type,
       CITY_SERVED AS city, ZIP_CODE_SERVED AS zip, STATE_SERVED AS state,
       TRIBAL_CODE AS tribal_code
FROM read_csv('${raw}/sdwa/SDWA_GEOGRAPHIC_AREAS.csv', all_varchar = true, header = true)
WHERE AREA_TYPE_CODE <> 'CN';

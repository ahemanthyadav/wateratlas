-- Wells, intakes, treatment plants and purchase connections.
CREATE TABLE facility AS
SELECT PWSID AS pwsid, FACILITY_ID AS facility_id, FACILITY_NAME AS name,
       FACILITY_TYPE_CODE AS type, FACILITY_ACTIVITY_CODE = 'A' AS is_active,
       IS_SOURCE_IND = 'Y' AS is_source, WATER_TYPE_CODE AS water_type,
       AVAILABILITY_CODE AS availability,
       SELLER_PWSID AS seller_pwsid, SELLER_PWS_NAME AS seller_name,
       IS_SOURCE_TREATED_IND = 'Y' AS is_source_treated
FROM read_csv('${raw}/sdwa/SDWA_FACILITIES.csv', all_varchar = true, header = true);

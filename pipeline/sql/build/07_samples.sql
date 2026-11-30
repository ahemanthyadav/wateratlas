-- Lead and copper 90th-percentile results.
CREATE TABLE lead_copper_sample AS
SELECT PWSID AS pwsid, SAMPLE_ID AS sample_id,
       CONTAMINANT_CODE AS contaminant,      -- PB90 / CU90
       us_date(SAMPLING_START_DATE) AS start_date,
       us_date(SAMPLING_END_DATE) AS end_date,
       RESULT_SIGN_CODE AS sign,
       TRY_CAST(SAMPLE_MEASURE AS DOUBLE) AS measure, UNIT_OF_MEASURE AS unit
FROM read_csv('${raw}/sdwa/SDWA_LCR_SAMPLES.csv', all_varchar = true, header = true);

-- UCMR 5: PFAS and lithium.
CREATE TABLE ucmr5_result AS
SELECT PWSID AS pwsid, FacilityID AS facility_id, FacilityName AS facility_name,
       SamplePointID AS sample_point_id, SamplePointType AS sample_point_type,
       us_date(CollectionDate) AS collection_date,
       SampleID AS sample_id, Contaminant AS contaminant,
       TRY_CAST(MRL AS DOUBLE) AS mrl, Units AS unit,
       AnalyticalResultsSign AS sign,
       TRY_CAST(AnalyticalResultValue AS DOUBLE) AS value,  -- NULL = below reporting level
       AnalyticalResultsSign = '=' AS detected
FROM read_csv('${raw}/ucmr5/UCMR5_All.txt', delim = '\t', header = true,
              all_varchar = true, encoding = 'latin-1', quote = '');

CREATE TABLE system_zip AS
SELECT DISTINCT pwsid, zip, source FROM (
    SELECT PWSID AS pwsid, ZIPCODE AS zip, 'ucmr5' AS source
    FROM read_csv('${raw}/ucmr5/UCMR5_ZIPCodes.txt', delim = '\t', header = true,
                  all_varchar = true, encoding = 'latin-1')
    UNION ALL
    SELECT pwsid, substr(zip, 1, 5), 'sdwis' FROM system_area
    WHERE area_type = 'ZC' AND zip IS NOT NULL);

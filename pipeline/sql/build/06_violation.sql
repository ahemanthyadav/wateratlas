-- The raw file has one row per violation x enforcement action. Collapse to one
-- row per violation and keep the enforcement history as counts.
CREATE TABLE violation AS
SELECT PWSID AS pwsid, VIOLATION_ID AS violation_id,
       any_value(VIOLATION_CODE) AS violation_code,
       any_value(VIOLATION_CATEGORY_CODE) AS category,
       any_value(IS_HEALTH_BASED_IND) = 'Y' AS is_health_based,
       any_value(CONTAMINANT_CODE) AS contaminant_code,
       any_value(RULE_CODE) AS rule_code,
       any_value(RULE_FAMILY_CODE) AS rule_family_code,
       any_value(VIOLATION_STATUS) AS status,
       any_value(IS_MAJOR_VIOL_IND) = 'Y' AS is_major,
       any_value(PUBLIC_NOTIFICATION_TIER) AS public_notification_tier,
       any_value(TRY_CAST(VIOL_MEASURE AS DOUBLE)) AS measure,
       any_value(UNIT_OF_MEASURE) AS unit,
       any_value(FEDERAL_MCL) AS federal_mcl,
       any_value(us_date(NON_COMPL_PER_BEGIN_DATE)) AS begin_date,
       any_value(us_date(NON_COMPL_PER_END_DATE)) AS end_date,
       any_value(us_date(CALCULATED_RTC_DATE)) AS returned_to_compliance_date,
       min(us_date(VIOL_FIRST_REPORTED_DATE)) AS first_reported,
       count(ENFORCEMENT_ID) AS enforcement_actions,
       count(ENFORCEMENT_ID) FILTER (ENF_ACTION_CATEGORY = 'Formal') AS formal_enforcement_actions,
       max(us_date(ENFORCEMENT_DATE)) AS last_enforcement_date
FROM read_csv('${raw}/sdwa/SDWA_VIOLATIONS_ENFORCEMENT.csv', all_varchar = true, header = true)
GROUP BY PWSID, VIOLATION_ID;

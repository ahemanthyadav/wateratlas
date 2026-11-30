-- Load the two unit-record files of the Drinking Water Regulation Report (DWRR)
-- for one reporting year (calendar year ${year}), from the CSV zip published on
-- data.govt.nz by the Water Services Authority – Taumata Arowai.
--
--   supply_raw  "Supply Summary - supply release data": every registered supply
--               (Part I of the report): register details, treatment barriers,
--               notifications and consumer advisories.
--   rules_raw   "Detailed Data - DWQAR release data": council- and
--               government-owned supplies only (Parts II–III): self-reported
--               performance against the Drinking Water Quality Assurance Rules
--               and source-water sample counts. The file pads itself with empty
--               rows to the length of the summary; those are dropped.
--
-- Column names are mapped explicitly so a renamed column fails here, loudly.

CREATE OR REPLACE TABLE supply_raw AS
SELECT
    trim("Supply ID")                                         AS id,
    trim("Supply Name")                                       AS name,
    trim("Supply Type")                                       AS supply_type,
    trim("Supplier Name")                                     AS supplier,
    trim("Supplier category")                                 AS category,
    TRY_CAST(nullif(trim("Supply Population"), 'NULL') AS INTEGER) AS pop,
    trim("Region")                                            AS region_raw,
    trim("Compliance Pathway Description")                    AS pathway,
    trim("Protozoa Barrier")                                  AS protozoa_barrier,
    trim("Bacterial Treatment")                               AS bacteria_barrier,
    trim("Residual Disinfection")                             AS residual_barrier,
    trim("DWSP Lodged")                                       AS dwsp,
    "Supplier notifications received for maybe or is unsafe water"::INTEGER   AS n_sup_unsafe,
    "Supplier notifications received for MAV exceedance"::INTEGER             AS n_sup_mav,
    "Laboratory notifications received for bacterial MAV exceedance"::INTEGER AS n_lab_ecoli,
    "Laboratory notifications received for chemical MAV exceedance"::INTEGER  AS n_lab_chem,
    "Aluminium MAV exceeded"::INTEGER                         AS n_aluminium,
    "Arsenic MAV exceeded"::INTEGER                           AS n_arsenic,
    "Lead MAV exceeded"::INTEGER                              AS n_lead,
    "Manganese MAV exceeded"::INTEGER                         AS n_manganese,
    "Chlorine MAV exceeded"::INTEGER                          AS n_chlorine,
    "Nitrate MAV exceeded"::INTEGER                           AS n_nitrate,
    "Disinfection by-product MAV exceeded"::INTEGER           AS n_dbp,
    "Temporary consumer advisory active in ${year}"::INTEGER  AS tmp_n,
    "Temporary Consumer Advisory Category is Boil Water"::INTEGER     AS tmp_boil,
    "Temporary Consumer Advisory Category is Do Not Drink"::INTEGER   AS tmp_dnd,
    "Temporary Consumer Advisory Category is Do Not Use"::INTEGER     AS tmp_dnu,
    "Temporary Consumer Advisory Category is Informational Notice"::INTEGER AS tmp_info,
    "Long-term consumer advisory active in ${year}"::INTEGER  AS lt_n,
    "Long-term Consumer Advisory Category is Boil Water"::INTEGER     AS lt_boil,
    "Long-term Consumer Advisory Category is Do Not Drink"::INTEGER   AS lt_dnd,
    "Long-term Consumer Advisory Category is Do Not Use"::INTEGER     AS lt_dnu,
    "Long-term Consumer Advisory Category is Informational Notice"::INTEGER AS lt_info,
    "Long-term consumer advisory active at end of ${year}"::INTEGER   AS lt_end,
    "Days with active consumer advisory in ${year}"::INTEGER  AS advisory_days
FROM read_csv('${summary}', all_varchar = true, header = true);

CREATE OR REPLACE TABLE rules_raw AS
SELECT
    trim("Supply ID")                                          AS id,
    trim("Source Water Monitoring Performance")                AS r_source,
    trim("Cyanobacteria Risk Assessment Performance")          AS r_cyano,
    trim("Bacterial Treatment Performance")                    AS r_bacteria,
    trim("Protozoa Treatment Performance")                     AS r_protozoa,
    trim("Treatment for Small and Medium Supplies Performance") AS r_small,
    trim("Treatment Chemical Performance")                     AS r_treat_chem,
    trim("Distribution Zone Chemical Monitoring Performance")  AS r_dz_chem,
    trim("Distribution Microbiological Monitoring Performance") AS r_dz_micro,
    trim("Distribution Safety Assurance Performance")          AS r_dz_safety,
    trim("Residual Disinfection Performance")                  AS r_residual,
    "Cyanobacteria Risk Assessment - Low"::INTEGER             AS cyano_low,
    "Cyanobacteria Risk Assessment - Medium"::INTEGER          AS cyano_medium,
    "Cyanobacteria Risk Assessment - High"::INTEGER            AS cyano_high,
    "Cyanobacteria Risk Assessment - No Risk"::INTEGER         AS cyano_none,
    "Sources with Continuous Monitoring"::INTEGER              AS sources_continuous,
    "E. coli Source Water Samples Received - 0 or <1"::INTEGER AS src_ecoli_nd,
    "E. coli Source Water Samples Received - 1 to 10"::INTEGER AS src_ecoli_1_10,
    "E. coli Source Water Samples Received - 11 to 100"::INTEGER AS src_ecoli_11_100,
    "E. coli Source Water Samples Received - over 100"::INTEGER AS src_ecoli_100,
    "Total E. coli Source Water Samples Received"::INTEGER     AS src_ecoli_n,
    "Arsenic Source Water Samples Received - Not Detected"::INTEGER AS src_as_nd,
    "Arsenic Source Water Samples Received below 10% of MAV"::INTEGER AS src_as_lt10,
    "Arsenic Source Water Samples Received between 10-50% of MAV"::INTEGER AS src_as_10_50,
    "Arsenic Source Water Samples Received between 50-100% of MAV"::INTEGER AS src_as_50_100,
    "Arsenic Source Water Samples Received over 100% of MAV"::INTEGER AS src_as_over,
    "Total Arsenic Source Water Samples Received"::INTEGER     AS src_as_n,
    "Nitrate Source Water Samples Received - Not Detected"::INTEGER AS src_no3_nd,
    "Nitrate Source Water Samples Received below 10% of MAV"::INTEGER AS src_no3_lt10,
    "Nitrate Source Water Samples Received between 10-50% of MAV"::INTEGER AS src_no3_10_50,
    "Nitrate Source Water Samples Received between 50-100% of MAV"::INTEGER AS src_no3_50_100,
    "Nitrate Source Water Samples Received over 100% of MAV"::INTEGER AS src_no3_over,
    "Total Nitrate Source Water Samples Received"::INTEGER     AS src_no3_n
FROM read_csv('${rules}', all_varchar = true, header = true)
WHERE nullif(trim("Supply ID"), '') IS NOT NULL;

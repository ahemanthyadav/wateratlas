-- Measured levels from routine compliance testing: EPA Six-Year Review 4,
-- samples collected 2012-2019. This is the only national release of actual
-- test results for regulated contaminants; it is old, and every place it is
-- shown must carry its dates.
--
-- One row per system x analyte x year. Non-detects count as zero in the
-- average (the usual convention for a "typical level"), so avg_value can be
-- below the lab's reporting limit. Values are converted to the display unit.

CREATE TABLE analyte AS
SELECT * FROM (VALUES
    -- code,  key,           explainer slug,            name,                       unit,   divide by, legal limit (display unit)
    ('1005', 'arsenic',     'arsenic',                 'Arsenic',                   'ppb',   1.0,     10.0),
    ('1040', 'nitrate',     'nitrate',                 'Nitrate',                   'mg/L',  1000.0,  10.0),
    ('1025', 'fluoride',    'fluoride',                'Fluoride',                  'mg/L',  1000.0,  4.0),
    ('2950', 'tthm',        'disinfection-byproducts', 'Trihalomethanes (TTHM)',    'ppb',   1.0,     80.0),
    ('2456', 'haa5',        'disinfection-byproducts', 'Haloacetic acids (HAA5)',   'ppb',   1.0,     60.0),
    ('4010', 'radium',      'radionuclides',           'Radium (226 + 228)',        'pCi/L', 1.0,     5.0),
    ('4006', 'uranium',     'radionuclides',           'Uranium',                   'ppb',   1.0,     30.0),
    ('4000', 'gross_alpha', 'radionuclides',           'Alpha particles',           'pCi/L', 1.0,     15.0)
) AS t(code, key, slug, name, unit, divisor, limit_value);

CREATE TABLE measured_level AS
WITH raw AS (
    SELECT ANALYTE_CODE AS code, PWSID AS pwsid, DETECT = '1' AS detected,
           TRY_CAST(VALUE AS DOUBLE) AS value,
           try_strptime(SAMPLE_COLLECTION_DATE, '%d-%b-%y')::DATE AS d
    FROM read_csv([
            '${raw}/syr4/SUMMARY_ANALYTE_ARSENIC.txt',
            '${raw}/syr4/SUMMARY_ANALYTE_NITRATE.txt',
            '${raw}/syr4/SUMMARY_ANALYTE_FLUORIDE.txt',
            '${raw}/syr4/SUMMARY_ANALYTE_COMBINED_RADIUM_226_228.txt',
            '${raw}/syr4/SUMMARY_ANALYTE_COMBINED_URANIUM.txt',
            '${raw}/syr4/SUMMARY_ANALYTE_GROSS_ALPHA_EXCL_RADON_U.txt',
            '${raw}/syr4/SYR4_THMs/TOTAL TRIHALOMETHANES (TTHM).txt',
            '${raw}/syr4/SYR4_HAAs/HALOACETIC ACIDS (HAA5).txt'],
         delim = '\t', header = true, all_varchar = true, quote = '"', ignore_errors = true)
)
SELECT r.pwsid, a.key AS analyte, year(r.d) AS year,
       count(*) AS n,
       count(*) FILTER (r.detected AND r.value > 0) AS n_detect,
       -- Radioactivity counts can come out slightly negative; floor them at zero.
       avg(CASE WHEN r.detected THEN greatest(coalesce(r.value, 0), 0) ELSE 0 END) / a.divisor AS avg_value,
       max(CASE WHEN r.detected THEN greatest(r.value, 0) END) / a.divisor AS max_value
FROM raw r JOIN analyte a USING (code)
WHERE r.d BETWEEN DATE '2012-01-01' AND DATE '2019-12-31'
GROUP BY r.pwsid, a.key, year(r.d), a.divisor;

CREATE INDEX idx_ml_pws ON measured_level (pwsid);

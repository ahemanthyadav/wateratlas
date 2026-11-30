-- Slovenia: load the long tables written by pipeline/intl/si.py from the yearly MPV
-- spreadsheets. sample_raw: one row per sample; result_raw: one row per non-empty value.

CREATE OR REPLACE TABLE sample_raw AS
SELECT * FROM read_csv('${samples}', header = true, all_varchar = true);

CREATE OR REPLACE TABLE result_raw AS
SELECT * FROM read_csv('${results}', header = true, all_varchar = true);

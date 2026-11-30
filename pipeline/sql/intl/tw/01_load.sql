-- sample_raw: every row of every dated snapshot of MOENV DWS_P_28 (one row per
-- sample x parameter), newest snapshot first. The API keeps a rolling window of
-- about 2.5 years, so older samples survive only in older snapshots: reading all
-- of them is what makes the history grow.
-- raw: one row per (ckid, itemid), from the newest snapshot that has it.
-- Dates are ROC-calendar strings in two formats, "1150223" and "112.07.03"
-- (year + 1911).

CREATE TABLE sample_raw AS
SELECT *, regexp_extract(filename, '(\d{4}-\d{2}-\d{2})', 1)::DATE AS snap
FROM read_csv(${files}, all_varchar = true, filename = true, header = true);

CREATE TABLE raw AS
SELECT trim(ckid) AS ckid, trim(county) AS county, trim(township) AS township,
       trim(address) AS address, trim(plant) AS plant,
       CASE WHEN ckdate LIKE '%.%'
            THEN make_date(split_part(ckdate, '.', 1)::INT + 1911, split_part(ckdate, '.', 2)::INT, split_part(ckdate, '.', 3)::INT)
            ELSE make_date(left(ckdate, length(ckdate) - 4)::INT + 1911, substr(ckdate, length(ckdate) - 3, 2)::INT, right(ckdate, 2)::INT)
       END AS date,
       trim(itemid) AS itemid, trim(item) AS item, trim(itemval) AS itemval, nullif(trim(standards), '') AS standards,
       snap
FROM sample_raw
QUALIFY row_number() OVER (PARTITION BY trim(ckid), trim(itemid) ORDER BY snap DESC) = 1;

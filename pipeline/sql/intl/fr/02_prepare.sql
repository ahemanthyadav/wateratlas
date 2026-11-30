-- The time window, the samples inside it, the parameter groups, and the
-- reference tables for communes, départements and regions.
--
-- Window: from 1 January of (latest year − 3) to the latest sample date. Four
-- calendar files (three full years plus the current one). Three years is the
-- shortest span in which most small zones get the less frequent analyses:
-- pesticides, metals, PFAS are tested far less often than bacteria in small
-- zones (in this data about a third of zones have no total-pesticides result in
-- any single year, but most have one within the window).
-- data_through is the latest sample date on or before the build date; a few
-- samples carry impossible future dates and are dropped.

CREATE TABLE meta_window AS
WITH d AS (SELECT max(dateprel) FILTER (dateprel <= DATE '${built}') AS data_through FROM plv_raw)
SELECT DATE '${built}' AS built, data_through,
       make_date(year(data_through) - 3, 1, 1) AS window_start,
       data_through - INTERVAL 12 MONTH AS recent_start
FROM d;

-- One row per (sample, zone). The same sample can appear in two yearly files
-- after a back-fill; keep one copy.
CREATE TABLE sample AS
SELECT * EXCLUDE (rn) FROM (
    SELECT p.*, row_number() OVER (PARTITION BY referenceprel, cdreseau ORDER BY year DESC) rn
    FROM plv_raw p, meta_window w
    WHERE p.dateprel BETWEEN w.window_start AND w.data_through
) WHERE rn = 1;

-- Parameter groups for the "what's in the water" cards. The headline
-- parameter of each group is the one whose latest value the card shows.
-- Pesticides: every parameter whose legal limit is the 0.1 µg/L (or 0.03 µg/L
-- for aldrin, dieldrin, heptachlor and its epoxide) pesticide limit, minus the
-- non-pesticides that share it, plus the two sums.
CREATE TABLE param AS
WITH p AS (
    SELECT cdparametre, any_value(name ORDER BY year DESC) AS name,
           mode(limitequal) AS limitequal, mode(unit) AS unit
    FROM result_raw GROUP BY cdparametre
)
SELECT *,
    CASE
      WHEN cdparametre = '1382' THEN 'lead'
      WHEN cdparametre = '8847' THEN 'pfas'
      WHEN cdparametre IN ('1340', '1339', '6374') THEN 'nitrate'
      WHEN cdparametre = '1369' THEN 'arsenic'
      WHEN cdparametre IN ('1449', '6455') THEN 'bacteria'
      WHEN cdparametre IN ('2036', '1135', '1167', '1158', '1122', '1752', '1735', '1751', '9064') THEN 'byproducts'
      WHEN cdparametre IN ('6276', '6282', '6283') THEN 'pesticides'
      WHEN replace(limitequal, ',', '.') IN ('<=0.1 µg/L', '<=0.03 µg/L')
           AND cdparametre NOT IN ('8847', '1457', '1494', '1115', '1116', '1117', '1118', '1204', '2033')
           THEN 'pesticides'
      WHEN limitequal IS NOT NULL THEN 'other'
    END AS grp,
    cdparametre IN ('1382', '8847', '1340', '1369', '1449', '2036', '6276') AS headline
FROM p;

-- Results of the window's samples, with their limit and reference parsed.
-- Limits are written "<=X unit" or ">=X et <=Y unit"; the decimal separator is
-- either a comma or a point. valtraduite turns "<X" and "N.D." into 0, so a
-- non-detect never fails.
CREATE MACRO fr_hi(s) AS try_cast(replace(regexp_extract(s, '<=\s*(-?[0-9]+(?:[.,][0-9]+)?)', 1), ',', '.') AS DOUBLE);
CREATE MACRO fr_lo(s) AS try_cast(replace(regexp_extract(s, '>=\s*(-?[0-9]+(?:[.,][0-9]+)?)', 1), ',', '.') AS DOUBLE);

CREATE TABLE result AS
SELECT r.referenceprel, r.cdparametre, r.param, r.name, r.insitu, r.rq, r.unit,
       r.limitequal, r.refqual, r.value,
       r.value IS NOT NULL AND (r.value > fr_hi(r.limitequal) OR r.value < fr_lo(r.limitequal)) AS over_lim,
       r.value IS NOT NULL AND (r.value > fr_hi(r.refqual) OR r.value < fr_lo(r.refqual)) AS over_ref,
       r.unit ILIKE '%100m%' AS micro
FROM result_raw r
SEMI JOIN (SELECT DISTINCT referenceprel FROM sample) USING (referenceprel);

-- Reference tables (INSEE codes, legal populations).
CREATE TABLE region AS SELECT code, nom AS name FROM read_json('${regions}');
CREATE TABLE departement AS SELECT code, nom AS name, codeRegion AS region FROM read_json('${departements}');
CREATE TABLE commune_ref AS
SELECT code, nom AS name, population AS pop, codeDepartement AS dept, codeRegion AS region
FROM read_json('${communes}');
-- Former communes merged into another (communes déléguées / associées) still
-- appear in the links; they get their parent's département, no population.
CREATE TABLE commune_old AS
SELECT DISTINCT ON (d.code) d.code, d.nom AS name, c.dept, c.region
FROM read_json('${deleguees}') d JOIN commune_ref c ON c.code = d.chefLieu;

-- Commune <-> zone links: each zone's links from the latest year it appears in.
CREATE TABLE zone_commune AS
WITH latest AS (SELECT cdreseau, max(year) AS year FROM com_udi_raw WHERE year >= ${first_year} GROUP BY 1)
SELECT c.cdreseau, c.insee, any_value(c.commune) AS commune, any_value(c.nomreseau) AS nomreseau,
       string_agg(DISTINCT c.quartier, '; ' ORDER BY c.quartier) AS quartiers, max(c.year) AS year
FROM com_udi_raw c JOIN latest USING (cdreseau, year)
GROUP BY 1, 2;

CREATE TABLE meta_counts AS
SELECT (SELECT count(DISTINCT referenceprel) FROM sample) AS n_samples,
       (SELECT count(*) FROM result) AS n_results;

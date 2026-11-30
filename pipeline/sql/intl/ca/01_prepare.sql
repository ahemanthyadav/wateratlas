-- The time window, typed copies of the ministry's workbooks, and the municipal
-- boundaries.
--
-- Window: the last ${last_fy} - ${first_fy} + 1 fiscal years in the files (Ontario's
-- fiscal year runs 1 April to 31 March), so window_start is 1 April ${first_fy}
-- and data_through is 31 March of the year after ${last_fy}. "Recent" is the latest
-- fiscal year alone (recent_start .. data_through). The files come out about
-- eight months after a fiscal year ends, so the data is always that old.
--
-- Dates in the workbooks are Excel serial numbers (days since 1899-12-30, with
-- a time fraction) or, in a few cells, ISO text.

CREATE MACRO xdate(x) AS coalesce(
    TRY_CAST(x AS DATE),
    TRY_CAST(TRY_CAST(x AS TIMESTAMP) AS DATE),
    DATE '1899-12-30' + TRY_CAST(floor(TRY_CAST(x AS DOUBLE)) AS INTEGER));

CREATE TABLE meta_window AS
SELECT DATE '${built}' AS built, ${first_fy} AS first_fy, ${last_fy} AS last_fy,
       make_date(${first_fy}, 4, 1) AS window_start,
       make_date(${last_fy}, 4, 1) AS recent_start,
       make_date(${last_fy} + 1, 3, 31) AS data_through;

-- Categories of drinking-water system under O. Reg. 170/03. Schools and
-- child-care centres (O. Reg. 243/07: lead in the building's own plumbing) are
-- not drinking-water systems in this sense and are kept out of the reports.
CREATE TABLE category AS
SELECT * FROM (VALUES
    ('LMRS',   'Large municipal residential',          1, true),
    ('SMRS',   'Small municipal residential',          2, true),
    ('NMYRRS', 'Non-municipal year-round residential', 3, true),
    ('NMSRS',  'Non-municipal seasonal residential',   4, true),
    ('LMNRS',  'Large municipal non-residential',      5, false),
    ('SMNRS',  'Small municipal non-residential',      6, false),
    ('LNMNRS', 'Large non-municipal non-residential',  7, false),
    ('SNMNRS', 'Small non-municipal non-residential',  8, false)
) t(code, name, category_order, residential);

-- Every Reg 170/03 test result in the window. Rows whose qualifier starts with
-- "ND" carry no usable result (the lab code says why: sample too old, overgrown
-- plate, …) and are dropped; they are counted in meta_counts.
--   value_std   the result in the unit of the standard (µg/L -> mg/L), so it
--               can be compared with lim_value;
--   over        the ministry's own exceedance flag (Exceedance = 'Y');
--   health      the parameter has a standard and is not total coliform.
--               O. Reg. 169/03 sets total coliforms at "not detectable" too,
--               but the site treats them as an indicator (as the EU directive
--               used for the other countries does; see 04_system_summary.sql);
--   plumbing    a lead sample from household (or other building) plumbing.
CREATE TABLE result_all AS
SELECT t.fy, t.dws, t.dws_name, t.owner, t.regulation, t.category, t.phu,
       xdate(t.sample_date) AS sample_date, t.sample_type, t.location, t.param,
       t.result AS result_raw, TRY_CAST(t.result AS DOUBLE) AS value, upper(t.unit) AS unit,
       nullif(trim(t.lim), '') AS lim,
       TRY_CAST(regexp_extract(trim(t.lim), '^([0-9.]+)', 1) AS DOUBLE) AS lim_value,
       upper(regexp_extract(trim(t.lim), '^[0-9.]+\s*(.*)$$', 1)) AS lim_unit,
       coalesce(t.exceedance = 'Y', false) AS over,
       t.pgroup, t.record_id, t.qualifier
FROM test_raw t;

CREATE TABLE result AS
SELECT r.* EXCLUDE (result_raw),
       CASE WHEN r.unit = 'UG/L' AND r.lim_unit = 'MG/L' THEN r.value / 1000 ELSE r.value END AS value_std,
       CASE WHEN r.unit IN ('UG/L', 'MG/L') AND r.lim_unit = 'MG/L' THEN 'conc'
            WHEN r.unit LIKE '%/100ML' THEN 'micro' ELSE 'other' END AS unit_kind,
       -- What the lab reported, as text: "<0.1" below the detection limit,
       -- "present"/"absent" for presence-absence tests.
       CASE WHEN r.unit = 'P/A/100ML' THEN CASE WHEN r.over THEN 'present' ELSE 'absent' END
            WHEN r.qualifier IN ('<MDL', '<RDL', '<') THEN '<' || r.result_raw
            WHEN r.qualifier = '>' THEN '>' || r.result_raw
            ELSE r.result_raw END AS result_text,
       r.lim IS NOT NULL AND r.param <> 'Total coliform' AS health,
       r.param = 'Lead' AND r.sample_type ILIKE 'PLUMBING%' AS plumbing,
       CASE
         WHEN r.param = 'Lead' THEN 'lead'
         WHEN r.param = 'Escherichia Coli' THEN 'bacteria'
         WHEN r.param = 'Total coliform' THEN 'coliform'
         WHEN r.param ILIKE 'nitrate%' OR r.param ILIKE 'nitrite%' THEN 'nitrate'
         WHEN r.param = 'Arsenic' THEN 'arsenic'
         WHEN r.param IN ('Trihalomethanes (total)', 'Total Haloacetic acids', 'Bromate', 'Chlorate', 'Chlorite',
                          'N-Nitrosodimethylamine (NDMA)') THEN 'byproducts'
         WHEN r.pgroup = 'ORGANIC CHEMICAL' THEN 'organics'
         WHEN r.lim IS NOT NULL THEN 'other'
       END AS grp
FROM result_all r, meta_window w
WHERE r.regulation = 'Reg 170/03'
  AND coalesce(r.qualifier, '') NOT LIKE 'ND%'
  AND r.sample_date BETWEEN w.window_start AND w.data_through;

-- Schools and child-care centres: counted for the country page only.
CREATE TABLE result_243 AS
SELECT dws, category, param, over, sample_date FROM result_all WHERE regulation = 'Reg 243/07';

-- Adverse water quality incidents (AWQIs) reported by systems. bwa: the incident
-- is recorded as a boil-water advisory.
CREATE TABLE awqi AS
SELECT DISTINCT a.dws, a.category, a.dws_name, a.owner, a.municipality, a.phu, a.notification,
       xdate(a.incident_date) AS incident_date, xdate(a.resolved_date) AS resolved_date,
       a.param, a.pgroup, upper(a.param) = 'BWA' AS bwa
FROM awqi_raw a, meta_window w
WHERE a.category IN (SELECT code FROM category)
  -- Older files label school and child-care facilities "SMNRS"; their numbers
  -- are the ones with Reg 243/07 results.
  AND a.dws NOT IN (SELECT dws FROM result_all WHERE regulation = 'Reg 243/07')
  AND xdate(a.incident_date) BETWEEN w.window_start AND w.data_through;

-- Orders (Provincial Officer's and Director's orders) issued to systems.
-- recent: issued in the latest fiscal year.
CREATE TABLE orders AS
SELECT o.dws, o.municipality, o.category, o.dws_name, o.owner, o.operator,
       o.summary, regexp_replace(trim(o.order_type), '\s+', ' ', 'g') AS order_type, o.status,
       o.directors ILIKE 'Y%' AS directors,
       coalesce(xdate(o.issued), make_date(o.fy, 4, 1)) AS issued,
       coalesce(xdate(o.issued), make_date(o.fy, 4, 1)) >= w.recent_start AS recent
FROM orders_raw o, meta_window w
WHERE o.dws IS NOT NULL OR o.dws_name IS NOT NULL;

-- Inspections: the rating is a share (0..1) for municipal residential systems;
-- other systems get "NA" and only a count of confirmed deficiencies.
CREATE TABLE inspection AS
SELECT i.dws, i.fy, i.dws_name, i.owner, i.operator, i.category, i.insp_type,
       xdate(i.closed) AS closed, TRY_CAST(i.rating AS DOUBLE) AS rating,
       TRY_CAST(i.deficiencies AS INTEGER) AS deficiencies
FROM inspections_raw i
WHERE i.category IN (SELECT code FROM category);

CREATE TABLE mrs AS
SELECT fy, dws, dws_name, municipality, TRY_CAST(rating AS DOUBLE) AS rating FROM mrs_raw WHERE dws IS NOT NULL;

-- Convictions name the system but give no system number; matched in 02_place.sql.
CREATE TABLE conviction_raw AS
SELECT fy, system_name, category, synopsis, xdate(charged) AS charged, xdate(convicted) AS convicted,
       TRY_CAST(replace(replace(fine, '$$', ''), ',', '') AS DOUBLE) AS fine
FROM convictions_raw WHERE system_name IS NOT NULL;

CREATE TABLE lead_raw_t AS
SELECT municipality, xdate(identified) AS identified, strategy, trim(cc_status) AS cc_status,
       trim(lsl_status) AS lsl_status
FROM lead_raw WHERE municipality IS NOT NULL;

-- Municipal boundaries (lower and single tier). The file splits each
-- municipality into mainland, island and water parts; water parts are dropped.
CREATE TABLE muni_parts AS
SELECT * FROM ST_Read('${munis}');

CREATE TABLE municipality AS
SELECT MUNID AS munid,
       any_value(MUNICIPAL_NAME_SHORTFORM) AS short_raw,
       any_value(MUNICIPAL_NAME) AS official_raw,
       any_value(MUNICIPAL_TYPE) AS tier,
       any_value(UPPER_TIER_MUNICIPALITY) AS upper_raw,
       NULL::VARCHAR AS name, NULL::VARCHAR AS official, NULL::VARCHAR AS upper_tier,
       ST_Union_Agg(ST_Buffer(geom, 0)) AS geom
FROM muni_parts
WHERE MUNICIPAL_AREA_EXTENT_TYPE <> 'Water'
GROUP BY MUNID;
DROP TABLE muni_parts;

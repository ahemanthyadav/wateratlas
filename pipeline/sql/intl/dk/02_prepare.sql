-- Typed tables from the GEUS downloads, plus the parameter list with Danish legal limits.
--
-- Limits are quoted from Bekendtgørelse om vandkvalitet og tilsyn med
-- vandforsyningsanlæg, BEK nr 1272 af 31/10/2025 (in force 2025-12-01), Bilag 1,
-- converted to the unit GEUS publishes the parameter in. Classes:
--   health     Bilag 1 a (microbiological) and 1 b (chemical) quality requirements,
--              the EU Drinking Water Directive's health-based parameters as
--              transposed in Denmark (often stricter: arsenic 5, nickel 20, uranium 10)
--   national   Bilag 1 d: national requirements set as a precaution or for taste:
--              "non-relevant" pesticide breakdown products and trifluoroacetic acid
--   indicator  Bilag 1 c: indicator parameters (coliforms, iron, manganese, pH, ...)
--   other      no limit in the order (calcium, strontium, methane, ...); shown only
-- GEUS's own status field (stof_status) decides pass/fail; the limit is shown for
-- context. check.py measures how often the two disagree.

CREATE TABLE meta_window AS
WITH ex AS (
    SELECT max(strptime(udtraeksdato, '%Y/%m/%d %H:%M:%S'))::DATE AS extract_date FROM analysis_raw
)
SELECT '${built}'::DATE AS built, extract_date,
       (extract_date - INTERVAL ${window_years} YEAR)::DATE AS window_start,
       (extract_date - INTERVAL 12 MONTH)::DATE AS recent_start
FROM ex;

CREATE TABLE param (stofnr INTEGER, key VARCHAR, en VARCHAR, da VARCHAR, cls VARCHAR,
                    lim DOUBLE, lim_text VARCHAR, card VARCHAR, ord INTEGER);
INSERT INTO param VALUES
    (1229, 'ecoli',      'E. coli',                         'Escherichia coli (E. coli)', 'health', 0,     'not detectable per 100 ml', 'ecoli', 10),
    (246,  'nitrate',    'Nitrate',                         'Nitrat',                  'health',    50,    '50 mg/l',          'nitrate', 20),
    (270,  'arsenic',    'Arsenic',                         'Arsen',                   'health',    5,     '5 µg/l',           'arsenic', 40),
    (326,  'nickel',     'Nickel',                          'Nikkel',                  'health',    20,    '20 µg/l',          'nickel', 50),
    (308,  'fluoride',   'Fluoride',                        'Fluorid',                 'health',    1.5,   '1.5 mg/l',         'fluoride', 60),
    (275,  'boron',      'Boron',                           'Bor',                     'health',    1000,  '1.0 mg/l (1,000 µg/l)', NULL, 100),
    (300,  'chromium',   'Chromium',                        'Chrom',                   'health',    25,    '25 µg/l',          NULL, 101),
    (318,  'copper',     'Copper',                          'Kobber',                  'health',    2000,  '2.0 mg/l (2,000 µg/l)', NULL, 102),
    (351,  'uranium',    'Uranium',                         'Uran',                    'health',    10,    '10 µg/l',          NULL, 103),
    (353,  'zinc',       'Zinc',                            'Zink',                    'health',    3000,  '3 mg/l (3,000 µg/l)', NULL, 104),
    (215,  'benzene',    'Benzene',                         'Benzen',                  'health',    1.0,   '1.0 µg/l',         NULL, 105),
    (374,  'chloroform', 'Chloroform (trichloromethane)',   'Trichlormethan',          'health',    1,     '1 µg/l (up to 10 µg/l where natural)', 'solvents', 106),
    (379,  'pce',        'Tetrachloroethylene',             'Tetrachlorethylen',       'health',    1,     '1 µg/l',           'solvents', 107),
    (380,  'tce',        'Trichloroethylene',               'Trichlorethylen',         'health',    1,     '1 µg/l',           'solvents', 108),
    (1171, 'vinylchloride', 'Vinyl chloride',               'Vinylchlorid',            'health',    0.5,   '0.50 µg/l',        'solvents', 109),
    (846,  'atrazine',   'Atrazine (pesticide)',            'Atrazin',                 'health',    0.1,   '0.10 µg/l',        'pesticides', 110),
    (613,  'chloridazon', 'Chloridazon (pesticide)',        'Chloridazon',             'health',    0.1,   '0.10 µg/l',        'pesticides', 111),
    (438,  'bam',        'BAM (2,6-dichlorobenzamide, breakdown product)', '2,6-Dichlorbenzamid (BAM)', 'national', 0.1, '0.10 µg/l', 'pesticides', 120),
    (1448, 'dpc',        'Desphenyl-chloridazon (breakdown product)', 'Desphenyl-chloridazon', 'national', 0.1, '0.10 µg/l', 'pesticides', 121),
    (1534, 'mdpc',       'Methyl-desphenyl-chloridazon (breakdown product)', 'Methyl-desphenyl-chloridazon', 'national', 0.1, '0.10 µg/l', 'pesticides', 122),
    (2251, 'tfa',        'Trifluoroacetic acid (TFA)',      'Trifluoreddikesyre',      'national',  9,     '9 µg/l',           'tfa', 123),
    (1194, 'coliforms',  'Coliform bacteria',               'Coliforme bakterier',     'indicator', 0,     'not detectable per 100 ml', 'coliforms', 200),
    (312,  'iron',       'Iron',                            'Jern',                    'indicator', 0.2,   '0.2 mg/l',         NULL, 201),
    (322,  'manganese',  'Manganese',                       'Mangan',                  'indicator', 0.05,  '0.05 mg/l',        NULL, 202),
    (240,  'ammonium',   'Ammonium',                        'Ammoniak+ammonium',       'indicator', 0.05,  '0.05 mg/l (0.50 if unfiltered)', NULL, 203),
    (267,  'aluminium',  'Aluminium',                       'Aluminium',               'indicator', 200,   '200 µg/l',         NULL, 204),
    (297,  'chloride',   'Chloride',                        'Chlorid',                 'indicator', 250,   '250 mg/l',         NULL, 205),
    (335,  'sulfate',    'Sulphate',                        'Sulfat',                  'indicator', 250,   '250 mg/l',         NULL, 206),
    (324,  'sodium',     'Sodium',                          'Natrium',                 'indicator', 175,   '175 mg/l',         NULL, 207),
    (75,   'nvoc',       'Organic carbon (NVOC)',           'Ikke flygtigt organisk kulstof', 'indicator', 4, '4 mg/l',       NULL, 208),
    (5,    'conductivity', 'Conductivity',                  'Konduktivitet',           'indicator', 250,   '30–250 mS/m',      NULL, 209),
    (13,   'ph',         'pH',                              'pH',                      'indicator', 8.5,   '7.0–8.5',          NULL, 210),
    (1154, 'temperature', 'Temperature',                    'Temperatur',              'indicator', NULL,  'no limit (12 °C recommended)', NULL, 211),
    (166,  'mtbe',       'MTBE',                            'Methyl-tert-butylether',  'other', NULL, NULL, NULL, 300),
    (218,  'toluene',    'Toluene',                         'Toluen',                  'other', NULL, NULL, NULL, 301),
    (271,  'barium',     'Barium',                          'Barium',                  'other', NULL, NULL, NULL, 302),
    (331,  'strontium',  'Strontium',                       'Strontium',               'other', NULL, NULL, NULL, 303),
    (277,  'bromide',    'Bromide',                         'Bromid',                  'other', NULL, NULL, NULL, 304),
    (280,  'calcium',    'Calcium',                         'Calcium',                 'other', NULL, NULL, NULL, 305),
    (321,  'magnesium',  'Magnesium',                       'Magnesium',               'other', NULL, NULL, NULL, 306),
    (317,  'potassium',  'Potassium',                       'Kalium',                  'other', NULL, NULL, NULL, 307),
    (59,   'bicarbonate', 'Bicarbonate',                    'Hydrogencarbonat',        'other', NULL, NULL, NULL, 308),
    (56,   'carbonate',  'Carbonate',                       'Carbonat',                'other', NULL, NULL, NULL, 309),
    (50,   'oxygen',     'Oxygen',                          'Oxygen indhold',          'other', NULL, NULL, NULL, 310),
    (58,   'aggco2',     'Aggressive carbon dioxide',       'Aggressiv kuldioxid',     'other', NULL, NULL, NULL, 311),
    (356,  'methane',    'Methane',                         'Methan',                  'other', NULL, NULL, NULL, 312),
    (1167, 'h2s',        'Hydrogen sulphide',               'Svovlbrinte',             'other', NULL, NULL, NULL, 313),
    (261,  'phosphorus', 'Phosphorus, total',               'Phosphor, total-P',       'other', NULL, NULL, NULL, 314);

-- Substance groups (jupiter_grp_anlaegsanalyser). GEUS gives the latest value and
-- status per group, not which substance in the group set it.
CREATE TABLE grp (stofgruppe INTEGER, key VARCHAR, en VARCHAR, da VARCHAR, cls VARCHAR,
                  lim DOUBLE, lim_text VARCHAR, card VARCHAR, ord INTEGER);
INSERT INTO grp VALUES
    (1104,  'pfas4',      'PFAS, sum of 4 (PFOA, PFOS, PFNA, PFHxS)', 'PFAS, sum af 4', 'health', 0.002, '0.002 µg/l (2 ng/l)', 'pfas', 30),
    (11022, 'pfas22',     'PFAS, sum of 22',                 'PFAS, sum af 22',         'health',  0.1,  '0.10 µg/l',  'pfas', 31),
    (11012, 'pfas12',     'PFAS, sum of 12 (older Danish list)', 'PFAS, sum af 12',     'other',   NULL, NULL,         'pfas', 32),
    (110,   'pfas',       'PFAS, any single substance',      'Perfluorerede stoffer',   'other',   NULL, NULL,         'pfas', 33),
    (50,    'pesticides', 'Pesticides and breakdown products, any', 'Pesticider, nedbrydningsprodukter og beslægtede stoffer', 'health', 0.1, '0.10 µg/l per substance', 'pesticides', 70),
    (100,   'solvents',   'Chlorinated solvents and related compounds', 'Halogenerede alifatiske kulbrinter + nedbrydningsprodukter', 'health', NULL, '1 µg/l per substance (vinyl chloride 0.50)', 'solvents', 80),
    (40,    'organics',   'Organic micropollutants (oil, tar and similar)', 'Organisk mikroforurening', 'other', NULL, NULL, NULL, 400),
    (30,    'traceelements', 'Inorganic trace elements',     'Uorganiske sporstoffer',  'other',   NULL, NULL,         NULL, 401),
    (60,    'microbiology', 'Microbiological parameters',    'Mikrobiologiske parametre', 'other', NULL, NULL,         NULL, 402),
    (120,   'naturaltoxins', 'Natural organic substances and toxins', 'Naturlige organiske stoffer og toksiner', 'other', NULL, NULL, NULL, 403);

-- GEUS status text -> codes. "over": the latest sample is over the limit.
CREATE MACRO gcode(s) AS CASE s
    WHEN 'Aktuelt over kravværdi' THEN 'over'
    WHEN 'Aktuelt fund - tidl. over kravværdi' THEN 'over_before'
    WHEN 'Aktuelt fund og tidl. over kravværdi' THEN 'over_before'  -- wording in the group layer
    WHEN 'Aktuelt fund under kravværdi' THEN 'found'
    WHEN 'Tidligere fund' THEN 'found_before'
    WHEN 'Intet nu og intet tidligere' THEN 'none'
END;

CREATE TABLE municipality AS
SELECT kommunenr::INTEGER AS code, kommunenavn AS name, regionnr::INTEGER AS region_code,
       CASE regionnr::INTEGER WHEN 1081 THEN 'Nordjylland' WHEN 1082 THEN 'Midtjylland'
            WHEN 1083 THEN 'Syddanmark' WHEN 1084 THEN 'Hovedstaden' WHEN 1085 THEN 'Sjælland' END AS region
FROM muni_raw
WHERE kommunenr::INTEGER <> 411;  -- Christiansø: administered by the state, not a municipality

-- Per-substance results: GEUS's latest sample per plant x substance (last 25 years).
CREATE TABLE result AS
SELECT a.anlaegid_num::BIGINT AS id, a.stofnr_num::INTEGER AS stofnr,
       p.key, p.en, p.da, p.cls, p.lim, p.lim_text, p.card, p.ord,
       TRY_CAST(nullif(a.maengde_num, '') AS DOUBLE) AS value, a.enhed AS unit,
       TRY_CAST(a.proevedato AS DATE) AS date, TRY_CAST(nullif(a.peak_proevedato, '') AS DATE) AS peak_date,
       a.stof_status AS gstatus_da, gcode(a.stof_status) AS gstatus, a.url_tidsserie AS series_url
FROM analysis_raw a JOIN param p ON p.stofnr = a.stofnr_num::INTEGER
WHERE a.aktiv_num = '1';

CREATE TABLE gresult AS
SELECT a.anlaegid_num::BIGINT AS id, a.stofgruppe_num::INTEGER AS stofgruppe,
       g.key, g.en, g.da, g.cls, g.lim, g.lim_text, g.card, g.ord,
       TRY_CAST(nullif(a.maengde_num, '') AS DOUBLE) AS value, 'µg/l' AS unit,
       TRY_CAST(a.proevedato AS DATE) AS date, TRY_CAST(nullif(a.peak_proevedato, '') AS DATE) AS peak_date,
       TRY_CAST(nullif(a.peak_maengde, '') AS DOUBLE) AS peak_value,
       a.stof_status AS gstatus_da, gcode(a.stof_status) AS gstatus
FROM group_raw a JOIN grp g ON g.stofgruppe = a.stofgruppe_num::INTEGER
WHERE a.aktiv_num = '1';

-- Waterworks: active public waterworks (V01 offentlige / V02 private fælles
-- vandforsyningsanlæg) with at least one drinking-water analysis on record.
-- Registered plants with none are mostly well fields (kildepladser) whose water
-- is sampled at the waterworks they feed; they are only counted.
CREATE TABLE plant AS
SELECT anlaegid::BIGINT AS id, trim(anlaegsnavn) AS name, kommunenr::INTEGER AS muni_code,
       virksomhedstype AS company_type, vandtype AS water_type,
       nullif(indv_m3, 0)::BIGINT AS abstraction_m3, nullif(indv_aar, 0)::INTEGER AS abstraction_year,
       nullif(tilladt_m3, 0)::BIGINT AS permit_m3, nullif(kontrolprogram, '') AS control_programme,
       url AS geus_url,
       id IN (SELECT id FROM result UNION SELECT id FROM gresult) AS has_samples
FROM plant_raw
WHERE aktivstatus = 1 AND virksomhedstype IN ('V01', 'V02');

CREATE TABLE waterworks AS
SELECT p.* EXCLUDE (has_samples), m.name AS muni_name, m.region,
       (SELECT min(CASE WHEN w.www ILIKE 'http%' THEN trim(w.www) ELSE 'https://' || trim(w.www) END)
          FROM www_raw w WHERE w.plantid = p.id AND w.www NOT LIKE '%@%' AND w.www NOT LIKE '% %'
           AND regexp_matches(trim(w.www), '^(https?://)?[A-Za-z0-9.-]+\.[A-Za-z]{2,}(/\S*)?$$')) AS www
FROM plant p JOIN municipality m ON m.code = p.muni_code
WHERE p.has_samples;

-- Keep results of these waterworks only, dated no later than the extract.
DELETE FROM result WHERE id NOT IN (SELECT id FROM waterworks) OR date > (SELECT extract_date FROM meta_window);
DELETE FROM gresult WHERE id NOT IN (SELECT id FROM waterworks) OR date > (SELECT extract_date FROM meta_window);

-- Lead (Bly, compound 274) from the Jupiter REST tables, filtered the way GEUS
-- filters its own layers: analysis not rejected, sample approved by an authority
-- (or older than the 2007 reform), drinking-water project, no odd attributes,
-- and a drinking-water control purpose (not raw, process or ground water).
-- Where the sample was taken comes from the sample purpose (code list), never
-- from the free-text sampling site, which often holds a street address.
CREATE TABLE lead_result AS
SELECT a.plantid AS id, s.sampledate::DATE AS date, a.amount AS value,
       coalesce(a.attribute, '') = '<' AS below_detection,
       CASE WHEN s.purpose_desc ILIKE '%taphane med gennemskyl%' THEN 'tap_flushed'
            WHEN s.purpose_desc ILIKE '%taphane%' OR s.purpose_desc ILIKE '%forbruger%' THEN 'tap'
            WHEN s.purpose_desc ILIKE '%afgang%' OR s.purpose_desc ILIKE '%, vandværk' THEN 'outlet'
            WHEN s.purpose_desc ILIKE '%ledningsnet%' THEN 'network'
            ELSE 'unspecified' END AS site
FROM lead_raw a JOIN lead_sample_raw s USING (sampleid)
WHERE (a.qualitycontrol IS NULL OR a.qualitycontrol NOT IN (4, 5, 6, 8, 12, 13, 14, 15))
  AND (s.samplestatus IS NULL OR s.samplestatus IN (2, 4, 6, 8, 10, 14))
  AND (s.project IS NULL OR s.project = 'DRV')
  AND (a.attribute IS NULL OR a.attribute NOT IN ('!', '/', 'D', 'E', 'S'))
  AND (s.purpose_desc ILIKE 'drikkevandskontrol%')
  AND a.amount IS NOT NULL
  AND a.plantid IN (SELECT id FROM waterworks)
  AND s.sampledate::DATE <= (SELECT extract_date FROM meta_window);

CREATE TABLE meta_counts AS
SELECT (SELECT count(*) FROM plant) AS n_plants_registered,
       (SELECT count(*) FROM plant WHERE NOT has_samples) AS n_plants_no_samples,
       (SELECT count(*) FROM waterworks) AS n_waterworks,
       (SELECT count(*) FROM result) AS n_results,
       (SELECT count(*) FROM gresult) AS n_group_results,
       (SELECT max(date) FROM result) AS data_through;

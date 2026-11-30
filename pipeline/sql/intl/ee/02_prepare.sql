-- Window, parameter classes, and the cleaned sample and result tables.
--
-- meta_window
--   data_through   latest sampling date in the files (the files lag the
--                  calendar: results appear once the lab report is entered).
--   window_start   1 January, three years before data_through's year.
--   recent_start   data_through minus 12 months (microbiological indicators).
--
-- param_class: how each parameter name is read, first matching pattern wins.
--   kind   'health'     a limit (piirsisaldus) of § 4 (microbiological) or § 5
--                       (chemical) of Sotsiaalministri määrus nr 61 (2019,
--                       as amended RT I, 15.03.2023, 2), Estonia's
--                       transposition of EU Directive 2020/2184;
--          'indicator'  an indicator of § 6 (iron, manganese, coliform
--                       bacteria, turbidity ...), or a microbiological test
--                       with no § 4 limit (Legionella, Pseudomonas ...);
--          'radio'      a radiological screening value of § 7 (parameetri
--                       kontrollväärtus), not a limit;
--          'other'      no limit (hardness, calcium, temperature ...).
--   grp    the card on the system page; NULL = not on a card.
--   pkey   one key per parameter, so methods and spellings of the same
--          parameter (E. coli by membrane filter or by Colilert) count as one.
--   lim    the limit as written in the regulation, for display only: the
--          pass/fail verdict is always the inspector's, never recomputed.
--   micro  a microbiological indicator (counts for 12 months only).
-- Parameters matched by no pattern: with a µg/l or ng/l unit they are
-- pesticides or pesticide metabolites (health, 0.10 µg/l each); otherwise
-- 'other'. pipeline.intl.ee's CHECKS fail if a failed result lands in 'other'.

CREATE TABLE meta_window AS
WITH d AS (SELECT max(sampled) AS data_through FROM sample_raw
           WHERE sampled <= DATE '${built}')
SELECT DATE '${built}' AS built, DATE '${fetched}' AS fetched, data_through,
       make_date(year(data_through) - 3, 1, 1) AS window_start,
       data_through - INTERVAL 12 MONTH AS recent_start
FROM d;

CREATE TABLE param_pattern (ord INTEGER, pattern VARCHAR, pkey VARCHAR, grp VARCHAR, kind VARCHAR,
                            headline BOOLEAN, micro BOOLEAN, lim VARCHAR);
INSERT INTO param_pattern VALUES
    -- § 5 chemical limits, by card
    (10, '^plii', 'lead', 'lead', 'health', true, false, '10 µg/l (5 µg/l from 12 January 2036)'),
    (20, '^pfas(id)?e? summa', 'pfas_sum', 'pfas', 'health', true, false, '0.10 µg/l (sum of 20 PFAS)'),
    (21, '^pfasid kokku', 'pfas_total', 'pfas', 'health', true, false, '0.50 µg/l (all PFAS)'),
    (22, 'perfluoro|pfas', NULL, 'pfas', 'health', false, false, NULL),
    (30, '^nitraa', 'nitrate', 'nitrate', 'health', true, false, '50 mg/l'),
    (31, '^nitri', 'nitrite', 'nitrate', 'health', false, false, '0.50 mg/l (0.10 mg/l leaving the treatment works)'),
    (40, '^arseen', 'arsenic', 'arsenic', 'health', true, false, '10 µg/l'),
    (50, '^fluoriid', 'fluoride', 'fluoride', 'health', true, false, '1.5 mg/l'),
    (60, '^escherichia coli', 'ecoli', 'bacteria', 'health', true, false, '0 per 100 ml (0 per 250 ml if bottled)'),
    (61, 'enterokok|strep?r?tokok', 'enterococci', 'bacteria', 'health', false, false, '0 per 100 ml (0 per 250 ml if bottled)'),
    (70, '^trihalometaan', 'thm', 'byproducts', 'health', true, false, '100 µg/l'),
    (71, 'triklorometaan|bromoform|tribromometaan|bromodiklorometaan|dibromoklorometaan', NULL, 'byproducts', 'health', false, false, 'part of the trihalomethane sum (100 µg/l)'),
    (72, '^bromaat', 'bromate', 'byproducts', 'health', false, false, '10 µg/l'),
    (73, '^kloraat', 'chlorate', 'byproducts', 'health', false, false, '0.25 mg/l (0.70 mg/l with chlorine dioxide)'),
    (74, '^klorit\b', 'chlorite', 'byproducts', 'health', false, false, '0.25 mg/l (0.70 mg/l with chlorine dioxide)'),
    (75, '^haloäädikhapped', 'haa', 'byproducts', 'health', false, false, '60 µg/l'),
    (80, '^pestitsiidide summa|^pestitsiidid$$', 'pest_total', 'pesticides', 'health', true, false, '0.50 µg/l (sum)'),
    (81, '^(aldriin|dieldriin|heptakloor)', NULL, 'pesticides', 'health', false, false, '0.030 µg/l'),
    (90, '^antimon', 'antimony', 'other', 'health', false, false, '10 µg/l'),
    (91, '^benseen', 'benzene', 'other', 'health', false, false, '1.0 µg/l'),
    (92, '^benso\(a\)püreen', 'bap', 'other', 'health', false, false, '0.010 µg/l'),
    (93, '^bisfenool', 'bpa', 'other', 'health', false, false, '2.5 µg/l'),
    (94, '^boor', 'boron', 'other', 'health', false, false, '1.5 mg/l (2.4 mg/l in some areas)'),
    (95, '^1,2-dikloroetaan', 'dca', 'other', 'health', false, false, '3.0 µg/l'),
    (96, '^elavhõbe', 'mercury', 'other', 'health', false, false, '1.0 µg/l'),
    (97, '^epikloorhüdriin', 'epichlorohydrin', 'other', 'health', false, false, '0.10 µg/l'),
    (98, '^kaadmium', 'cadmium', 'other', 'health', false, false, '5.0 µg/l'),
    (99, '^kroom', 'chromium', 'other', 'health', false, false, '25 µg/l (50 µg/l until 12 January 2036)'),
    (100, '^mikrotsüstiin', 'microcystin', 'other', 'health', false, false, '1.0 µg/l'),
    (101, '^nikkel', 'nickel', 'other', 'health', false, false, '20 µg/l'),
    (102, '^pah-d (summa|kokku)', 'pah', 'other', 'health', false, false, '0.10 µg/l (sum of four PAHs)'),
    (103, '^(atsenaft|antratseen|benso\(a\)antratseen|benso\(b\)|benso\(k\)|benso\(g|dibenso|fenantreen|fluoranteen|fluoreen|indeno|krüseen|naftaleen$$|püreen)', NULL, 'other', 'health', false, false, NULL),
    (104, '^seleen', 'selenium', 'other', 'health', false, false, '20 µg/l (30 µg/l in some areas)'),
    (105, '^tetrakloroeteen ja trikloroeteen', 'pce_tce', 'other', 'health', false, false, '10 µg/l (sum)'),
    (106, '^tetrakloroeteen|^trikloroeteen', NULL, 'other', 'health', false, false, 'part of a 10 µg/l sum'),
    (107, '^tsüaniid', 'cyanide', 'other', 'health', false, false, '50 µg/l'),
    (108, '^uraan', 'uranium', 'other', 'health', false, false, '30 µg/l'),
    (109, '^vask', 'copper', 'other', 'health', false, false, '2.0 mg/l'),
    (110, '^vinüülkloriid', 'vinyl_chloride', 'other', 'health', false, false, '0.50 µg/l'),
    (111, '^akrüülamiid', 'acrylamide', 'other', 'health', false, false, '0.10 µg/l'),
    -- § 7 radiological screening values
    (200, '^indikatiivdoos', 'dose', 'radio', 'radio', true, false, '0.10 mSv per year (screening value)'),
    (201, 'doos', NULL, 'radio', 'radio', false, false, '0.10 mSv per year (screening value)'),
    (202, '^radoon', 'radon', 'radio', 'radio', false, false, '100 Bq/l (screening value)'),
    (203, '^triitium', 'tritium', 'radio', 'radio', false, false, '100 Bq/l (screening value)'),
    (204, '^ra-22[68]$$', NULL, 'radio', 'radio', false, false, NULL),
    -- § 6 indicators
    (300, '^alumiinium', 'aluminium', NULL, 'indicator', false, false, '200 µg/l'),
    (301, '^ammoonium', 'ammonium', NULL, 'indicator', false, false, '0.5 mg/l'),
    (302, '^elektrijuhtivus', 'conductivity', NULL, 'indicator', false, false, '2,500 µS/cm'),
    (303, '^jääkkloor', NULL, NULL, 'indicator', false, false, '0.5 mg/l at the tap, 1 mg/l leaving the treatment works'),
    (304, '^kloriid', 'chloride', NULL, 'indicator', false, false, '250 mg/l'),
    (305, '^mangaan', 'manganese', NULL, 'indicator', false, false, '50 µg/l'),
    (306, '^naatrium', 'sodium', NULL, 'indicator', false, false, '200 mg/l'),
    (307, '^oksüdeeritavus', 'oxidisability', NULL, 'indicator', false, false, '5.0 mg/l O2'),
    (308, '^orgaanilise süsiniku', 'toc', NULL, 'indicator', false, false, 'no abnormal change'),
    (309, '^raud$$|^üldraud', 'iron', NULL, 'indicator', false, false, '200 µg/l'),
    (310, '^sulfaat', 'sulphate', NULL, 'indicator', false, false, '250 mg/l'),
    (311, '^ph$$|^vesinikioonide', 'ph', NULL, 'indicator', false, false, 'between 6.5 and 9.5'),
    (312, '^hägusus', 'turbidity', NULL, 'indicator', false, false, 'acceptable to consumers, no abnormal change'),
    (313, '^maitse', 'taste', NULL, 'indicator', false, false, 'acceptable to consumers, no abnormal change'),
    (314, '^lõhn', 'odour', NULL, 'indicator', false, false, 'acceptable to consumers, no abnormal change'),
    (315, '^värvus', 'colour', NULL, 'indicator', false, false, 'acceptable to consumers, no abnormal change'),
    (316, '^clostridium perfringens', 'clostridium', NULL, 'indicator', false, true, '0 per 100 ml'),
    (317, '^kolooniate arv', NULL, NULL, 'indicator', false, true, 'no abnormal change'),
    (318, '^coli-laadsed|^termotolerantsed coli', 'coliforms', NULL, 'indicator', false, true, '0 per 100 ml (0 per 250 ml if bottled)'),
    (319, '^sulfitredutseerivad|^legionella|^pseudomonas|^salmonella|^patogeensed|^somaatilised|^stafülokok|^cryptosporidium|^giardia', NULL, NULL, 'indicator', false, true, NULL),
    -- No limit in the regulation
    (400, '^(kaltsium|magneesium|kaalium|üldkaredus|hüdrokarbonaat|vesinikkarbonaad|karbonaat|leelisus|temperatuur|lahustunud hapnik|kuivjääk|fosfaat|tsink|baarium|väävelvesinik|khtcr|raud fe|tolueen|etüülbenseen|m/p-ksüleen|o-ksüleen|stüreen|diklorometaan|tetraklorometaan|1,1,1-trikloroetaan|naftasaadused|ühealuselised fenoolid|kloroformiga|1,2,3-triklorobenseen|1,2,4-triklorobenseen|1,3,5-triklorobenseen|1,2,3,4-tetraklorobenseen|1,2,3,5|heksaklorobutadieen)', NULL, NULL, 'other', false, false, NULL);

CREATE TABLE param_class AS
WITH names AS (SELECT DISTINCT name, regexp_replace(unit, 'μ', 'µ', 'g') AS unit FROM result_raw),
m AS (
    SELECT n.name, n.unit, p.*,
           row_number() OVER (PARTITION BY n.name, n.unit ORDER BY p.ord) AS rn
    FROM names n LEFT JOIN param_pattern p ON regexp_matches(lower(n.name), p.pattern)
)
SELECT name, unit,
       coalesce(pkey, lower(name)) AS pkey,
       CASE WHEN ord IS NULL AND unit SIMILAR TO '.*(µ|u|n)g/l' THEN 'pesticides' ELSE grp END AS grp,
       CASE WHEN ord IS NOT NULL THEN kind WHEN unit SIMILAR TO '.*(µ|u|n)g/l' THEN 'health' ELSE 'other' END AS kind,
       coalesce(headline, false) AS headline, coalesce(micro, false) AS micro,
       CASE WHEN ord IS NOT NULL THEN lim WHEN unit SIMILAR TO '.*(µ|u|n)g/l' THEN '0.10 µg/l' END AS lim
FROM m WHERE rn = 1;

-- Drinking-water samplings in the window. Samplings of natural mineral water
-- and spring water bottling systems ("Mineraalvee veevärk", "Allikavee
-- veevärk") are left out: the drinking-water regulation does not apply to
-- natural mineral water. They are counted in meta_counts.
CREATE TABLE sample AS
SELECT sample_id, system_id, system_name, sampled, coalesce(nullif(purpose, '-'), 'Not stated') AS purpose,
       point_id, point
FROM sample_raw, meta_window w
WHERE water_type = 'Joogivesi' AND sampled BETWEEN w.window_start AND w.data_through;

CREATE TABLE result AS
SELECT s.system_id, s.sample_id, s.sampled, s.purpose, s.point,
       r.report, CASE r.report_verdict WHEN 'vastab nõuetele' THEN 'pass' WHEN 'ei vasta nõuetele' THEN 'fail'
                                       ELSE r.report_verdict END AS report_verdict,
       r.name, rq.rq,
       -- numeric value where the lab gave one; "<0.5" -> 0.5, "ei leitud" (not found) -> NULL
       try_cast(replace(regexp_replace(rq.rq, '^\s*(<|>|≤|>=|<=)\s*', ''), ',', '.') AS DOUBLE) AS value,
       regexp_replace(regexp_replace(r.unit, 'μ', 'µ', 'g'), '^ug/', 'µg/') AS unit,
       CASE r.verdict WHEN 'vastab nõuetele' THEN 'pass' WHEN 'ei vasta nõuetele' THEN 'fail' ELSE r.verdict END AS verdict,
       p.pkey, p.grp, p.kind, p.headline, p.micro, p.lim
FROM result_raw r
JOIN sample s USING (sample_id)
CROSS JOIN LATERAL (SELECT nullif(trim(replace(replace(r.value_raw, '&lt;', '<'), '&gt;', '>')), '-') AS rq) rq
LEFT JOIN param_class p ON p.name = r.name AND p.unit IS NOT DISTINCT FROM regexp_replace(r.unit, 'μ', 'µ', 'g');

CREATE TABLE meta_counts AS
SELECT (SELECT count(*) FROM sample) AS n_samples,
       (SELECT count(*) FROM result) AS n_results,
       (SELECT count(*) FROM result WHERE verdict = 'fail') AS n_failed,
       (SELECT count(*) FROM sample_raw, meta_window w
        WHERE water_type <> 'Joogivesi' AND sampled BETWEEN w.window_start AND w.data_through) AS n_other_water;

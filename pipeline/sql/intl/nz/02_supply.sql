-- region: the 16 regions plus the Chatham Islands, keyed by the Stats NZ
-- regional council code (REGC2025). `dwrr` is the name the DWRR files use.
-- The Chatham Islands are Stats NZ's "Area Outside Region" (code 99).
CREATE OR REPLACE TABLE region AS
SELECT * FROM (VALUES
    ('01', 'Northland',          'Northland',          'northland'),
    ('02', 'Auckland',           'Auckland',           'auckland'),
    ('03', 'Waikato',            'Waikato',            'waikato'),
    ('04', 'Bay of Plenty',      'Bay of Plenty',      'bay-of-plenty'),
    ('05', 'Gisborne',           'Gisborne',           'gisborne'),
    ('06', 'Hawke''s Bay',       'Hawke''s Bay',       'hawkes-bay'),
    ('07', 'Taranaki',           'Taranaki',           'taranaki'),
    ('08', 'Manawatū-Whanganui', 'Manawatu-Whanganui', 'manawatu-whanganui'),
    ('09', 'Wellington',         'Wellington',         'wellington'),
    ('12', 'West Coast',         'West Coast',         'west-coast'),
    ('13', 'Canterbury',         'Canterbury',         'canterbury'),
    ('14', 'Otago',              'Otago',              'otago'),
    ('15', 'Southland',          'Southland',          'southland'),
    ('16', 'Tasman',             'Tasman',             'tasman'),
    ('17', 'Nelson',             'Nelson',             'nelson'),
    ('18', 'Marlborough',        'Marlborough',        'marlborough'),
    ('99', 'Chatham Islands',    'Chatham Islands',    'chatham-islands')
) t(code, name, dwrr, slug);

-- supply: one row per registered supply, typed and tidied. Rules verdicts are
-- reduced to: met (All met), almost (Almost met, 95–99 % of reported
-- requirements met), partly (1–94 %), none (0 %), no_report (No reports
-- submitted), invalid (Invalid reports), NULL (not applicable, or a supply
-- that is not in the rules file at all: private and community supplies).
CREATE OR REPLACE MACRO verdict(v) AS CASE lower(v)
    WHEN 'all met' THEN 'met' WHEN 'almost met' THEN 'almost'
    WHEN 'partially met' THEN 'partly' WHEN 'none met' THEN 'none'
    WHEN 'no reports submitted' THEN 'no_report' WHEN 'invalid reports' THEN 'invalid'
    WHEN 'not applicable' THEN NULL END;

-- Register flags as written: 'Yes' / 'No' / 'Not Applicable' / 'Not Determined'.
CREATE OR REPLACE MACRO yn(v) AS CASE lower(v)
    WHEN 'yes' THEN 'yes' WHEN 'no' THEN 'no' WHEN 'not applicable' THEN 'na'
    WHEN 'not determined' THEN 'undetermined' END;

CREATE OR REPLACE TABLE supply AS
SELECT
    s.id, s.name, s.supply_type, s.supplier, s.category,
    s.category IN ('Council') AS council,
    s.category = 'Private and Community' AS private,
    s.pop, g.code AS region, g.name AS region_name, g.slug AS region_slug,
    s.pathway,
    yn(s.protozoa_barrier) AS protozoa_barrier,
    yn(s.bacteria_barrier) AS bacteria_barrier,
    yn(s.residual_barrier) AS residual_barrier,
    CASE s.dwsp WHEN 'Yes, required' THEN 'lodged' WHEN 'Yes, not required' THEN 'lodged_voluntary'
                WHEN 'No, required' THEN 'missing' WHEN 'Not required' THEN 'not_required' END AS dwsp,
    s.* EXCLUDE (id, name, supply_type, supplier, category, pop, region_raw, pathway,
                 protozoa_barrier, bacteria_barrier, residual_barrier, dwsp),
    -- Chemical notifications not broken down in the file (copper, fluoride, …).
    -- In three supplies the named counts add up to more than the total (a
    -- notification can name more than one determinand); those get 0.
    greatest(0, s.n_lab_chem - (s.n_aluminium + s.n_arsenic + s.n_lead + s.n_manganese
                                + s.n_chlorine + s.n_nitrate + s.n_dbp)) AS n_other_chem,
    s.n_lab_chem < s.n_aluminium + s.n_arsenic + s.n_lead + s.n_manganese + s.n_chlorine
                   + s.n_nitrate + s.n_dbp AS chem_overlap,
    r.id IS NOT NULL AS in_rules,
    verdict(r.r_source) AS r_source, verdict(r.r_cyano) AS r_cyano,
    verdict(r.r_bacteria) AS r_bacteria, verdict(r.r_protozoa) AS r_protozoa,
    verdict(r.r_small) AS r_small, verdict(r.r_treat_chem) AS r_treat_chem,
    verdict(r.r_dz_chem) AS r_dz_chem, verdict(r.r_dz_micro) AS r_dz_micro,
    verdict(r.r_dz_safety) AS r_dz_safety, verdict(r.r_residual) AS r_residual,
    r.* EXCLUDE (id, r_source, r_cyano, r_bacteria, r_protozoa, r_small, r_treat_chem,
                 r_dz_chem, r_dz_micro, r_dz_safety, r_residual)
FROM supply_raw s
LEFT JOIN region g ON g.dwrr = replace(s.region_raw, '’', '''')
LEFT JOIN rules_raw r USING (id);

-- Any verdict text the macro did not recognise ends up NULL; keep the raw
-- values so the check step can spot a new wording.
CREATE OR REPLACE TABLE rules_unrecognised AS
SELECT id, col, val FROM (
    UNPIVOT rules_raw ON r_source, r_cyano, r_bacteria, r_protozoa, r_small, r_treat_chem,
                         r_dz_chem, r_dz_micro, r_dz_safety, r_residual INTO NAME col VALUE val)
WHERE val IS NOT NULL AND lower(val) <> 'not applicable' AND verdict(val) IS NULL;

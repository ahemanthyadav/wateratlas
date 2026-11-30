-- Limits, results and failures.
--
-- The SINAC files carry no limit, so every limit used here is typed in from
-- Real Decreto 3/2023 (BOE-A-2023-628), annex I, as it applied to the data
-- years loaded (2023-2024), and was read on the BOE page on 2026-11-28:
--
--   kind 'health'     annex I parts A (microbiological) and B (chemical):
--                     the "valores paramétricos". Exceeding one makes a
--                     sample "no apta para el consumo" (article 6.1).
--                     Transitional values in force in 2023-2024 are used:
--                     lead 10 µg/L until 2 January 2030 (note 10, then 5);
--                     total chromium 50 µg/L until 2 January 2030 (note 4,
--                     then 25); PFOA, PFOS, PFNA and PFHxS 0.07 µg/L each
--                     until 2 January 2026 (note 15; the sum of 20 PFAS, 0.10
--                     µg/L, applies after that and is not in these files).
--                     Nitrite: 0.50 mg/L in the network (note 7; 0.10 at the
--                     plant outlet, which the files do not distinguish).
--                     Individual pesticides: 0.10 µg/L; 0.03 µg/L for those
--                     the file marks "NA_" (not authorised, note 9).
--                     Metabolites ("MET:") are treated as relevant
--                     metabolites (0.10 µg/L), which is why SINAC lists them.
--     lim_alt         a higher value the decree allows in some places, which
--                     the files cannot tell apart: boron 2.4 mg/L (note 2,
--                     desalinated or some groundwater), chlorate and chlorite
--                     0.70 mg/L (note 3, disinfection with chlorine dioxide or
--                     hypochlorite), selenium 30 µg/L (note 11). A result
--                     between lim and lim_alt is fail 'cond', not a failure
--                     (04_network_summary.sql says which of them count).
--   kind 'indicator'  part C, quality indicators. Over the parametric value
--                     is NOT unfit (article 6.2); over the "valor de no
--                     aptitud" in the notes to table 3 (unfit) is. micro =
--                     coliform bacteria and somatic coliphages, whose
--                     presence shows that the hygiene barrier may have been
--                     breached.
--   kind 'watchlist'  annex IV national watch list (17β-estradiol,
--                     nonylphenol, azithromycin, diclofenac) with its
--                     reference values; article 6.1.b counts exceeding one as
--                     unfit.
-- Organoleptic references (colour, odour, taste; part D), radioactivity
-- (part E / annex VI) and minerals with no value (calcium, magnesium, ...)
-- are not compared with anything.
--
-- A result fails when its value is strictly above the value (below lim_low
-- for pH): the files carry no "<" qualifier, and results below the
-- quantification limit are reported as 0 or as the quantification limit.
-- A result in a unit other than the one listed is not compared.

CREATE OR REPLACE TABLE param AS
SELECT param, unit, grp, kind, lim::DOUBLE AS lim, lim_alt::DOUBLE AS lim_alt, lim_low::DOUBLE AS lim_low,
       unfit::DOUBLE AS unfit, unfit_low::DOUBLE AS unfit_low, micro, headline, en
FROM (VALUES
  -- param, unit, grp, kind, lim, lim_alt, lim_low, unfit, unfit_low, micro, headline, en
  ('Escherichia coli', 'UFC/100 ml', 'bacteria', 'health', 0, NULL, NULL, NULL, NULL, false, true, 'E. coli'),
  ('Enterococo', 'UFC/100 ml', 'bacteria', 'health', 0, NULL, NULL, NULL, NULL, false, false, 'Enterococci'),
  ('Clostridium perfringens (incluidas las esporas)', 'UFC/100 ml', 'bacteria', 'health', 0, NULL, NULL, NULL, NULL, false, false, 'Clostridium perfringens (incl. spores)'),
  ('Legionella spp', 'UFC/L', 'other', 'health', 100, NULL, NULL, NULL, NULL, false, false, 'Legionella'),
  ('Plomo', 'µg/L', 'lead', 'health', 10, NULL, NULL, NULL, NULL, false, true, 'Lead'),
  ('Nitrato', 'mg/L', 'nitrate', 'health', 50, NULL, NULL, NULL, NULL, false, true, 'Nitrate'),
  ('Nitritos', 'mg/L', 'nitrate', 'health', 0.5, NULL, NULL, NULL, NULL, false, false, 'Nitrite'),
  ('Arsénico', 'µg/L', 'arsenic', 'health', 10, NULL, NULL, NULL, NULL, false, true, 'Arsenic'),
  ('Ácido perfluorooctanoico PFOA CAS 335-67-1', 'µg/L', 'pfas', 'health', 0.07, NULL, NULL, NULL, NULL, false, true, 'PFOA'),
  ('Ácido perfluorooctanosulfónico PFOS CAS 1763-23-1', 'µg/L', 'pfas', 'health', 0.07, NULL, NULL, NULL, NULL, false, true, 'PFOS'),
  ('Ácido perfluorononanoico PFNA CAS 375-95-1', 'µg/L', 'pfas', 'health', 0.07, NULL, NULL, NULL, NULL, false, true, 'PFNA'),
  ('Ácido perfluorohexanosulfónico (PFHxS) CAS: 355-46-4', 'µg/L', 'pfas', 'health', 0.07, NULL, NULL, NULL, NULL, false, true, 'PFHxS'),
  ('Suma total Plaguicidas', 'µg/L', 'pesticides', 'health', 0.5, NULL, NULL, NULL, NULL, false, true, 'Total pesticides'),
  ('Suma 4 Trihalometanos (THM)', 'µg/L', 'byproducts', 'health', 100, NULL, NULL, NULL, NULL, false, true, 'Trihalomethanes (sum of 4)'),
  ('Suma 5 AHAs', 'µg/L', 'byproducts', 'health', 60, NULL, NULL, NULL, NULL, false, false, 'Haloacetic acids (sum of 5)'),
  ('Bromato', 'µg/L', 'byproducts', 'health', 10, NULL, NULL, NULL, NULL, false, false, 'Bromate'),
  ('Clorato', 'mg/L', 'byproducts', 'health', 0.25, 0.70, NULL, NULL, NULL, false, false, 'Chlorate'),
  ('Clorito', 'mg/L', 'byproducts', 'health', 0.25, 0.70, NULL, NULL, NULL, false, false, 'Chlorite'),
  ('Antimonio', 'µg/L', 'other', 'health', 10, NULL, NULL, NULL, NULL, false, false, 'Antimony'),
  ('Benceno (CAS 71-43-2)', 'µg/L', 'other', 'health', 1.0, NULL, NULL, NULL, NULL, false, false, 'Benzene'),
  ('Benzo(a)pireno (CAS 50-32-8)', 'µg/L', 'other', 'health', 0.010, NULL, NULL, NULL, NULL, false, false, 'Benzo(a)pyrene'),
  ('Bisfenol a (CAS 80-05-7)', 'µg/L', 'other', 'health', 2.5, NULL, NULL, NULL, NULL, false, false, 'Bisphenol A'),
  ('Boro', 'mg/L', 'other', 'health', 1.5, 2.4, NULL, NULL, NULL, false, false, 'Boron'),
  ('Cadmio', 'µg/L', 'other', 'health', 5.0, NULL, NULL, NULL, NULL, false, false, 'Cadmium'),
  ('Cianuro total', 'µg/L', 'other', 'health', 50, NULL, NULL, NULL, NULL, false, false, 'Cyanide'),
  ('Cloruro de Vinilo (CAS 75-01-4)', 'µg/L', 'other', 'health', 0.50, NULL, NULL, NULL, NULL, false, false, 'Vinyl chloride'),
  ('Cobre', 'mg/L', 'other', 'health', 2.0, NULL, NULL, NULL, NULL, false, false, 'Copper'),
  ('Cromo total', 'µg/L', 'other', 'health', 50, NULL, NULL, NULL, NULL, false, false, 'Chromium'),
  ('1,2-Dicloroetano (CAS 107-06-2)', 'µg/L', 'other', 'health', 3.0, NULL, NULL, NULL, NULL, false, false, '1,2-Dichloroethane'),
  ('Epiclorhidrina (CAS 106-89-8)', 'µg/L', 'other', 'health', 0.10, NULL, NULL, NULL, NULL, false, false, 'Epichlorohydrin'),
  ('Acrilamida (CAS 79-06-01)', 'µg/L', 'other', 'health', 0.10, NULL, NULL, NULL, NULL, false, false, 'Acrylamide'),
  ('Fluoruro', 'mg/L', 'other', 'health', 1.5, NULL, NULL, NULL, NULL, false, false, 'Fluoride'),
  ('Mercurio', 'µg/L', 'other', 'health', 1.0, NULL, NULL, NULL, NULL, false, false, 'Mercury'),
  ('Microcistina LR', 'µg/L', 'other', 'health', 1.0, NULL, NULL, NULL, NULL, false, false, 'Microcystin-LR'),
  ('Níquel', 'µg/L', 'other', 'health', 20, NULL, NULL, NULL, NULL, false, false, 'Nickel'),
  ('Selenio', 'µg/L', 'other', 'health', 20, 30, NULL, NULL, NULL, false, false, 'Selenium'),
  ('Uranio', 'µg/L', 'other', 'health', 30, NULL, NULL, NULL, NULL, false, false, 'Uranium'),
  ('Suma 4 Hidrocarburos Policíclicos Aromáticos (HPA)', 'µg/L', 'other', 'health', 0.10, NULL, NULL, NULL, NULL, false, false, 'PAHs (sum of 4)'),
  ('Suma 2 Tricloroeteno + Tetracloroeteno', 'µg/L', 'other', 'health', 10, NULL, NULL, NULL, NULL, false, false, 'Trichloroethene + tetrachloroethene'),
  ('OBSERVACIÓN: 17ß-Estradiol CAS 50-28-2', 'ng/L', 'watchlist', 'watchlist', 1, NULL, NULL, NULL, NULL, false, false, '17β-estradiol'),
  ('OBSERVACIÓN: Nonilfenol CAS 84852-15-3', 'ng/L', 'watchlist', 'watchlist', 300, NULL, NULL, NULL, NULL, false, false, 'Nonylphenol'),
  ('OBSERVACIÓN: Azitromicina CAS 83905-01-5', 'ng/L', 'watchlist', 'watchlist', 100, NULL, NULL, NULL, NULL, false, false, 'Azithromycin'),
  ('OBSERVACIÓN: Diclofenaco CAS 15307-86-5', 'ng/L', 'watchlist', 'watchlist', 100, NULL, NULL, NULL, NULL, false, false, 'Diclofenac'),
  ('Bacterias coliformes', 'UFC/100 ml', 'indicator', 'indicator', 0, NULL, NULL, 100, NULL, true, false, 'Coliform bacteria'),
  ('Colifagos somáticos', 'UFP/100 ml', 'indicator', 'indicator', 0, NULL, NULL, NULL, NULL, true, false, 'Somatic coliphages'),
  ('Recuento de colonias a 22ºC', 'UFC/1 ml', 'indicator', 'indicator', 100, NULL, NULL, NULL, NULL, false, false, 'Colony count at 22 °C'),
  ('Aluminio', 'µg/L', 'indicator', 'indicator', 200, NULL, NULL, 600, NULL, false, false, 'Aluminium'),
  ('Amonio', 'mg/L', 'indicator', 'indicator', 0.50, NULL, NULL, 1.00, NULL, false, false, 'Ammonium'),
  ('Carbono Orgánico total', 'mg/L', 'indicator', 'indicator', 5.0, NULL, NULL, 7.0, NULL, false, false, 'Total organic carbon'),
  ('Cloro combinado residual', 'mg/L', 'indicator', 'indicator', 2.0, NULL, NULL, 3.0, NULL, false, false, 'Combined residual chlorine'),
  ('Cloro libre residual', 'mg/L', 'indicator', 'indicator', 1.0, NULL, NULL, 5.0, NULL, false, false, 'Free residual chlorine'),
  ('Cloruro', 'mg/L', 'indicator', 'indicator', 250, NULL, NULL, NULL, NULL, false, false, 'Chloride'),
  ('Conductividad', 'µS/cm a 20ºC', 'indicator', 'indicator', 2500, NULL, NULL, 4000, NULL, false, false, 'Conductivity'),
  ('Hierro', 'µg/L', 'indicator', 'indicator', 200, NULL, NULL, 600, NULL, false, false, 'Iron'),
  ('Manganeso', 'µg/L', 'indicator', 'indicator', 50, NULL, NULL, 80, NULL, false, false, 'Manganese'),
  ('Oxidabilidad', 'mg O2 /L', 'indicator', 'indicator', 5.0, NULL, NULL, 7.0, NULL, false, false, 'Oxidisability'),
  ('PH', 'Unidades pH', 'indicator', 'indicator', 9.5, NULL, 6.5, 10.0, 4.5, false, false, 'pH'),
  ('Sodio', 'mg/L', 'indicator', 'indicator', 200, NULL, NULL, 600, NULL, false, false, 'Sodium'),
  ('Sulfato', 'mg/L', 'indicator', 'indicator', 250, NULL, NULL, 750, NULL, false, false, 'Sulphate'),
  ('Turbidez', 'UNF', 'indicator', 'indicator', 4.0, NULL, NULL, 6.0, NULL, false, false, 'Turbidity')
) t(param, unit, grp, kind, lim, lim_alt, lim_low, unfit, unfit_low, micro, headline, en);

-- Pesticides and metabolites, one row per name in the files.
INSERT INTO param
SELECT DISTINCT param, 'µg/L', 'pesticides', 'health',
       CASE WHEN regexp_matches(param, '^(PLA|MET): NA_') THEN 0.03 ELSE 0.10 END, NULL, NULL, NULL, NULL, false, false,
       regexp_replace(regexp_replace(param, '^(PLA|MET|ISO): (N?A_)?', ''), '_[0-9-]+$$', '')
FROM result_place WHERE regexp_matches(param, '^(PLA|MET|ISO): ');

CREATE OR REPLACE TABLE meta_window AS
SELECT DATE '${built}' AS built, max(ts)::DATE AS data_through, make_date(${first_year}, 1, 1) AS window_start,
       make_date(${last_year}, 1, 1) AS recent_start, ${first_year} AS first_year, ${last_year} AS last_year,
       DATE '${vintage}' AS vintage
FROM result_place;

-- One row per sample (see 01_load.sql); results keep only what the pages need.
CREATE OR REPLACE TABLE sample AS
SELECT md5(concat_ws('|', n.id, r.punto, r.ts, r.clase, r.tipo, r.lab)) AS sample_id,
       n.id, any_value(r.punto) AS punto, any_value(r.ts)::DATE AS date, any_value(r.clase) AS clase,
       any_value(r.tipo) AS tipo, count(*) AS n_results
FROM result_place r JOIN network n ON n.prov = r.prov AND n.name = r.red
GROUP BY 1, 2;

CREATE OR REPLACE TABLE result AS
SELECT n.id, md5(concat_ws('|', n.id, r.punto, r.ts, r.clase, r.tipo, r.lab)) AS sample_id, r.ts::DATE AS date,
       r.param, r.value, r.unit, r.punto, r.clase,
       p.grp, p.kind, p.lim, p.lim_alt, p.lim_low, p.unfit, p.unfit_low, p.micro, p.headline, p.en,
       p.param IS NOT NULL AND r.unit = p.unit AND r.value IS NOT NULL AS compared
FROM result_place r JOIN network n ON n.prov = r.prov AND n.name = r.red
LEFT JOIN param p ON p.param = r.param;

-- fail: 'limit'  health value over its limit (over lim_alt where there is one);
--       'cond'   health value between lim and lim_alt;
--       'unfit'  indicator over its "valor de no aptitud";
--       'micro'  coliform bacteria or coliphages present (under the unfit value);
--       'watchlist' over a watch-list reference value;
--       'indicator' other indicator over its parametric value (listed only).
CREATE OR REPLACE TABLE failure AS
SELECT id, sample_id, date, param, en, value, unit, lim, lim_alt, lim_low, unfit, grp, punto, clase,
       CASE
         WHEN kind = 'health' AND value > coalesce(lim_alt, lim) THEN 'limit'
         WHEN kind = 'health' AND value > lim THEN 'cond'
         WHEN kind = 'watchlist' AND value > lim THEN 'watchlist'
         WHEN kind = 'indicator' AND (value > unfit OR value < unfit_low) THEN 'unfit'
         WHEN kind = 'indicator' AND micro AND value > lim THEN 'micro'
         WHEN kind = 'indicator' AND (value > lim OR value < lim_low) THEN 'indicator'
       END AS fail,
       false AS open
FROM result WHERE compared
  AND (value > lim OR value < lim_low);

-- open: a 'limit' failure on the network's latest test date for that parameter.
CREATE OR REPLACE TEMP TABLE last_test AS
SELECT r.id, r.param, max(r.date) AS last_date
FROM result r SEMI JOIN (SELECT DISTINCT id, param FROM failure WHERE fail = 'limit') f USING (id, param)
WHERE r.compared GROUP BY 1, 2;

UPDATE failure f SET open = true FROM last_test l
WHERE f.id = l.id AND f.param = l.param AND f.date = l.last_date AND f.fail = 'limit';

CREATE OR REPLACE TABLE failure AS
SELECT *, bool_or(open) OVER (PARTITION BY id, param) AS param_open FROM failure;

CREATE OR REPLACE TABLE open_failure AS SELECT * FROM failure WHERE open;

-- One card per network and health group: latest headline result, samples
-- with the group tested, failures, state (same rule as the network).
-- No row = not tested in the window.
CREATE OR REPLACE TABLE network_card AS
WITH g AS (
    SELECT id, grp, count(DISTINCT sample_id) AS n, max(date) AS last_test,
           arg_max(struct_pack(value := value, unit := unit, lim := lim, date := date, name := en,
                               over := value > coalesce(lim_alt, lim)),
                   (date, value)) FILTER (headline) AS h
    FROM result WHERE compared AND kind = 'health'
    GROUP BY 1, 2
), f AS (
    SELECT id, grp, count(*) FILTER (fail = 'limit') AS n_over, max(date) FILTER (fail = 'limit') AS last_over,
           count(*) FILTER (fail = 'cond' AND param IN ('Boro', 'Selenio')) AS n_cond,
           count(*) FILTER (fail = 'cond' AND param IN ('Clorato', 'Clorito')) AS n_cond_dbp,
           bool_or(open) AS open, list(DISTINCT en ORDER BY en) FILTER (fail IN ('limit', 'cond'))[1:6] AS over_names
    FROM failure WHERE fail IN ('limit', 'cond') GROUP BY 1, 2
)
SELECT g.id, g.grp,
       list_position(['lead', 'pfas', 'nitrate', 'arsenic', 'bacteria', 'pesticides', 'byproducts', 'other'], g.grp) AS grp_order,
       CASE WHEN f.open THEN 'act' WHEN f.n_over > 0 OR f.n_cond > 0 THEN 'watch' ELSE 'ok' END AS state,
       g.n, g.last_test,
       g.h.name AS name, g.h.value AS value, g.h.unit AS unit, g.h.lim AS lim, g.h.date AS date, g.h.over AS over,
       coalesce(f.n_over, 0) AS n_over, f.last_over, coalesce(f.n_cond, 0) AS n_cond,
       coalesce(f.n_cond_dbp, 0) AS n_cond_dbp, f.over_names
FROM g LEFT JOIN f USING (id, grp);

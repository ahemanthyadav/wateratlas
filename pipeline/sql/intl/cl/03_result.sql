-- result: one row per service x parameter x month, from the SISS monthly files.
--
-- verdict (SISS's own evaluation, column EVALUACIÓN, footnote number removed):
--   pass          "Cumple"
--   fail          "No Cumple (n)". Footnote (01): the monthly average met the
--                 limit but one or more samples exceeded it, which NCh409/1 does
--                 not allow; (02): SISS is taking administrative action.
--   not_reported  "No Informado": the company did not report the parameter.
--   no_service    "Sin Servicio": no water was being delivered (ESETO,
--                 Totoralillo, drought).
--   pending       "En Evaluación" / "En revisión".
-- measured: the row carries a value (the monthly average of the company's own
-- samples, VALOR PROMEDIO) or a failure. Parameters controlled twice a year or
-- yearly are repeated every month as "Cumple" with an empty value; those months
-- are not tests and are not counted as such.
--
-- param: the NCh409/1:2005 parameter list as SISS prints it, with its type:
--   I   microbiological (total coliforms) and turbidity
--   II  "elementos o sustancias químicas de importancia para la salud":
--       essential and non-essential elements, organic substances, pesticides,
--       disinfection by-products
--   IV  organoleptic (colour, odour, taste, ammonia, chloride, pH, sulfate,
--       dissolved solids, phenolic compounds)
--   V   disinfection (free residual chlorine, required between 0.2 and 2.0 mg/L)
-- health = Type I microbiological and Type II: what the status calls
-- "health-based". Turbidity (Type I, but an indicator of treatment) and Types
-- IV and V are indicators.

CREATE TABLE param AS
SELECT * FROM (VALUES
    ('COLIFORMES TOTALES', 'Total coliform bacteria', 'bacteria', 'I', true, 1),
    ('ARSÉNICO', 'Arsenic', 'arsenic', 'II', true, 2),
    ('PLOMO', 'Lead', 'lead', 'II', true, 3),
    ('NITRATOS', 'Nitrate', 'nitrate', 'II', true, 4),
    ('NITRITOS', 'Nitrite', 'nitrate', 'II', true, 4),
    ('RAZÓN NITRATOS + NITRITOS', 'Nitrate + nitrite (sum of ratios to the limits)', 'nitrate', 'II', true, 4),
    ('CADMIO', 'Cadmium', 'metals', 'II', true, 5),
    ('CIANURO', 'Cyanide', 'metals', 'II', true, 5),
    ('MERCURIO', 'Mercury', 'metals', 'II', true, 5),
    ('CROMO TOTAL', 'Chromium (total)', 'metals', 'II', true, 5),
    ('COBRE TOTAL', 'Copper (total)', 'metals', 'II', true, 5),
    ('FLUORURO', 'Fluoride', 'metals', 'II', true, 5),
    ('SELENIO', 'Selenium', 'metals', 'II', true, 5),
    ('HIERRO TOTAL', 'Iron (total)', 'metals', 'II', true, 5),
    ('MANGANESO TOTAL', 'Manganese (total)', 'metals', 'II', true, 5),
    ('MAGNESIO', 'Magnesium', 'metals', 'II', true, 5),
    ('ZINC', 'Zinc', 'metals', 'II', true, 5),
    ('TRIHALOMETANOS', 'Trihalomethanes (sum of ratios to the limits)', 'dbp', 'II', true, 6),
    ('TRICLOROMETANO', 'Chloroform', 'dbp', 'II', true, 6),
    ('BROMODICLOROMETANO', 'Bromodichloromethane', 'dbp', 'II', true, 6),
    ('DIBROMOCLOROMETANO', 'Dibromochloromethane', 'dbp', 'II', true, 6),
    ('TRIBROMOMETANO', 'Bromoform', 'dbp', 'II', true, 6),
    ('MONOCLORAMINAS', 'Monochloramine', 'dbp', 'II', true, 6),
    ('TETRACLOROETENO', 'Tetrachloroethene', 'organics', 'II', true, 7),
    ('BENCENO', 'Benzene', 'organics', 'II', true, 7),
    ('TOLUENO', 'Toluene', 'organics', 'II', true, 7),
    ('XILENOS', 'Xylenes', 'organics', 'II', true, 7),
    ('DDT + DDD + DDE', 'DDT + DDD + DDE', 'organics', 'II', true, 7),
    ('2,4 - D', '2,4-D', 'organics', 'II', true, 7),
    ('LINDANO', 'Lindane', 'organics', 'II', true, 7),
    ('METOXICLORO', 'Methoxychlor', 'organics', 'II', true, 7),
    ('PENTACLOROFENOL', 'Pentachlorophenol', 'organics', 'II', true, 7),
    ('TURBIEDAD', 'Turbidity', 'turbidity', 'I', false, 8),
    ('CLORO LIBRE RESIDUAL', 'Free residual chlorine', 'chlorine', 'V', false, 9),
    ('COLOR VERDADERO', 'Colour', 'taste', 'IV', false, 10),
    ('OLOR', 'Odour', 'taste', 'IV', false, 10),
    ('SABOR', 'Taste', 'taste', 'IV', false, 10),
    ('AMONIACO', 'Ammonia', 'taste', 'IV', false, 10),
    ('CLORUROS', 'Chloride', 'taste', 'IV', false, 10),
    ('PH', 'pH', 'taste', 'IV', false, 10),
    ('SULFATOS', 'Sulfate', 'taste', 'IV', false, 10),
    ('SÓLIDOS DISUELTOS TOTALES', 'Total dissolved solids', 'taste', 'IV', false, 10),
    ('COMPUESTOS FENÓLICOS', 'Phenolic compounds', 'taste', 'IV', false, 10)
) t(param, name, grp, nch_type, health, grp_order);

-- Old (company, service) pairs -> the service id in the latest file.
CREATE TABLE service_alias AS
WITH pairs AS (SELECT DISTINCT company, service FROM raw_row),
uniq AS (SELECT service, any_value(id) AS id FROM service GROUP BY 1 HAVING count(*) = 1)
SELECT p.company, p.service, coalesce(s.id, u.id) AS id
FROM pairs p
LEFT JOIN service s USING (company, service)
LEFT JOIN uniq u ON u.service = p.service AND s.id IS NULL;

CREATE TABLE result AS
SELECT a.id,
       make_date(left(r.ym, 4)::INT, right(r.ym, 2)::INT, 1) AS month,
       r.param, p.name, p.grp, p.nch_type, p.health, p.grp_order,
       replace(r.lim, ',', '.') AS lim, nullif(r.unit, '') AS unit,
       nullif(r.value, '') AS value_raw,
       try_cast(replace(r.value, ',', '.') AS DOUBLE) AS value,
       CASE WHEN r.verdict = 'Cumple' THEN 'pass'
            WHEN r.verdict LIKE 'No Cumple%' THEN 'fail'
            WHEN r.verdict = 'No Informado' THEN 'not_reported'
            WHEN r.verdict LIKE 'Sin Servicio%' THEN 'no_service'
            WHEN r.verdict LIKE 'En %' THEN 'pending'
       END AS verdict,
       try_cast(regexp_extract(r.verdict, '\((\d+)\)', 1) AS INT) AS note,
       r.verdict AS verdict_raw
FROM raw_row r
JOIN service_alias a USING (company, service)
JOIN param p USING (param)
WHERE a.id IS NOT NULL;

ALTER TABLE result ADD COLUMN measured BOOLEAN;
UPDATE result SET measured = (value_raw IS NOT NULL OR verdict = 'fail') WHERE true;

CREATE TABLE meta_window AS
SELECT max(month) AS data_through,
       min(month) AS history_start,
       (max(month) - INTERVAL 11 MONTH)::DATE AS window_start,
       '${built}'::DATE AS built
FROM result;

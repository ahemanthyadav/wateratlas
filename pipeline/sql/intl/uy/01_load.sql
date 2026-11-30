-- result: one row per sample x parameter from OSE's two "Calidad de agua" files
-- (bacteriology and physico-chemistry). OSE keeps one result per sample and
-- parameter, "the least favourable value" when a sample was analysed twice.
-- Sample IDs are pseudonymised; a sample has no date, only a year and quarter,
-- and no sampling point (network, plant or tap) is given.
--
-- value_num is the number in `valor` (decimal comma or point), NULL for text
-- results. below = the lab reported "<x" (below the method's reporting limit).
-- implausible = numbers that cannot be real readings and are left out of every
-- count: pH outside 3–12 (e.g. "251", "1,6") and integers written with a
-- leading zero ("017", "02"), whose decimal point was lost.

CREATE TABLE result AS
SELECT ANIO::INTEGER AS year,
       right(trim(TRIMESTRE), 1)::INTEGER AS quarter,
       ANIO::INTEGER * 4 + right(trim(TRIMESTRE), 1)::INTEGER - 1 AS qi,
       trim(DEPARTAMENTO) AS dept_ose,
       trim(LOCALIDAD) AS loc_ose,
       trim(LABORATORIO) AS lab,
       CASE PARAMETRO
         WHEN 'ESCHERICHIA COLI' THEN 'ecoli'
         WHEN 'COLIFORMES TOTALES' THEN 'coliforms'
         WHEN 'TURBIDEZ' THEN 'turbidity'
         WHEN 'PH' THEN 'ph'
         WHEN 'COLOR VERDADERO' THEN 'colour'
         WHEN 'OLOR' THEN 'odour'
       END AS param,
       PARAMETRO AS param_ose,
       trim(METODO) AS method,
       ID_MUESTRA_M AS sample_id,
       trim(VALOR) AS value,
       try_cast(replace(ltrim(trim(VALOR), '<>'), ',', '.') AS DOUBLE) AS value_num,
       trim(VALOR) LIKE '<%' AS below,
       trim(VALOR) LIKE '>%' AS above_sign
FROM read_csv(['${bacteria}', '${physchem}'], delim = ';', header = true, all_varchar = true,
              union_by_name = true);

ALTER TABLE result ADD COLUMN implausible BOOLEAN;
UPDATE result SET implausible =
    (param = 'ph' AND (value_num < 3 OR value_num > 12))
    OR (param IN ('turbidity', 'colour') AND regexp_matches(value, '^0[0-9]+$$'));

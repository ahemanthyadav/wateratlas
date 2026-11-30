-- Load the SINAC citizen files (one CSV per Access table, dumped by
-- pipeline/intl/es_access.py) into one table of results.
--
-- Each row of the ministry's files is one analysis result: autonomous
-- community, province, municipality and distribution network (names only, no
-- codes), the operator (organismo gestor), the sampling point, the sampling
-- date and time, the laboratory, the kind of bulletin (operator's own control
-- "Autocontrol", health-authority "Vigilancia sanitaria", confirmation and
-- incident follow-up, studies), the type of analysis, the parameter name, the
-- quantified value and its unit. There is NO sample identifier, NO legal
-- limit, NO "<" qualifier and NO verdict (apta / no apta) in the files: the
-- limits are applied here from Real Decreto 3/2023 (03_results.sql).
--
-- sample: one row per (network, sampling point, date-time, bulletin class,
-- analysis type, laboratory); results are attached to it through sample_id.

CREATE TABLE raw AS
SELECT trim(regexp_replace("Comunidad Autónoma", '^[0-9]+\s*', '')) AS ccaa,
       trim("Provincia") AS prov_name,
       trim("Municipio") AS muni_name,
       trim("Red Distribución") AS red,
       nullif(trim("Organismo gestor"), '') AS gestor,
       trim("Punto Muestreo") AS punto,
       try_cast("Fecha toma de muestra" AS TIMESTAMP) AS ts,
       trim(CAST("Laboratorio" AS VARCHAR)) AS lab,
       trim("Clase de boletín") AS clase,
       trim("Tipo de análisis") AS tipo,
       trim("Denominación del parámetro") AS param,
       try_cast("Valor cuantificado" AS DOUBLE) AS value,
       trim("Unidad de medida") AS unit
FROM read_csv(${files}, all_varchar = true, union_by_name = true, header = true)
WHERE "Red Distribución" IS NOT NULL AND "Denominación del parámetro" IS NOT NULL;

-- Results dated after the file's data year are typing errors; keep the window
-- to the years loaded.
DELETE FROM raw WHERE ts IS NULL OR year(ts) < ${first_year} OR year(ts) > ${last_year};

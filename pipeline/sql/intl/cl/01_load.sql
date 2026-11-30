-- One SISS monthly file ("Detalle por servicios", sheet "Detalle por Servicio").
-- Rows 1-12 are notes and the title; row 13 is the header (CONCESIONARIA,
-- SERVICIO, PARÁMETRO, LÍMITE, UNIDADES, VALOR PROMEDIO, EVALUACIÓN); data
-- starts at row 14. Everything is read as text: numbers use a decimal comma
-- and the value column mixes numbers with words ("Ausencia", "Sin Olor").

CREATE TABLE IF NOT EXISTS raw_row (
    ym VARCHAR, company VARCHAR, service VARCHAR, param VARCHAR,
    lim VARCHAR, unit VARCHAR, value VARCHAR, verdict VARCHAR
);

INSERT INTO raw_row
SELECT '${ym}', trim(A), trim(B), trim(C), trim(D), trim(E), trim(F), trim(G)
FROM read_xlsx('${file}', header = false, all_varchar = true, range = 'A14:G40000', stop_at_empty = false)
WHERE A IS NOT NULL AND trim(A) <> '';

-- The notes block (numbered footnotes the verdicts refer to), kept per month.
CREATE TABLE IF NOT EXISTS raw_note (ym VARCHAR, note VARCHAR);
INSERT INTO raw_note
SELECT '${ym}', trim(A)
FROM read_xlsx('${file}', header = false, all_varchar = true, range = 'A1:A12', stop_at_empty = false)
WHERE A LIKE '(%';

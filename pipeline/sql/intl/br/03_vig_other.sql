-- Vigilância demais parâmetros (one file, all years; only ${first_year}
-- onwards is kept): the health sector's own samples of the chemical,
-- organoleptic and radioactivity parameters. The legal maximum is written into
-- the parameter name ("Chumbo - VMP: 0,01 mg/L"); it is split off here.
-- Parameters with no VMP in their name (protozoa, chlorophyll and other
-- intake parameters) are left out.
INSERT INTO result
WITH src AS (
    SELECT *, trim("Parâmetro (demais parâmetros)") AS praw,
           CASE WHEN upper("Procedência da Coleta") LIKE 'INTRA%' THEN 'building'
                WHEN upper("Ponto de Coleta") LIKE 'SA%DA DE TRATAMENTO%'
                  OR upper("Procedência da Coleta") LIKE 'ESTA%' THEN 'plant'
                ELSE 'network' END AS pt
    FROM read_csv('${csv}', delim = ';', header = true, all_varchar = true, quote = '"')
    WHERE "Tipo da Forma de Abastecimento" IN ('SAA', 'SAC')
      AND try_cast("Ano" AS INTEGER) >= ${first_year}
      AND upper("Procedência da Coleta") NOT LIKE '%CAPTA%'
      AND coalesce(upper("Ponto de Coleta"), '') NOT LIKE '%PR%-DESINFEC%'
      AND "Código Forma de abastecimento" IS NOT NULL
      AND "Resultado" IS NOT NULL
)
SELECT 'vigilancia', "Código IBGE" || '|' || "Número da amostra",
       "Código Forma de abastecimento", "Tipo da Forma de Abastecimento", "Código IBGE",
       NULL, "Nome da Forma de Abastecimento",
       try_strptime(left("Data da Coleta", 10), '%Y/%m/%d')::DATE,
       pt, concat_ws(' · ', "Procedência da Coleta", "Ponto de Coleta"),
       "Grupo de parâmetros",
       trim(regexp_replace(praw, '\s*-\s*VMP:.*$$', '')),
       nullif(trim(regexp_extract(praw, 'VMP:\s*[0-9.,]+\s*(.*)$$', 1)), ''),
       try_cast(replace(regexp_extract(praw, 'VMP:\s*([0-9.,]*[0-9])', 1), ',', '.') AS DOUBLE),
       NULL,
       trim("Resultado"),
       try_cast(replace(trim("Resultado"), ',', '.') AS DOUBLE),
       NULL
FROM src
WHERE praw LIKE '%VMP:%';

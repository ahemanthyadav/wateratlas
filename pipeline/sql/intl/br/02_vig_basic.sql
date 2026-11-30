-- Vigilância parâmetros básicos (${year}): the health sector's own samples of
-- the basic parameters. The file gives no legal limit, so each parameter gets
-- the limit SISAGUA itself uses to class the operators' monthly results
-- (Portaria GM/MS 888/2021): E. coli and total coliforms absent in 100 mL;
-- fluoride 1.5 mg/L; turbidity 5.0 uT; apparent colour 15 uH; free chlorine
-- 0.2 to 5.0 mg/L (the 0.2 minimum applies in the network); pH 6.0 to 9.0.
-- Combined chlorine and chlorine dioxide are rare and left out.
INSERT INTO result
WITH src AS (
    SELECT *,
           CASE WHEN PARAMETRO ILIKE 'Escherichia coli%' THEN 'Escherichia coli'
                WHEN PARAMETRO ILIKE 'Coliformes totais%' THEN 'Coliformes totais'
                WHEN PARAMETRO ILIKE 'Fluoreto%' THEN 'Fluoreto'
                WHEN PARAMETRO ILIKE 'Turbidez%' THEN 'Turbidez'
                WHEN PARAMETRO ILIKE 'Cloro residual livre%' THEN 'Cloro residual livre'
                WHEN PARAMETRO ILIKE 'Cor%' THEN 'Cor aparente'
                WHEN PARAMETRO = 'pH' THEN 'pH' END AS p,
           CASE WHEN upper(TP_PROCEDENCIA_COLETA) LIKE 'INTRA%' THEN 'building'
                WHEN upper(TP_PONTO_COLETA) LIKE 'SA%DA DE TRATAMENTO%'
                  OR upper(TP_PROCEDENCIA_COLETA) LIKE 'ESTA%' THEN 'plant'
                ELSE 'network' END AS pt
    FROM read_csv('${csv}', delim = ';', header = true, all_varchar = true, quote = '"')
    WHERE TP_ABASTECIMENTO IN ('SAA', 'SAC')
      AND upper(TP_PROCEDENCIA_COLETA) NOT LIKE '%CAPTA%'
      AND coalesce(upper(TP_PONTO_COLETA), '') NOT LIKE '%PR%-DESINFEC%'
      AND NU_SOLUCAO_ABASTECIMENTO IS NOT NULL
      AND RESULTADO IS NOT NULL
)
SELECT 'vigilancia', CO_MUNICIPIO_IBGE || '|' || NU_AMOSTRA,
       NU_SOLUCAO_ABASTECIMENTO, TP_ABASTECIMENTO, CO_MUNICIPIO_IBGE,
       NULL, NO_SOLUCAO_ABASTECIMENTO,
       try_strptime(left(DT_COLETA, 10), '%Y/%m/%d')::DATE,
       pt, concat_ws(' · ', TP_PROCEDENCIA_COLETA, TP_PONTO_COLETA),
       'Parâmetros básicos', p,
       CASE p WHEN 'Fluoreto' THEN 'mg/L' WHEN 'Cloro residual livre' THEN 'mg/L'
              WHEN 'Turbidez' THEN 'uT' WHEN 'Cor aparente' THEN 'uH' END,
       CASE p WHEN 'Fluoreto' THEN 1.5 WHEN 'Turbidez' THEN 5.0 WHEN 'Cor aparente' THEN 15.0
              WHEN 'Cloro residual livre' THEN 5.0 WHEN 'pH' THEN 9.0 END,
       CASE WHEN p = 'pH' THEN 6.0 WHEN p = 'Cloro residual livre' AND pt <> 'plant' THEN 0.2 END,
       trim(RESULTADO),
       try_cast(replace(trim(RESULTADO), ',', '.') AS DOUBLE),
       CASE WHEN p IN ('Escherichia coli', 'Coliformes totais') THEN upper(trim(RESULTADO)) LIKE 'PRESEN%' END
FROM src
WHERE p IS NOT NULL;

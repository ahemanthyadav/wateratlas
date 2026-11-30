-- Controle semestral (${year}): the operators' six-monthly results for the
-- chemical, organoleptic and radioactivity parameters, one row per sample and
-- parameter, each with its legal maximum (VMP, decimal point) and the result
-- (decimal comma, or MENOR_LD / MENOR_LQ for a non-detect).
INSERT INTO result
SELECT 'controle',
       concat_ws('|', NU_SOLUCAO_ABASTECIMENTO, DT_COLETA, PT_MONITORAMENTO, coalesce(NO_ETA, ''), coalesce(AMOSTRA, '')),
       NU_SOLUCAO_ABASTECIMENTO, TP_ABASTECIMENTO, CO_MUNICIPIO_IBGE,
       NO_INSTITUICAO, NO_SOLUCAO_ABASTECIMENTO,
       try_strptime(DT_COLETA, '%d/%m/%Y')::DATE,
       CASE WHEN upper(PT_MONITORAMENTO) LIKE 'SA%DA DO TRATAMENTO%' THEN 'plant' ELSE 'network' END,
       PT_MONITORAMENTO,
       GRUPO_PARAMETROS, trim(PAARAMETRO), UNIDADE,
       try_cast(VMP AS DOUBLE), NULL,
       trim(RESULTADO),
       try_cast(replace(trim(RESULTADO), ',', '.') AS DOUBLE),
       NULL
FROM read_csv('${csv}', delim = ';', header = true, all_varchar = true, quote = '"')
WHERE TP_ABASTECIMENTO IN ('SAA', 'SAC')
  AND upper(PT_MONITORAMENTO) NOT LIKE '%CAPTA%'
  AND NU_SOLUCAO_ABASTECIMENTO IS NOT NULL
  AND RESULTADO IS NOT NULL;

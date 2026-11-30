-- Controle mensal, parâmetros básicos (${year}): the operators' monthly
-- report, already counted by SISAGUA ("Campo" names the count, "Valor" holds
-- it). Kept: the number of samples analysed and the counts outside a limit,
-- for the parameters used on the site. Pre-disinfection points are left out.
INSERT INTO ctl_month
WITH src AS (
    SELECT *,
           CASE WHEN "Parâmetro" ILIKE 'Escherichia coli%' THEN 'Escherichia coli'
                WHEN "Parâmetro" ILIKE 'Coliformes totais%' THEN 'Coliformes totais'
                WHEN "Parâmetro" ILIKE 'Fluoreto%' THEN 'Fluoreto'
                WHEN "Parâmetro" ILIKE 'Turbidez%' THEN 'Turbidez'
                WHEN "Parâmetro" ILIKE 'Cloro Residual Livre%' THEN 'Cloro residual livre'
                WHEN "Parâmetro" ILIKE 'Cor%' THEN 'Cor aparente'
                WHEN "Parâmetro" = 'pH' THEN 'pH' END AS p
    FROM read_csv('${csv}', delim = ';', header = true, all_varchar = true, quote = '"')
    WHERE "Tipo da Forma de Abastecimento" IN ('SAA', 'SAC')
      AND upper("Ponto de Monitoramento") NOT LIKE '%PR%-DESINFEC%'
      AND "Código Forma de abastecimento" IS NOT NULL
)
SELECT "Código Forma de abastecimento", "Tipo da Forma de Abastecimento", "Código IBGE",
       "Nome da Instituição", "Nome da Forma de Abastecimento",
       try_cast("Ano de referência" AS INTEGER), try_cast("Mês de referência" AS INTEGER),
       CASE WHEN upper("Ponto de Monitoramento") LIKE 'SA%DA DO TRATAMENTO%' THEN 'plant' ELSE 'network' END,
       "Ponto de Monitoramento", p, "Campo",
       try_cast(replace("Valor", ',', '.') AS DOUBLE)
FROM src
WHERE p IS NOT NULL
  AND ("Campo" ILIKE 'N%mero de amostras analisadas' OR "Campo" ILIKE '%presen%'
       OR "Campo" ~ '^N.mero de dados (> 1,5 mg/L|> 5,0 uT|< 0,2 mg/L|> 5,0 mg/L|> 15,0 uH|< 6,0|> 9,0)\s*$$');

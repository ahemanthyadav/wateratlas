-- Reference tables and the window.
--
-- municipio_ref  IBGE municípios (7-digit code; SISAGUA uses the first 6
--                digits), with state, region and the latest IBGE population
--                estimate.
-- cadastro       SISAGUA register of population served: one row per (system,
--                município) from the latest year each system was registered in
--                ${first_year} or later. pop = NU_VALOR_POPULACAO_ESTIMADA.
-- meta_window    window_start = 1 January of the latest full year
--                (${first_year}); data_through = latest sample date not after
--                the build date (monthly reports of the current month are
--                dated to it); recent_start = data_through minus 12 months.

CREATE TABLE municipio_ref AS
SELECT m.id::VARCHAR AS code, left(m.id::VARCHAR, 6) AS mun6, m.nome AS name,
       coalesce(m.microrregiao.mesorregiao.UF.sigla, m."regiao-imediata"."regiao-intermediaria".UF.sigla) AS uf,
       coalesce(m.microrregiao.mesorregiao.UF.nome, m."regiao-imediata"."regiao-intermediaria".UF.nome) AS uf_name,
       coalesce(m.microrregiao.mesorregiao.UF.regiao.nome, m."regiao-imediata"."regiao-intermediaria".UF.regiao.nome) AS region,
       p.pop
FROM read_json('${municipios}', maximum_object_size = 100000000) m
LEFT JOIN (
    SELECT s.localidade.id AS code, try_cast(json_extract_string(s.serie::JSON, '$$.*')[1] AS INTEGER) AS pop
    FROM (SELECT unnest(r.series) AS s
          FROM (SELECT unnest(resultados) AS r FROM read_json('${populacao}', maximum_object_size = 100000000)))
) p ON p.code = m.id::VARCHAR;

-- SISAGUA codes for Distrito Federal's administrative regions (vigilância)
-- are not IBGE codes; they all belong to Brasília (530010).
CREATE TEMP MACRO mun_of(m6) AS CASE WHEN left(m6, 2) = '53' THEN '530010' ELSE m6 END;

CREATE TABLE cadastro_raw AS
SELECT NU_SOLUCAO_ABASTECIMENTO AS code, TP_ABASTECIMENTO AS tipo, mun_of(CO_MUNICIPIO_IBGE) AS mun6,
       try_cast(NU_ANO AS INTEGER) AS year, NO_SOLUCAO_ABASTECIMENTO AS name,
       NO_EMPRESA AS inst, SG_EMPRESA AS inst_short, TP_ABRANGENCIA AS inst_scope,
       try_cast(NU_VALOR_POPULACAO_ESTIMADA AS DOUBLE) AS pop,
       FILTRACAO = 'Sim' AS filtration, DESINFECCAO = 'Sim' AS disinfection,
       CAPTACAO_SUPERFICIAL = 'Sim' AS surface, CAPTACAO_SUBTERRANEA = 'Sim' AS ground,
       try_strptime(left(DT_INCLUSAO_REGISTRO, 19), '%Y/%m/%d %H:%M:%S') AS registered
FROM read_csv('${cadastro}', delim = ';', header = true, all_varchar = true, quote = '"')
WHERE TP_ABASTECIMENTO IN ('SAA', 'SAC') AND try_cast(NU_ANO AS INTEGER) >= ${first_year};

-- One row per (system, município): the latest year, latest registration in it.
CREATE TABLE cadastro AS
WITH last_year AS (SELECT code, max(year) AS year FROM cadastro_raw GROUP BY 1)
SELECT c.code, any_value(c.tipo) AS tipo, c.mun6, c.year,
       arg_max(c.name, c.registered) AS name, arg_max(c.inst, c.registered) AS inst,
       arg_max(c.inst_short, c.registered) AS inst_short, arg_max(c.inst_scope, c.registered) AS inst_scope,
       arg_max(c.pop, c.registered) AS pop,
       arg_max(c.filtration, c.registered) AS filtration, arg_max(c.disinfection, c.registered) AS disinfection,
       arg_max(c.surface, c.registered) AS surface, arg_max(c.ground, c.registered) AS ground
FROM cadastro_raw c JOIN last_year USING (code, year)
GROUP BY c.code, c.mun6, c.year;
DROP TABLE cadastro_raw;

UPDATE result SET mun6 = mun_of(mun6);
UPDATE ctl_month SET mun6 = mun_of(mun6);

CREATE TABLE meta_window AS
WITH d AS (
    SELECT max(date) AS last_sample FROM result WHERE date <= DATE '${built}'
)
SELECT DATE '${built}' AS built, make_date(${first_year}, 1, 1) AS window_start,
       d.last_sample AS data_through,
       d.last_sample - INTERVAL 12 MONTH AS recent_start
FROM d;

ALTER TABLE meta_window ALTER recent_start TYPE DATE;

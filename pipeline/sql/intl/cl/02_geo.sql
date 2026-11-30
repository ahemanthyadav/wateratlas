-- Comunas, service areas and where each service area is.
--
-- comuna: the 345 comunas of OCHA ROLAC's COD-AB table (from BCN; HDX), with
-- the outline from geoBoundaries' simplified copy of the same data. The two are
-- joined by the table's centre point, which lies inside exactly one outline.
-- code = the CUT comuna code (the COD-AB pcode without "CL"). The COD-AB table
-- names comuna 01401 "Tocopilla"; it is Pozo Almonte (Tamarugal province), and
-- is renamed here.
--
-- service: one row per (company, service) in the latest SISS file. Rows from
-- older files whose company has since been renamed or merged (Sacyr Aguas
-- Santiago + Sacyr Aguas Chacabuco -> Sacyr Aguas Metropolitana, Aguas Quepe ->
-- Aguas Araucanía) are attached to the latest company with the same service
-- name, when that name is unique (03_result.sql).
--
-- service_comuna: the comuna(s) a service area is in. SISS gives no geography,
-- so this is derived, in this order of precedence:
--   manual  pipeline/sql/intl/cl/service_place.csv: hand-checked (a blank
--           comuna list means "not identified": the page says so and the service
--           is left off the map);
--   comuna  the service name (or its part before " - " / "(") is the name of a
--           comuna in one of the company's regions;
--   place   the name is a populated place in GeoNames inside the company's
--           regions, and every such place lies in the same comuna.
-- Services not placed by any of these have no comuna.

CREATE MACRO norm(s) AS trim(regexp_replace(regexp_replace(upper(strip_accents(s)), '[^A-Z0-9]+', ' ', 'g'), ' +', ' ', 'g'));

CREATE TABLE region AS
SELECT adm1_pcode AS code,
       regexp_replace(adm1_name, '^Región (de la |del |de |)', '') AS name
FROM read_xlsx('${admin}', sheet = 'chl_admin1', all_varchar = true);
UPDATE region SET name = 'Metropolitana de Santiago' WHERE code = 'CL13';
UPDATE region SET name = 'Aysén' WHERE code = 'CL11';
UPDATE region SET name = 'Magallanes' WHERE code = 'CL12';
UPDATE region SET name = 'Biobío' WHERE code = 'CL08';
UPDATE region SET name = 'O''Higgins' WHERE code = 'CL06';

CREATE TABLE comuna AS
SELECT substr(h.adm3_pcode, 3) AS code,
       CASE WHEN h.adm3_pcode = 'CL01401' THEN 'Pozo Almonte' ELSE h.adm3_name END AS name,
       h.adm2_name AS province, h.adm1_pcode AS region, r.name AS region_name,
       g.geom
FROM read_xlsx('${admin}', sheet = 'chl_admin3', all_varchar = true) h
JOIN region r ON r.code = h.adm1_pcode
JOIN ST_Read('${outlines}') g ON ST_Contains(g.geom, ST_Point(h.center_lon::DOUBLE, h.center_lat::DOUBLE));

-- Regions each company works in (from SISS's list of concessionaires and the
-- companies' own concession descriptions); used only to keep name matches local.
CREATE TABLE company_region AS
SELECT company, unnest(string_split(regions, ';')) AS region FROM (VALUES
    ('AGUAS ANDINAS', 'CL13'), ('AGUAS ANTOFAGASTA', 'CL02'), ('AGUAS ARAUCANIA', 'CL09'),
    ('AGUAS CORDILLERA', 'CL13'), ('AGUAS DE COLINA', 'CL13'), ('AGUAS DECIMA', 'CL14'),
    ('AGUAS DEL ALTIPLANO', 'CL15;CL01'), ('AGUAS DEL VALLE', 'CL04'), ('AGUAS LA SERENA', 'CL04'),
    ('AGUAS MAGALLANES', 'CL12'), ('AGUAS MANQUEHUE', 'CL13'), ('AGUAS PATAGONIA', 'CL11'),
    ('AGUAS SAN PEDRO', 'CL13;CL07;CL10'), ('AGUAS SANTIAGO NORTE', 'CL13'),
    ('AGUAS SANTIAGO PONIENTE (ASP)', 'CL13'), ('BCC', 'CL13'),
    ('COOPERATIVA SANTO DOMINGO (COOPAGUA)', 'CL05'), ('COOPERATIVA SARMIENTO', 'CL07'),
    ('DE LA ESTACION', 'CL13'), ('EMPRESA DE AGUA POTABLE EL COLORADO', 'CL13'),
    ('ESSBIO', 'CL06;CL08;CL16'), ('ESVAL', 'CL05'), ('EXPLOTACIONES SANITARIAS (ESSA)', 'CL13'),
    ('ISLA DE PASCUA (SASIPA)', 'CL05'), ('IZARRA DE LO AGUIRRE', 'CL13'),
    ('LARAPINTA (SELAR)', 'CL13'), ('LO AGUIRRE (EMAPAL)', 'CL13'), ('LO PRADO (SEPRA)', 'CL13'),
    ('MELIPILLA NORTE', 'CL13'), ('NOVAGUAS', 'CL13'), ('NUEVA ATACAMA', 'CL03'), ('NUEVOSUR', 'CL07'),
    ('REMODELACION SAN BORJA (COSSBO)', 'CL13'), ('SACYR AGUAS LAMPA', 'CL13'),
    ('SACYR AGUAS METROPOLITANA', 'CL13'), ('SAN ISIDRO (ESSSI)', 'CL04;CL05;CL09;CL10;CL13'),
    ('SMAPA', 'CL13'), ('SURALIS', 'CL10;CL14'), ('TOTORALILLO (ESETO)', 'CL04')
) t(company, regions);

CREATE TABLE service AS
WITH latest AS (SELECT max(ym) AS ym FROM raw_row)
SELECT DISTINCT company, service
FROM raw_row WHERE ym = (SELECT ym FROM latest);

ALTER TABLE service ADD COLUMN id VARCHAR;
-- Stable, readable id: short company name + service name.
UPDATE service SET id = lower(replace(norm(
    coalesce(nullif(regexp_extract(company, '\(([^)]+)\)', 1), ''), company) || ' ' || service), ' ', '-'))
WHERE true;
-- Short company shown on pages: the acronym in brackets when there is one, kept upper case.
ALTER TABLE service ADD COLUMN company_short VARCHAR;
UPDATE service SET company_short = coalesce(nullif(regexp_extract(company, '\(([^)]+)\)', 1), ''), company) WHERE true;

-- GeoNames populated places, located in a comuna.
CREATE TABLE place AS
WITH p AS (
    SELECT column00 AS gid, column01 AS name, column03 AS alt,
           column04::DOUBLE AS lat, column05::DOUBLE AS lon
    FROM read_csv('${geonames}', delim = '\t', header = false, quote = '', all_varchar = true)
    WHERE column06 = 'P'
)
SELECT p.gid, p.name, p.alt, c.code, c.region
FROM p JOIN comuna c ON ST_Contains(c.geom, ST_Point(p.lon, p.lat));

CREATE TABLE place_name AS
SELECT DISTINCT gid, code, region, norm(n) AS n
FROM (SELECT gid, code, region, unnest(list_append(string_split(coalesce(alt, ''), ','), name)) AS n FROM place)
WHERE norm(n) <> '';

CREATE TABLE service_place_csv AS
SELECT company, service, coalesce(comunas, '') AS comunas, note
FROM read_csv('${manual}', header = true, all_varchar = true);

CREATE TABLE service_comuna AS
WITH s AS (
    SELECT company, service, norm(service) AS n,
           norm(regexp_replace(service, '\s*(\(.*\)|\s-\s.*)$$', '')) AS n2
    FROM service
), manual AS (
    SELECT m.company, m.service, c.code, 'manual' AS method
    FROM service_place_csv m, unnest(string_split(m.comunas, ';')) AS u(cname)
    JOIN comuna c ON norm(c.name) = norm(u.cname)
    WHERE trim(u.cname) <> ''
), by_comuna AS (
    SELECT s.company, s.service, c.code, 'comuna' AS method
    FROM s JOIN company_region cr USING (company)
    JOIN comuna c ON c.region = cr.region AND norm(c.name) IN (s.n, s.n2)
), by_place AS (
    SELECT s.company, s.service, any_value(p.code) AS code, 'place' AS method
    FROM s JOIN company_region cr USING (company)
    JOIN place_name p ON p.region = cr.region AND p.n IN (s.n, s.n2)
    GROUP BY 1, 2 HAVING count(DISTINCT p.code) = 1
)
SELECT * FROM manual
UNION ALL
SELECT * FROM by_comuna
WHERE (company, service) NOT IN (SELECT company, service FROM service_place_csv)
UNION ALL
SELECT * FROM by_place
WHERE (company, service) NOT IN (SELECT company, service FROM service_place_csv)
  AND (company, service) NOT IN (SELECT company, service FROM by_comuna);

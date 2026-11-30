-- Places: municipality codes and the distribution networks.
--
-- The SINAC files name the province and municipality but give no code. The
-- INE municipality code (5 digits: 2 for the province, 3 for the
-- municipality) comes from IGN's administrative units (ign_unit, loaded by
-- es.py from the INSPIRE WFS; nationalCode = 34 + community + province +
-- the INE code). Names are compared on a key that ignores case, accents,
-- punctuation and where the article is written ("PUERTO DE SANTA MARÍA (EL)"
-- = "El Puerto de Santa María"); bilingual names ("Alicante/Alacant") match on
-- either part.
--
-- province: SINAC province name -> INE province code, by the code most of its
-- municipality names match anywhere in Spain (the files spell provinces
-- differently from year to year: "Alava" / "Araba/Álava", "Coruña (A)").
-- network: one row per distribution network, keyed by (province code,
-- network name): network names repeat across provinces but not within one. Its
-- municipality is the one most of its results name (a handful of networks
-- name two). id = INE code + '-' + the first 6 hex digits of md5(province |
-- network name), stable as long as the ministry keeps the name.

CREATE OR REPLACE MACRO nkey(s) AS trim(regexp_replace(
    regexp_replace(
      regexp_replace(upper(strip_accents(trim(s))), '^(.*?)\s*\(([^)]+)\)$$', '\2 \1'),
      '^(.*?),\s*(EL|LA|LOS|LAS|L''|O|A|OS|AS|ES|SA|SES|ELS|LES|S'')$$', '\2 \1'),
    '[^A-Z0-9]+', ' ', 'g'));

CREATE OR REPLACE TABLE muni_ref AS
SELECT right(u.code, 5) AS code, u.names[1] AS name, left(right(u.code, 5), 2) AS prov,
       substr(u.code, 3, 2) AS ccaa_code, c.names[1] AS ccaa_name, u.names, u.geom
FROM ign_unit u
LEFT JOIN ign_unit c ON c.level = 'Comunidad autónoma' AND c.code = '34' || substr(u.code, 3, 2) || '0000000'
WHERE u.level = 'Municipio' AND right(u.code, 5) NOT LIKE '%000';

CREATE OR REPLACE TABLE prov_ref AS
SELECT substr(code, 5, 2) AS prov, names[1] AS name FROM ign_unit WHERE level = 'Provincia';

-- Every way of writing each municipality's name, and the same without a
-- leading article ("O Riós" = "RIÓS").
CREATE OR REPLACE MACRO nobare(k) AS regexp_replace(k, '^(EL|LA|LOS|LAS|L|O|A|OS|AS|ES|SA|SES|ELS|LES|S|SANT|SANTA) ', '');
CREATE OR REPLACE TEMP TABLE muni_key AS
SELECT DISTINCT code, prov, nkey(k) AS k
FROM (SELECT code, prov, unnest(list_concat(names, flatten(list_transform(names, lambda n: string_split(n, '/'))))) AS k FROM muni_ref);

-- Municipalities renamed or merged since the SINAC record was set up
-- (checked by hand against the IGN names, 2026-11-28).
CREATE OR REPLACE TEMP TABLE muni_alias AS
SELECT * FROM (VALUES
    ('36', 'CANGAS', '36008'),                      -- Cangas de Morrazo
    ('17', 'CASTELL-PLATJA D''ARO', '17048'),       -- Castell d'Aro, Platja d'Aro i s'Agaró
    ('43', 'SANT CARLES DE LA RÀPITA', '43136'),   -- La Ràpita
    ('17', 'MASARAC', '17100'),                     -- Masarac i Vilarnadal
    ('48', 'ARRANKUDIAGA', '48009'),                -- Arrankudiaga-Zollo
    ('31', 'GOÑI', '31118'),                        -- Val de Goñi/Goñerri
    ('32', 'CASTRO CALDELAS', '32023'),             -- O Castro de Caldelas
    ('27', 'ALFOZ', '27002'),                       -- Alfoz do Castrodouro
    ('46', 'ALFARP', '46026'),                      -- Alfarb
    ('31', 'NOÁIN (VALLE DE ELORZ)/NOAIN (ELORTZIBAR)', '31088'),
    ('09', 'SANTA MARÍA RIVARREDONDA', '09353')
) t(prov, muni_name, code);

CREATE OR REPLACE TEMP TABLE sinac_muni AS
SELECT prov_name, muni_name, any_value(ccaa) AS ccaa, count(*) AS n FROM raw GROUP BY 1, 2;

CREATE OR REPLACE TABLE province AS
SELECT prov_name, arg_max(prov, n) AS prov, any_value(ccaa) AS ccaa
FROM (SELECT s.prov_name, k.prov, any_value(s.ccaa) AS ccaa, count(*) AS n
      FROM sinac_muni s JOIN muni_key k ON k.k = nkey(s.muni_name)
      GROUP BY 1, 2)
GROUP BY 1;

-- (province name, municipality name) -> INE code: an exact key, then either
-- half of a bilingual SINAC name, then without a leading article, then the
-- alias list.
CREATE OR REPLACE TABLE muni_match AS
WITH s AS (
    SELECT s.prov_name, s.muni_name, p.prov, s.n,
           nkey(s.muni_name) AS k0,
           list_transform(string_split(s.muni_name, '/'), lambda x: nkey(x)) AS ks
    FROM sinac_muni s LEFT JOIN province p USING (prov_name)
), m1 AS (
    SELECT s.prov_name, s.muni_name,
           coalesce(min(k.code) FILTER (k.k = s.k0), min(k.code)) AS code
    FROM s LEFT JOIN muni_key k ON k.prov = s.prov AND (k.k = s.k0 OR list_contains(s.ks, k.k))
    GROUP BY 1, 2
), m2 AS (
    -- only when the bare name is unique in the province
    SELECT s.prov_name, s.muni_name, CASE WHEN count(DISTINCT k.code) = 1 THEN min(k.code) END AS code
    FROM s JOIN muni_key k ON k.prov = s.prov AND nobare(k.k) = nobare(s.k0)
    GROUP BY 1, 2
)
SELECT s.prov_name, s.muni_name, s.prov, s.n, coalesce(m1.code, m2.code, a.code) AS code
FROM s JOIN m1 USING (prov_name, muni_name)
LEFT JOIN m2 USING (prov_name, muni_name)
LEFT JOIN muni_alias a ON a.prov = s.prov AND a.muni_name = s.muni_name;

CREATE OR REPLACE TABLE result_place AS
SELECT r.*, p.prov, mm.code AS muni
FROM raw r LEFT JOIN province p USING (prov_name)
LEFT JOIN muni_match mm USING (prov_name, muni_name);

CREATE OR REPLACE TABLE network AS
WITH r AS (
    SELECT prov, red, muni, count(*) AS n, arg_max(muni_name, ts) AS muni_name, mode(gestor) AS gestor,
           arg_max(prov_name, ts) AS prov_name, arg_max(ccaa, ts) AS ccaa
    FROM result_place GROUP BY 1, 2, 3
)
SELECT coalesce(arg_max(muni, n), prov || '000') || '-' || left(md5(prov || '|' || red), 6) AS id,
       red AS name, prov, arg_max(prov_name, n) AS prov_name, arg_max(ccaa, n) AS ccaa,
       arg_max(muni, n) AS muni, arg_max(muni_name, n) AS muni_name, arg_max(gestor, n) AS gestor,
       sum(n) AS n_results, count(DISTINCT muni) AS n_munis
FROM r GROUP BY prov, red;

-- Every municipality a network's results name (two for a handful of networks).
CREATE OR REPLACE TABLE network_muni AS
SELECT DISTINCT n.id, r.muni AS code
FROM network n JOIN result_place r ON r.prov = n.prov AND r.red = n.name
WHERE r.muni IS NOT NULL;

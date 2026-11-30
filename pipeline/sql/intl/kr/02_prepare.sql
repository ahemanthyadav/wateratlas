-- Plants, the city/county areas they are grouped in, and every result with its
-- pass/fail against the legal limit.
--
-- LIMITS (params.csv) are quoted from 먹는물 수질기준 및 검사 등에 관한 규칙
-- (Rules on drinking-water quality standards and testing), 별표 1 "먹는물의
-- 수질기준" (as amended 2021-09-16; text in force 2025-10-01), using the value
-- for tap water (수돗물) where the rule gives several. Every limit is worded
-- "…를 넘지 아니할 것" (must not exceed), so a result equal to the limit passes.
-- Kinds:
--   max              value > lim fails
--   max_groundwater  uranium: the limit applies only to tap water whose raw
--                    water is groundwater (수원 = 지하수); elsewhere shown only
--   range            pH: outside lim_lo .. lim fails
--   absent           E. coli, total coliforms: '검출' (detected) fails,
--                    '불검출' (not detected) passes
--   text             odour, taste: '부적합' (unsuitable) fails, '적합' passes
-- Turbidity uses 0.5 NTU, the limit for tap water other than groundwater-fed
-- village and small supplies; the plants in this file are public treatment
-- plants. Manganese uses 0.05 mg/L and hardness 300 mg/L, the tap-water values.
-- Classes: health = 별표 1 sections 2 (inorganic), 3 (organic) and 4
-- (disinfectant and by-products), plus E. coli; indicator = total coliforms,
-- general bacteria and section 5 (aesthetic: 심미적 영향물질).
--
-- AREAS. A plant is grouped under the local government that runs it (the
-- 수도사업자 column: "강원특별자치도 정선군" -> Jeongseon County). Metropolitan
-- cities, Sejong and Jeju run their plants as one supplier, so they are one area.
-- K-water (한국수자원공사) runs multi-regional plants that sell water to several
-- local governments; those are placed in the city or county where the plant
-- stands (소재지), when the file gives it, and are otherwise in no area.
-- The province that merged Jeollanam-do and Gwangju (전남광주통합특별시) keeps
-- Gwangju's five districts as one area, "Gwangju".

CREATE TABLE meta_window AS
SELECT '${built}'::DATE AS built,
       last_day(strptime(max(ym), '%Y-%m'))::DATE AS data_through,
       (strptime(max(ym), '%Y-%m') - INTERVAL 11 MONTH)::DATE AS window_start,
       strptime(min(ym), '%Y-%m')::DATE AS file_start
FROM raw_long;

CREATE TABLE prov_name AS
SELECT ko AS name, sido FROM province
UNION ALL
SELECT unnest(string_split(aliases, '|')) AS name, sido FROM province WHERE aliases IS NOT NULL;

CREATE TABLE area AS
SELECT key AS id, sido, en, ko, en AS province, ko AS province_ko, true AS whole
FROM province WHERE whole
UNION ALL
SELECT p.key || '-' || lower(trim(regexp_replace(regexp_replace(regexp_replace(a.en, '\s*\(.*\)', ''), ' County$$', ''),
                                             '[^A-Za-z0-9]+', '-', 'g'), '-')),
       a.sido, a.en, a.ko, p.en, p.ko, false
FROM area_name a JOIN province p USING (sido);

-- First two words of a supplier or location ("경기도 수원시 장안구" -> 경기도, 수원시) -> area id.
CREATE TABLE place AS
WITH names AS (
    SELECT DISTINCT split_part(s, ' ', 1) AS t1, split_part(s, ' ', 2) AS t2
    FROM (SELECT supplier AS s FROM raw_long UNION SELECT location FROM raw_long WHERE location IS NOT NULL)
)
SELECT n.t1, n.t2,
       CASE WHEN p.whole THEN p.key
            WHEN p.key = 'jeonnam' AND (n.t2 = '광주광역시' OR n.t2 LIKE '%구') THEN 'jeonnam-gwangju'
            ELSE a.id END AS area
FROM names n
LEFT JOIN prov_name pn ON pn.name = n.t1
LEFT JOIN province p ON p.sido = pn.sido
LEFT JOIN area a ON a.sido = p.sido AND a.ko = n.t2 AND NOT a.whole;

CREATE TABLE plant AS
WITH p AS (
    SELECT supplier, facility,
           arg_max(location, date) FILTER (location IS NOT NULL) AS location,
           arg_max(source, date) AS source, arg_max(capacity, date) AS capacity,
           min(date) AS first_sample, max(date) AS last_sample, count(DISTINCT date) AS n_samples
    FROM raw_long GROUP BY ALL
)
SELECT substr(md5(p.supplier || '|' || p.facility), 1, 8) AS id, p.*,
       p.supplier = '한국수자원공사' AS kwater,
       CASE WHEN p.supplier <> '한국수자원공사' THEN ps.area END AS supplier_area,
       pl.area AS location_area,
       coalesce(CASE WHEN p.supplier <> '한국수자원공사' THEN ps.area END, pl.area) AS area
FROM p
LEFT JOIN place ps ON ps.t1 = split_part(p.supplier, ' ', 1) AND ps.t2 = split_part(p.supplier, ' ', 2)
LEFT JOIN place pl ON pl.t1 = split_part(p.location, ' ', 1) AND pl.t2 = split_part(p.location, ' ', 2);

CREATE TABLE result AS
WITH r AS (
    SELECT pl.id AS plant, pl.source, r.date, r.ym, r.val, TRY_CAST(r.val AS DOUBLE) AS value, p.*
    FROM raw_long r
    JOIN plant pl USING (supplier, facility)
    JOIN param p USING (col)
)
SELECT plant, date, ym, key, cls, card, kind, ord, value,
       CASE WHEN value IS NULL THEN val END AS text,
       kind <> 'max_groundwater' OR source = '지하수' AS lim_applies,
       CASE kind
           WHEN 'max' THEN value > lim
           WHEN 'max_groundwater' THEN CASE WHEN source = '지하수' THEN value > lim ELSE false END
           WHEN 'range' THEN value < lim_lo OR value > lim
           WHEN 'absent' THEN CASE val WHEN '불검출' THEN false WHEN '검출' THEN true END
           WHEN 'text' THEN CASE val WHEN '적합' THEN false WHEN '부적합' THEN true END
       END AS over
FROM r;

-- Outlines: each city/county outline is assigned to an area; districts of a
-- city (수원시장안구) join their city; metropolitan cities are dissolved whole.
CREATE TABLE boundary_area AS
SELECT b.sggcd, b.sggnm,
       CASE WHEN p.whole THEN p.key
            WHEN p.key = 'jeonnam' AND b.sggnm LIKE '%구' THEN 'jeonnam-gwangju'
            ELSE a.id END AS area,
       b.geom
FROM boundary b
JOIN province p ON p.sido = b.sidocd
LEFT JOIN area a ON a.sido = b.sidocd AND NOT a.whole
     AND a.ko = coalesce(nullif(regexp_extract(b.sggnm, '^(.+?시).+구$$', 1), ''), b.sggnm);

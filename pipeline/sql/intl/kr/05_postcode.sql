-- Postcode search (postcodes.json). Korean postcodes (우편번호) are the 5-digit
-- numbers of the national basic zones (국가기초구역). Source: Korea Post's 범위주소
-- DB (road-name address ranges), one row per postcode x city/county x road x
-- range of building numbers; every postcode in use has at least one row.
--
-- postcode: one row per postcode x area it leads to. The province and the first
-- word of the city/county ("수원시 장안구" -> 수원시) are matched to `area` the same
-- way as suppliers (02_prepare.sql): metropolitan cities, Sejong and Jeju are one
-- area each, Gwangju's districts are "jeonnam-gwangju". `n` (address ranges in
-- that area) orders the areas of a postcode that spans several, largest first.
-- `has_page`: the area has a plant in the K-water file, so /kr/area/<id> exists.
-- The full 5-digit code is kept: the official numbering (juso.go.kr) describes
-- the code as 2 digits for the province and 3 for a serial number, not a city
-- prefix.

CREATE TABLE postcode_raw AS
SELECT 우편번호 AS pc, 시도 AS sido_ko, coalesce(시군구, '') AS sgg_ko
FROM read_csv('${postcodes}', delim = '|', header = true, all_varchar = true, quote = '', encoding = 'utf-8');

CREATE TABLE postcode AS
WITH r AS (
    SELECT pc, sido_ko, split_part(sgg_ko, ' ', 1) AS sgg_ko, count(*) AS n
    FROM postcode_raw GROUP BY ALL
), m AS (
    SELECT r.*,
           CASE WHEN p.whole THEN p.key
                WHEN p.key = 'jeonnam' AND r.sgg_ko LIKE '%구' THEN 'jeonnam-gwangju'
                ELSE a.id END AS area
    FROM r
    LEFT JOIN prov_name pn ON pn.name = r.sido_ko
    LEFT JOIN province p ON p.sido = pn.sido
    LEFT JOIN area a ON a.sido = p.sido AND a.ko = r.sgg_ko AND NOT a.whole
)
SELECT m.pc, m.area, any_value(m.sido_ko) AS sido_ko, any_value(m.sgg_ko) AS sgg_ko, sum(m.n) AS n,
       m.area IN (SELECT id FROM area_summary) AS has_page,
       row_number() OVER (PARTITION BY m.pc ORDER BY sum(m.n) DESC, m.area) AS rank
FROM m GROUP BY m.pc, m.area;

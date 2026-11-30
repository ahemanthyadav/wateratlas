-- postcode: 3-digit postal code -> township, for the search box only.
-- Source: Chunghwa Post, 3碼郵遞區號與行政區中心點經緯度對照表 (data.gov.tw 25489),
-- loaded by pipeline/intl/tw.py into postcode_raw (name = county + township as one
-- string, e.g. 臺北市大安區; zip; centre point).
-- Matching is by name (台 folded to 臺), not by the centre point: several of Chunghwa
-- Post's centre points fall in a neighbouring township or offshore. Every township
-- has its own code except Hsinchu City (300, three districts) and Chiayi City (600,
-- two districts). 290 (釣魚臺列嶼), 817 (東沙群島) and 819 (南沙群島) have no
-- township in the NLSC boundary file and stay unmatched.
-- in_point: the centre point lies inside the matched township (reported by the checks only).
CREATE TABLE postcode AS
SELECT p.zip, p.name AS post_name, t.code AS town,
       ST_Contains(t.geom, ST_Point(p.lon, p.lat)) AS in_point
FROM postcode_raw p
LEFT JOIN township t ON replace(p.name, '台', '臺') = t.county || t.name;

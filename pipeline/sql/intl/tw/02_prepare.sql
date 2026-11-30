-- param: what each DWS_P_28 parameter code is, its unit and how it is classed.
-- Classes follow the Drinking Water Quality Standards (飲用水水質標準, Article 3
-- and 3-1; law.moj.gov.tw pcode O0040019, read 2026-11-28):
--   health     Art. 3 (一) bacteriological standards (coliform group; total
--              bacterial count is treated as an indicator, owner decision
--              2026-11-28, as in EU practice) and Art. 3 (三)(一) "substances affecting health"
--              (影響健康物質) and (三)(二) "substances that may affect health"
--              (可能影響健康物質)
--   pfas       Art. 3-1 PFOA+PFOS and PFOS+PFHxS: listed as health-affecting, but
--              the limit applies only from 2027-07-01 (民國116年7月1日); before
--              then an exceedance obliges an improvement plan, not a penalty
--   indicator  Art. 3 (二) physical (turbidity, colour), (三)(三) "substances
--              affecting palatability" (iron, manganese, copper, zinc, sulphate,
--              chloride, ammonia, hardness, TDS, aluminium, phenols, MBAS),
--              (三)(四) free residual chlorine range and (三)(五) pH range
--   none       raw-water turbidity (no standard) and the PASS row
-- grp is the card a parameter is shown on.
CREATE TABLE param AS
SELECT * FROM (VALUES
    ('PB', 'Lead', 'mg/L', 'health', 'lead', 1),
    ('AS', 'Arsenic', 'mg/L', 'health', 'arsenic', 1),
    ('NO3N', 'Nitrate (as N)', 'mg/L', 'health', 'nitrate', 1),
    ('NO2N', 'Nitrite (as N)', 'mg/L', 'health', 'nitrate', 2),
    ('ECOL', 'Coliform group', 'CFU/100 mL', 'health', 'bacteria', 1),
    ('MPN', 'Total bacterial count', 'CFU/mL', 'indicator', 'bacteria', 2),
    ('THM', 'Total trihalomethanes', 'mg/L', 'health', 'byproducts', 1),
    ('HACIDS', 'Haloacetic acids (5)', 'mg/L', 'health', 'byproducts', 2),
    ('BR_M', 'Bromate', 'mg/L', 'health', 'byproducts', 3),
    ('PFOA_PFOS', 'PFOA + PFOS', 'mg/L', 'pfas', 'pfas', 1),
    ('PFOS_PFHxS', 'PFOS + PFHxS', 'mg/L', 'pfas', 'pfas', 2),
    ('CR', 'Chromium (total)', 'mg/L', 'health', 'metals', 1),
    ('CD', 'Cadmium', 'mg/L', 'health', 'metals', 2),
    ('NI', 'Nickel', 'mg/L', 'health', 'metals', 3),
    ('HG', 'Mercury', 'mg/L', 'health', 'metals', 4),
    ('SE', 'Selenium', 'mg/L', 'health', 'metals', 5),
    ('BA', 'Barium', 'mg/L', 'health', 'metals', 6),
    ('SB', 'Antimony', 'mg/L', 'health', 'metals', 7),
    ('AG', 'Silver', 'mg/L', 'health', 'metals', 8),
    ('metal15', 'Indium', 'mg/L', 'health', 'metals', 9),
    ('metal16', 'Molybdenum', 'mg/L', 'health', 'metals', 10),
    ('F', 'Fluoride', 'mg/L', 'health', 'other', 1),
    ('CN', 'Cyanide', 'mg/L', 'health', 'other', 2),
    ('C6H6', 'Benzene', 'mg/L', 'health', 'organics', 1),
    ('TCE', 'Trichloroethene', 'mg/L', 'health', 'organics', 2),
    ('TETRACH', 'Tetrachloroethene', 'mg/L', 'health', 'organics', 3),
    ('CCL4', 'Carbon tetrachloride', 'mg/L', 'health', 'organics', 4),
    ('TCA', '1,1,1-Trichloroethane', 'mg/L', 'health', 'organics', 5),
    ('DCA', '1,2-Dichloroethane', 'mg/L', 'health', 'organics', 6),
    ('PVC', 'Vinyl chloride', 'mg/L', 'health', 'organics', 7),
    ('DCB', '1,4-Dichlorobenzene', 'mg/L', 'health', 'organics', 8),
    ('DCE', '1,1-Dichloroethene', 'mg/L', 'health', 'organics', 9),
    ('DICHLO', 'Dichloromethane', 'mg/L', 'health', 'organics', 10),
    ('DICHLO12', '1,2-Dichlorobenzene', 'mg/L', 'health', 'organics', 11),
    ('TOLUENE', 'Toluene', 'mg/L', 'health', 'organics', 12),
    ('XYLENES', 'Xylenes', 'mg/L', 'health', 'organics', 13),
    ('CDICHLO12', 'cis-1,2-Dichloroethene', 'mg/L', 'health', 'organics', 14),
    ('TDICHLO12', 'trans-1,2-Dichloroethene', 'mg/L', 'health', 'organics', 15),
    ('ESF', 'Endosulfan', 'mg/L', 'health', 'organics', 20),
    ('LD', 'Lindane', 'mg/L', 'health', 'organics', 21),
    ('TING', 'Butachlor', 'mg/L', 'health', 'organics', 22),
    ('D42', '2,4-D', 'mg/L', 'health', 'organics', 23),
    ('BARA', 'Paraquat', 'mg/L', 'health', 'organics', 24),
    ('NANEDA', 'Methomyl', 'mg/L', 'health', 'organics', 25),
    ('CHABO', 'Carbofuran', 'mg/L', 'health', 'organics', 26),
    ('MEIBE', 'Isoprocarb', 'mg/L', 'health', 'organics', 27),
    ('DAMASON', 'Methamidophos', 'mg/L', 'health', 'organics', 28),
    ('DALISON', 'Diazinon', 'mg/L', 'health', 'organics', 29),
    ('BARASON', 'Parathion', 'mg/L', 'health', 'organics', 30),
    ('YPSON', 'EPN', 'mg/L', 'health', 'organics', 31),
    ('YASOLIN', 'Monocrotophos', 'mg/L', 'health', 'organics', 32),
    ('DIOXIN', 'Dioxins (WHO-TEQ)', 'pg WHO-TEQ/L', 'health', 'organics', 40),
    ('TURB', 'Turbidity', 'NTU', 'indicator', 'indicators', 1),
    ('COLOR', 'Colour', 'Pt-Co units', 'indicator', 'indicators', 2),
    ('FREECL', 'Free residual chlorine', 'mg/L', 'indicator', 'indicators', 3),
    ('PH', 'pH', '', 'indicator', 'indicators', 4),
    ('FE', 'Iron', 'mg/L', 'indicator', 'indicators', 5),
    ('MN', 'Manganese', 'mg/L', 'indicator', 'indicators', 6),
    ('CU', 'Copper', 'mg/L', 'indicator', 'indicators', 7),
    ('ZN', 'Zinc', 'mg/L', 'indicator', 'indicators', 8),
    ('SO4', 'Sulphate', 'mg/L', 'indicator', 'indicators', 9),
    ('CL', 'Chloride', 'mg/L', 'indicator', 'indicators', 10),
    ('NH3', 'Ammonia (as N)', 'mg/L', 'indicator', 'indicators', 11),
    ('TH', 'Total hardness (as CaCO3)', 'mg/L', 'indicator', 'indicators', 12),
    ('TDS', 'Total dissolved solids', 'mg/L', 'indicator', 'indicators', 13),
    ('ALUMIN', 'Aluminium', 'mg/L', 'indicator', 'indicators', 14),
    ('PHNEL', 'Phenols', 'mg/L', 'indicator', 'indicators', 15),
    ('ABS', 'Anionic surfactants (MBAS)', 'mg/L', 'indicator', 'indicators', 16),
    ('ORG_TURB', 'Raw-water turbidity', 'NTU', 'none', NULL, 99),
    ('PASS', 'Sample verdict', '', 'none', NULL, 99)
) t(itemid, en, unit, cls, grp, ord);

-- county: English names of the 22 counties and cities (romanisation as used by the
-- NLSC TOWNENG field and the Ministry of the Interior).
CREATE TABLE county AS
SELECT * FROM (VALUES
    ('臺北市', 'Taipei City'), ('新北市', 'New Taipei City'), ('桃園市', 'Taoyuan City'),
    ('臺中市', 'Taichung City'), ('臺南市', 'Tainan City'), ('高雄市', 'Kaohsiung City'),
    ('基隆市', 'Keelung City'), ('新竹市', 'Hsinchu City'), ('嘉義市', 'Chiayi City'),
    ('新竹縣', 'Hsinchu County'), ('苗栗縣', 'Miaoli County'), ('彰化縣', 'Changhua County'),
    ('南投縣', 'Nantou County'), ('雲林縣', 'Yunlin County'), ('嘉義縣', 'Chiayi County'),
    ('屏東縣', 'Pingtung County'), ('宜蘭縣', 'Yilan County'), ('花蓮縣', 'Hualien County'),
    ('臺東縣', 'Taitung County'), ('澎湖縣', 'Penghu County'), ('金門縣', 'Kinmen County'),
    ('連江縣', 'Lienchiang County (Matsu)')
) t(name, en);

-- township: the 368 townships / districts (鄉鎮市區) from the NLSC boundaries.
CREATE TABLE township AS
SELECT TOWNCODE AS code, COUNTYNAME AS county, TOWNNAME AS name, TOWNENG AS name_en,
       COUNTYCODE AS county_code, c.en AS county_en, geom
FROM ST_Read('${towns}') t LEFT JOIN county c ON c.name = t.COUNTYNAME;

-- Township names in DWS_P_28 that differ from the NLSC names. Rows that name a
-- treatment plant instead of a township (Taipei City's samples at the Zhitan
-- plant, "北縣水廠") are left unassigned and appear on no page.
CREATE TABLE town_fix AS
SELECT * FROM (VALUES
    ('屏東縣', '霧台鄉', '霧臺鄉'),
    ('臺南市', '後璧區', '後壁區'),
    ('苗栗縣', '頭份鎮', '頭份市')
) t(county, township, fixed);

-- result: one row per sample x parameter, with the value parsed and compared with
-- the standard printed on the row. "ND", "<x" and "ND<x" are not detected / below
-- the reporting limit; ">x" is above the measuring range. Standards are a maximum
-- ("0.01") or a range ("6~8.5", "0.2~1"); a range is failed on either side.
-- over_raw: the value is outside the printed standard. over: also MOENV marked
-- the sample as failing (PASS = 0). A handful of indicator results (sulphate, TDS
-- a few percent over) sit in samples MOENV marked as passing; they are kept as
-- over_raw but do not count as failures. No health-based result is affected
-- (checked in pipeline/intl/tw.py).
CREATE TABLE result AS
WITH r AS (
    SELECT r.*, t.code AS town,
           (r.itemval ILIKE 'ND%' OR r.itemval LIKE '<%') AS nd,
           TRY_CAST(regexp_extract(r.itemval, '([0-9]*\.?[0-9]+)', 1) AS DOUBLE) AS num,
           CASE WHEN r.standards LIKE '%~%' THEN TRY_CAST(split_part(r.standards, '~', 1) AS DOUBLE) END AS lo,
           TRY_CAST(CASE WHEN r.standards LIKE '%~%' THEN split_part(r.standards, '~', 2) ELSE r.standards END AS DOUBLE) AS hi
    FROM raw r
    LEFT JOIN town_fix f ON f.county = r.county AND f.township = r.township
    LEFT JOIN township t ON t.county = r.county AND t.name = coalesce(f.fixed, r.township)
    WHERE r.itemid <> 'PASS'
)
SELECT r.ckid, r.town, r.county, r.township, r.plant, r.date, r.itemid, r.item, p.en, p.unit, p.cls, p.grp, p.ord,
       r.itemval AS rq, CASE WHEN NOT r.nd THEN r.num END AS value, r.nd, r.standards AS lim, r.lo, r.hi,
       CASE
         WHEN r.hi IS NULL THEN NULL
         WHEN r.lo IS NOT NULL THEN (NOT r.nd AND r.num IS NOT NULL AND (r.num < r.lo OR r.num > r.hi))
                                    OR (r.nd AND (r.num IS NULL OR r.num <= r.lo))
         ELSE NOT r.nd AND r.num IS NOT NULL AND r.num > r.hi
       END AS over_raw,
       over_raw AND v.pass = '0' AS over
FROM r LEFT JOIN param p USING (itemid)
LEFT JOIN (SELECT ckid, itemval AS pass FROM raw WHERE itemid = 'PASS') v USING (ckid);

-- sample: one row per sample (ckid), with MOENV's own verdict (the PASS row:
-- 1 = meets every standard, 0 = does not). The sampling address is kept here for
-- counting distinct sampling points only; it is never exported.
CREATE TABLE sample AS
SELECT r.ckid, any_value(t.code) AS town, any_value(r.county) AS county, any_value(r.township) AS township,
       any_value(r.plant) AS plant, any_value(r.address) AS address, min(r.date) AS date,
       max(CASE WHEN r.itemid = 'PASS' THEN r.itemval END) AS pass
FROM raw r
LEFT JOIN town_fix f ON f.county = r.county AND f.township = r.township
LEFT JOIN township t ON t.county = r.county AND t.name = coalesce(f.fixed, r.township)
GROUP BY r.ckid;

-- meta_window: data_through = the latest sample date; the window is the 36
-- months ending at the end of that month; "recent" is the last 12 of them.
CREATE TABLE meta_window AS
SELECT DATE '${built}' AS built, max(date) AS data_through,
       (date_trunc('month', max(date)) + INTERVAL 1 MONTH - INTERVAL 36 MONTH)::DATE AS window_start,
       (date_trunc('month', max(date)) + INTERVAL 1 MONTH - INTERVAL 12 MONTH)::DATE AS recent_start,
       min(date) AS first_date,
       DATE '${pfas_from}' <= DATE '${built}' AS pfas_in_force,
       (SELECT min(snap) FROM sample_raw) AS first_snapshot, (SELECT max(snap) FROM sample_raw) AS last_snapshot,
       (SELECT count(DISTINCT snap) FROM sample_raw) AS n_snapshots
FROM sample WHERE date <= DATE '${built}';

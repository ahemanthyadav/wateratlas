-- USGS estimated use of water by county, 2015. Populations are in thousands.
CREATE TABLE usgs_water_use_2015 AS
SELECT FIPS AS fips,
       TRY_CAST("TP-TotPop" AS DOUBLE) * 1000 AS total_pop,
       TRY_CAST("PS-TOPop" AS DOUBLE) * 1000 AS public_supply_pop,
       TRY_CAST("PS-GWPop" AS DOUBLE) * 1000 AS public_supply_gw_pop,
       TRY_CAST("PS-SWPop" AS DOUBLE) * 1000 AS public_supply_sw_pop,
       TRY_CAST("DO-SSPop" AS DOUBLE) * 1000 AS self_supplied_pop,
       TRY_CAST("PS-WGWTo" AS DOUBLE) AS public_supply_gw_mgd,
       TRY_CAST("PS-WSWTo" AS DOUBLE) AS public_supply_sw_mgd,
       TRY_CAST("PS-Wtotl" AS DOUBLE) AS public_supply_total_mgd,
       TRY_CAST("DO-PSPCp" AS DOUBLE) AS domestic_gal_per_person_day
FROM read_csv('${raw}/usgs/usco2015v2.0.csv', skip = 1, header = true, all_varchar = true);

CREATE INDEX idx_sc_fips ON system_county (fips);
CREATE INDEX idx_v_pws ON violation (pwsid);

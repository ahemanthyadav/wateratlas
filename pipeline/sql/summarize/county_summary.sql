-- One row per county: everything the map colours by.
--
-- Only community systems (type CWS) count here. Each system's population is
-- split across the counties it serves with system_county.pop_share, so the
-- "_pop_pct" columns are estimates. "surface" = primary source SW, SWP, GU, GUP.
CREATE OR REPLACE TABLE county_summary AS
WITH s AS (
    SELECT sc.fips, ws.primary_source,
           coalesce(ws.population_served, 0) * sc.pop_share AS pop, ss.*
    FROM system_county sc
    JOIN water_system ws USING (pwsid)
    JOIN system_summary ss USING (pwsid)
    WHERE ws.type = 'CWS'
), a AS (
    SELECT fips,
           count(*) AS n_cws,
           sum(pop) AS cws_pop,
           sum(pop) FILTER (primary_source IN ('SW', 'SWP', 'GU', 'GUP')) AS sw_pop,
           count(*) FILTER (status = 'act') AS act_systems,
           sum(pop) FILTER (status = 'act') AS act_pop,
           count(*) FILTER (status = 'watch') AS watch_systems,
           count(*) FILTER (mcl5_n > 0) AS mcl5_systems,
           sum(pop) FILTER (mcl5_n > 0) AS mcl5_pop,
           count(*) FILTER (hb5_n > 0) AS hb5_systems,
           sum(hb5_n) AS hb5_violations,
           sum(pop) FILTER (hb5_n > 0) AS hb5_pop,
           count(*) FILTER (open_hb_n > 0) AS open_hb_systems,
           sum(pop) FILTER (open_hb_n > 0) AS open_hb_pop,
           count(*) FILTER (pb90_latest IS NOT NULL) AS lead_tested_systems,
           count(*) FILTER (lead_over) AS lead_over_systems,
           sum(pop) FILTER (lead_over) AS lead_over_pop,
           max(pb90_latest) AS pb90_max,
           count(*) FILTER (pfas_tested) AS pfas_tested_systems,
           sum(pop) FILTER (pfas_tested) AS pfas_tested_pop,
           count(*) FILTER (pfas_detected) AS pfas_detected_systems,
           count(*) FILTER (pfas_over) AS pfas_over_systems,
           sum(pop) FILTER (pfas_over) AS pfas_over_pop
    FROM s GROUP BY fips
), o AS (
    SELECT sc.fips, count(*) AS n_noncommunity
    FROM system_county sc JOIN water_system ws USING (pwsid)
    WHERE ws.is_active AND ws.type <> 'CWS' GROUP BY sc.fips
)
SELECT k.fips, k.state, k.state_name, k.name, k.full_name, k.population,
       coalesce(a.n_cws, 0) AS n_cws,
       coalesce(o.n_noncommunity, 0) AS n_noncommunity,
       round(coalesce(a.cws_pop, 0))::BIGINT AS cws_pop,
       round(100 * a.sw_pop / nullif(a.cws_pop, 0), 1) AS surface_pct,
       coalesce(a.act_systems, 0) AS act_systems,
       round(100 * coalesce(a.act_pop, 0) / nullif(a.cws_pop, 0), 1) AS act_pop_pct,
       coalesce(a.watch_systems, 0) AS watch_systems,
       coalesce(a.mcl5_systems, 0) AS mcl5_systems,
       round(100 * coalesce(a.mcl5_pop, 0) / nullif(a.cws_pop, 0), 1) AS mcl5_pop_pct,
       coalesce(a.hb5_systems, 0) AS hb5_systems,
       coalesce(a.hb5_violations, 0)::BIGINT AS hb5_violations,
       round(100 * coalesce(a.hb5_pop, 0) / nullif(a.cws_pop, 0), 1) AS hb5_pop_pct,
       coalesce(a.open_hb_systems, 0) AS open_hb_systems,
       round(100 * coalesce(a.open_hb_pop, 0) / nullif(a.cws_pop, 0), 1) AS open_hb_pop_pct,
       coalesce(a.lead_tested_systems, 0) AS lead_tested_systems,
       coalesce(a.lead_over_systems, 0) AS lead_over_systems,
       round(100 * coalesce(a.lead_over_pop, 0) / nullif(a.cws_pop, 0), 1) AS lead_over_pop_pct,
       a.pb90_max,
       coalesce(a.pfas_tested_systems, 0) AS pfas_tested_systems,
       coalesce(a.pfas_detected_systems, 0) AS pfas_detected_systems,
       coalesce(a.pfas_over_systems, 0) AS pfas_over_systems,
       round(100 * coalesce(a.pfas_over_pop, 0) / nullif(a.pfas_tested_pop, 0), 1) AS pfas_over_pop_pct,
       round(100 * u.self_supplied_pop / nullif(u.total_pop, 0), 1) AS private_well_pct,
       round(u.domestic_gal_per_person_day) AS gal_per_person_day
FROM county k
LEFT JOIN a USING (fips)
LEFT JOIN o USING (fips)
LEFT JOIN usgs_water_use_2015 u USING (fips);

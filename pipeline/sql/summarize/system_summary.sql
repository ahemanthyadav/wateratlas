-- One row per active water system: the flags and counts everything else uses.
--
-- "recent" = the five years ending at the SDWIS extract quarter (${since} .. ${asof}).
--
-- mcl5_n   Limit exceedances: violations of a contaminant or disinfectant limit
--          (category MCL or MRDL). Something measured in the water was over the
--          legal maximum.
-- hb5_n    Health-based violations (SDWIS IS_HEALTH_BASED_IND): limit exceedances
--          plus treatment-technique failures. Code 2E is left out: the October
--          2024 lead-service-line inventory deadline, a one-off paperwork
--          requirement ~6,800 systems missed that says nothing about the water.
-- viol5_n  Every violation, including monitoring and reporting.
-- open_*   Status Unaddressed or Addressed: not yet returned to compliance.
-- lead     Latest 90th-percentile lead result (PB90) in the recent window against
--          the action level. Samples carry bad future dates, hence the upper bound.
--          Ties on the latest date resolve to the highest value.
-- pfas     UCMR 5. pfas_over = any single PFOA or PFOS result above the limit.
--          That is a finding, not a legal violation (compliance uses a running
--          annual average). pfas_tested = false means "not in the testing round",
--          which is different from "tested, none detected". The 10 ng/L limits
--          for PFHxS, PFNA and HFPO-DA are in force too but are left out of the
--          flag: EPA proposed in May 2026 to withdraw them.
-- status   The bottom line shown on every utility. It rests only on recorded
--          findings, never on a model or a score:
--            'act'    an open health-based violation, or the latest lead result
--                     is above the action level - something current to act on;
--            'watch'  a health-based violation in the recent window (now
--                     resolved), or PFOA/PFOS above the limit - worth knowing;
--            'ok'     none of the above on record. Not a guarantee: it can also
--                     reflect limited testing, and the site says so.
CREATE OR REPLACE TABLE system_summary AS
WITH v AS (
    SELECT pwsid,
           count(*) FILTER (begin_date >= DATE '${since}') AS viol5_n,
           count(*) FILTER (is_health_based AND violation_code <> '2E'
                            AND begin_date >= DATE '${since}') AS hb5_n,
           count(*) FILTER (category IN ('MCL', 'MRDL')
                            AND begin_date >= DATE '${since}') AS mcl5_n,
           count(*) FILTER (is_health_based AND violation_code <> '2E') AS hb_all_n,
           max(begin_date) FILTER (is_health_based AND violation_code <> '2E') AS hb_last_date,
           count(*) FILTER (status IN ('Unaddressed', 'Addressed')) AS open_n,
           count(*) FILTER (is_health_based AND violation_code <> '2E'
                            AND status IN ('Unaddressed', 'Addressed')) AS open_hb_n
    FROM violation GROUP BY pwsid
), pb AS (
    SELECT pwsid,
           arg_max(measure, (end_date, measure)) AS pb90_latest,
           max(end_date) AS pb90_date,
           max(measure) AS pb90_max5
    FROM lead_copper_sample
    WHERE contaminant = 'PB90' AND unit = 'mg/L' AND measure IS NOT NULL
      AND end_date BETWEEN DATE '${since}' AND DATE '${asof}'
    GROUP BY pwsid
), pf AS (
    SELECT pwsid,
           count(DISTINCT sample_id) AS pfas_samples,
           bool_or(detected) AS pfas_detected,
           max(value) FILTER (contaminant = 'PFOA') AS pfoa_max,
           max(value) FILTER (contaminant = 'PFOS') AS pfos_max,
           max(collection_date) AS pfas_last_date
    FROM ucmr5_result WHERE contaminant <> 'lithium' GROUP BY pwsid
), nc AS (
    SELECT pwsid, count(*) AS n_counties, arg_max(fips, pop_share) AS main_fips
    FROM system_county GROUP BY pwsid
)
SELECT ws.pwsid,
       coalesce(nc.n_counties, 0) AS n_counties, nc.main_fips,
       coalesce(v.viol5_n, 0) AS viol5_n,
       coalesce(v.hb5_n, 0) AS hb5_n,
       coalesce(v.mcl5_n, 0) AS mcl5_n,
       coalesce(v.hb_all_n, 0) AS hb_all_n,
       v.hb_last_date,
       coalesce(v.open_n, 0) AS open_n, coalesce(v.open_hb_n, 0) AS open_hb_n,
       pb.pb90_latest, pb.pb90_date, pb.pb90_max5,
       coalesce(pb.pb90_latest > ${lead_al}, false) AS lead_over,
       pf.pwsid IS NOT NULL AS pfas_tested,
       coalesce(pf.pfas_detected, false) AS pfas_detected,
       pf.pfoa_max, pf.pfos_max, pf.pfas_last_date,
       coalesce(greatest(coalesce(pf.pfoa_max, 0), coalesce(pf.pfos_max, 0)) > ${pfas_limit}, false) AS pfas_over,
       CASE WHEN coalesce(v.open_hb_n, 0) > 0 OR coalesce(pb.pb90_latest > ${lead_al}, false) THEN 'act'
            WHEN coalesce(v.hb5_n, 0) > 0
              OR coalesce(greatest(coalesce(pf.pfoa_max, 0), coalesce(pf.pfos_max, 0)) > ${pfas_limit}, false) THEN 'watch'
            ELSE 'ok' END AS status
FROM water_system ws
LEFT JOIN v USING (pwsid) LEFT JOIN pb USING (pwsid)
LEFT JOIN pf USING (pwsid) LEFT JOIN nc USING (pwsid)
WHERE ws.is_active;

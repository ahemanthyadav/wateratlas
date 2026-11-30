-- Change records: what is new for each system in this extract. Alerts, when
-- they exist, are this table matched against subscribers.
--
-- new_violation comes from the data itself (first reported to EPA after the
-- previous quarter ended). The other kinds compare against the previous
-- build's saved state (prev_state; empty on the first build).
CREATE OR REPLACE TABLE change AS
SELECT v.pwsid, 'new_violation' AS kind, v.first_reported AS date,
       v.is_health_based AND v.violation_code <> '2E' AS health_based,
       v.violation_id AS ref,
       coalesce(c.description, vc.description) AS what, vc.description AS detail
FROM violation v
JOIN system_summary USING (pwsid)
LEFT JOIN ref_code c ON c.value_type = 'CONTAMINANT_CODE' AND c.code = v.contaminant_code
LEFT JOIN ref_code vc ON vc.value_type = 'VIOLATION_CODE' AND vc.code = v.violation_code
WHERE v.first_reported > DATE '${prev_quarter_end}'
UNION ALL
SELECT s.pwsid, 'lead_over', s.pb90_date, true, NULL,
       'Lead above the action level', NULL
FROM system_summary s JOIN prev_state p USING (pwsid)
WHERE s.lead_over AND NOT p.lead_over
UNION ALL
SELECT s.pwsid, 'pfas_over', s.pfas_last_date, true, NULL,
       'PFOA or PFOS above 4 ppt', NULL
FROM system_summary s JOIN prev_state p USING (pwsid)
WHERE s.pfas_over AND NOT p.pfas_over
UNION ALL
SELECT s.pwsid, 'resolved', DATE '${asof}', true, NULL,
       'Open health-based violations resolved', NULL
FROM system_summary s JOIN prev_state p USING (pwsid)
WHERE s.open_hb_n = 0 AND p.open_hb_n > 0;

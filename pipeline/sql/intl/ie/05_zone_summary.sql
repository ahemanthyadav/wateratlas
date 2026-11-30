-- One row per public water supply zone: the bottom line and what it rests on.
--
-- status   The bottom line on every Irish zone report. It rests only on the EPA's
--          own records - its Remedial Action List and its regulatory test
--          results - never on a model or a score. Test results are findings, not
--          legal violations.
--            'act'     the zone is on the EPA's current Remedial Action List
--                      (the EPA requires Uisce Éireann to fix it), or a
--                      health-based parameter failed its legal limit in the last
--                      12 months of results (${recent_start} .. ${data_through}) and
--                      no later result for that parameter in the zone passed;
--            'watch'   a health-based failure earlier in the window
--                      (${window_start} ..), or one since followed by a passing
--                      result, or a failure of an indicator parameter only;
--            'ok'      tested in the window, and nothing above;
--            'unknown' no EPA result for the zone in the window (or the EPA
--                      results were not loaded into this build). Never shown as ok.
--          Parameter groups and the health/indicator split are defined in
--          04_param.sql.
--
-- n_act / n_watch      parameters at that state (see 04_param.sql).
-- act_groups           groups with a parameter at 'act', for the wording.
-- health_over_groups   groups with any health-based failure in the window.

CREATE OR REPLACE TABLE ie_zone_summary AS
WITH p AS (
    SELECT code,
           sum(n_days) AS n_days,
           count(*) AS n_params,
           min(first_date) AS first_date,
           max(last_date) AS last_date,
           count(*) FILTER (state = 'act') AS n_act,
           count(*) FILTER (state = 'watch') AS n_watch,
           count(*) FILTER (health AND n_over > 0) AS n_health_over,
           count(*) FILTER (NOT health AND n_over > 0) AS n_indicator_over,
           list_sort(list_distinct(list(grp) FILTER (state = 'act'))) AS act_groups,
           list_sort(list_distinct(list(grp) FILTER (health AND n_over > 0))) AS health_over_groups
    FROM ie_zone_param
    GROUP BY code
)
SELECT z.*,
       r.code IS NOT NULL AS on_ral,
       r.ral_name, r.reasons AS ral_reasons, r.action AS ral_action, r.due AS ral_due, r.ral_pop,
       coalesce(p.n_days, 0) AS n_days,
       coalesce(p.n_params, 0) AS n_params,
       p.first_date, p.last_date,
       coalesce(p.n_act, 0) AS n_act,
       coalesce(p.n_watch, 0) AS n_watch,
       coalesce(p.n_health_over, 0) AS n_health_over,
       coalesce(p.n_indicator_over, 0) AS n_indicator_over,
       coalesce(p.act_groups, []) AS act_groups,
       coalesce(p.health_over_groups, []) AS health_over_groups,
       CASE
           WHEN r.code IS NOT NULL OR coalesce(p.n_act, 0) > 0 THEN 'act'
           WHEN coalesce(p.n_watch, 0) > 0 THEN 'watch'
           WHEN coalesce(p.n_days, 0) > 0 THEN 'ok'
           ELSE 'unknown'
       END AS status
FROM ie_zone z
LEFT JOIN ie_ral r USING (code)
LEFT JOIN p USING (code);

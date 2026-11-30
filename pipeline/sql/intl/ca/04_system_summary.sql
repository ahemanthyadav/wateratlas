-- system_summary: one row per drinking-water system (O. Reg. 170/03).
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Window: fiscal years first_fy .. last_fy (window_start .. data_through, see
-- 01_prepare.sql); "recent" = the latest fiscal year (recent_start ..).
-- "Standard" = the Ontario Drinking Water Quality Standard printed with each
-- result (Parameter Limit); "over" = the ministry's exceedance flag.
-- Health-based = every parameter with a standard except total coliform.
--
--   act      any of:
--            n_open > 0         for at least one health-based parameter, a
--                               result on the system's most recent test date
--                               for it is over the standard: nothing has passed
--                               since (lead from household plumbing excluded,
--                               see the next line);
--            plumbing_act       in the latest fiscal year in which the system
--                               took lead samples from household (or building)
--                               plumbing, more than 1 in 10 were over the
--                               10 µg/L standard. One tap describes one
--                               building, so the set is judged, not one sample;
--            n_orders_recent > 0  the ministry issued an order (Provincial
--                               Officer's or Director's order) to the system in
--                               the latest fiscal year. An order is the
--                               regulator's record that the owner must correct
--                               something (allowed as a bottom line by the
--                               second-wave decision in docs/INTERNATIONAL.md).
--   watch    otherwise, if any of:
--            n_over_health > 0  a health-based standard was exceeded in the
--                               window and later results passed;
--            n_plumbing_over > 0  a plumbing lead sample was over the standard;
--            n_coliform_recent > 0  total coliform found in the latest fiscal
--                               year (an indicator that the barrier against
--                               germs may have been breached, not a health
--                               standard by itself; earlier finds are listed
--                               but do not count);
--            n_bwa > 0          the system reported a boil-water advisory as an
--                               adverse water quality incident in the window;
--            n_orders > 0       an order issued earlier in the window;
--            n_convictions > 0  a conviction over the system in the window
--                               (matched to the system by its exact name).
--   ok       at least one test result in the window and none of the above.
--   unknown  no test result in the window and no order in the latest fiscal
--            year (an older order or a conviction is then shown on the page,
--            but "no tests" is the more important fact). A recent order makes
--            the system 'act' even without test results: orders are often about
--            sampling that was not done.
--
-- Not in the level: other adverse water quality incidents (most are operating
-- events - low chlorine, pressure loss, main breaks - or sodium above the 20 mg/L
-- reporting level, which is not a standard), inspection ratings and
-- deficiencies. They are listed on the page.
--
-- current: the system has a test result in the latest fiscal year. Others
-- (closed, merged, or not sampled) keep a page but are left out of headline
-- counts and of the map.

CREATE TABLE system_summary AS
WITH r AS (
    SELECT dws AS id, count(*) AS n_results, count(DISTINCT sample_date) AS n_days,
           count(DISTINCT param) AS n_params,
           min(sample_date) AS first_sample, max(sample_date) AS last_sample,
           max(sample_date) >= (SELECT recent_start FROM meta_window) AS current
    FROM result GROUP BY 1
), f AS (
    SELECT dws AS id,
           count(DISTINCT param) FILTER (open) AS n_open,
           count(*) FILTER (health AND NOT plumbing) AS n_over_health,
           max(sample_date) FILTER (health AND NOT plumbing) AS last_over_health,
           list(DISTINCT param ORDER BY param) FILTER (health AND NOT plumbing AND NOT param_open)[1:6] AS past_names,
           count(*) FILTER (NOT health AND sample_date >= (SELECT recent_start FROM meta_window)) AS n_coliform_recent,
           count(*) FILTER (NOT health) AS n_coliform
    FROM failure GROUP BY 1
), a AS (
    SELECT dws AS id, count(*) AS n_awqi, count(*) FILTER (bwa) AS n_bwa, max(incident_date) AS last_awqi
    FROM awqi GROUP BY 1
), o AS (
    SELECT dws AS id, count(*) AS n_orders, count(*) FILTER (recent) AS n_orders_recent, max(issued) AS last_order
    FROM orders WHERE dws IS NOT NULL GROUP BY 1
), c AS (
    SELECT dws AS id, count(*) AS n_convictions, max(convicted) AS last_conviction
    FROM convictions WHERE dws IS NOT NULL GROUP BY 1
), i AS (
    SELECT dws AS id, arg_max(rating, (fy, closed)) AS insp_rating, arg_max(fy, (fy, closed)) AS insp_fy,
           arg_max(deficiencies, (fy, closed)) AS insp_deficiencies
    FROM inspection GROUP BY 1
), m AS (
    SELECT dws AS id, count(*) AS n_munis FROM system_muni GROUP BY 1
)
SELECT s.dws AS id,
       coalesce(s.mixed_name, s.name, s.dws) AS display_name,
       s.name_caps AS name_raw, coalesce(s.mixed_name, s.name) AS name,
       -- The licence does not cover personal information, so an owner's name is
       -- published only when it is a municipality or reads as an organisation;
       -- private individuals who own small systems are left out.
       CASE WHEN s.category IN ('LMRS', 'SMRS', 'LMNRS', 'SMNRS')
              OR regexp_matches(upper(s.owner), '\b(INC|INCORPORATED|LTD|LIMITED|CORP|CORPORATION|COMPANY|CO|ASSOCIATION|SOCIETY|BOARD|CHURCH|PARISH|DIOCESE|CONGREGATION|MUNICIPALITY|TOWNSHIP|TOWN|CITY|VILLAGE|COUNTY|REGION|REGIONAL|DISTRICT|ONTARIO|CANADA|CONDOMINIUM|CLUB|CAMPS?|SCHOOL|COLLEGE|UNIVERSITY|HOLDINGS|PROPERTIES|ENTERPRISES|MINISTRY|AUTHORITY|AGENCY|FOUNDATION|TRUST|CO-OPERATIVE|COOPERATIVE|LEGION|HOSPITAL|COMMUNITY|ESTATES|PARK|RESORT|LODGE|MARINA|HOMES|HOUSING|GROUP|PARTNERSHIP|LP|LLP|COMMISSION|CORPORATION|SERVICES|MANAGEMENT|DEVELOPMENTS?|INVESTMENTS?|NATION|FIRST NATION|RETIREMENT|CENTRE|CENTER|COUNCIL|UNION|MISSION|MINISTRIES|YMCA|YWCA|SCOUTS?|GUIDES?|CORPORATE|CORP\.)\b|[0-9]{5,}')
            THEN s.owner END AS owner,
       s.category, cat.name AS category_name, cat.category_order, cat.residential,
       s.phu,
       regexp_replace(regexp_replace(s.phu, '\s*(PUBLIC HEALTH|HEALTH UNIT|DISTRICT HEALTH UNIT|HEALTH SERVICES DEPARTMENT)\s*$$', '', 'i'),
                      '\s+', ' ', 'g') AS phu_short,
       coalesce(r.n_results, 0) AS n_results, r.n_days, r.n_params, r.first_sample, r.last_sample,
       coalesce(r.current, false) AS current,
       coalesce(f.n_open, 0) AS n_open,
       coalesce(f.n_over_health, 0) AS n_over_health, f.last_over_health, f.past_names,
       coalesce(p.act, false) AS plumbing_act, coalesce(p.n_over_window, 0) AS n_plumbing_over,
       coalesce(f.n_coliform, 0) AS n_coliform, coalesce(f.n_coliform_recent, 0) AS n_coliform_recent,
       coalesce(a.n_awqi, 0) AS n_awqi, coalesce(a.n_bwa, 0) AS n_bwa, a.last_awqi,
       coalesce(o.n_orders, 0) AS n_orders, coalesce(o.n_orders_recent, 0) AS n_orders_recent, o.last_order,
       coalesce(c.n_convictions, 0) AS n_convictions, c.last_conviction,
       i.insp_rating, i.insp_fy, i.insp_deficiencies,
       coalesce(m.n_munis, 0) AS n_munis,
       CASE
         WHEN coalesce(f.n_open, 0) > 0 OR coalesce(p.act, false) OR coalesce(o.n_orders_recent, 0) > 0 THEN 'act'
         WHEN coalesce(r.n_results, 0) = 0 THEN 'unknown'
         WHEN coalesce(f.n_over_health, 0) + coalesce(p.n_over_window, 0) + coalesce(f.n_coliform_recent, 0)
              + coalesce(a.n_bwa, 0) + coalesce(o.n_orders, 0) + coalesce(c.n_convictions, 0) > 0 THEN 'watch'
         ELSE 'ok'
       END AS status,
       -- search and pre-render order only (not published): most results first
       row_number() OVER (ORDER BY coalesce(r.n_results, 0) DESC, s.dws) AS n_results_rank
FROM system s
JOIN category cat ON cat.code = s.category
LEFT JOIN r ON r.id = s.dws LEFT JOIN f ON f.id = s.dws LEFT JOIN plumbing_lead p ON p.dws = s.dws
LEFT JOIN a ON a.id = s.dws LEFT JOIN o ON o.id = s.dws LEFT JOIN c ON c.id = s.dws
LEFT JOIN i ON i.id = s.dws LEFT JOIN m ON m.id = s.dws;

CREATE TABLE meta_counts AS
SELECT (SELECT count(*) FROM result) AS n_results,
       (SELECT count(*) FROM result WHERE over) AS n_over,
       (SELECT count(*) FROM result_all, meta_window w WHERE regulation = 'Reg 170/03' AND qualifier LIKE 'ND%'
          AND sample_date BETWEEN w.window_start AND w.data_through) AS n_no_result,
       (SELECT count(*) FROM result_243, meta_window w WHERE sample_date BETWEEN w.window_start AND w.data_through) AS n_243,
       (SELECT count(DISTINCT dws) FROM result_243, meta_window w WHERE sample_date BETWEEN w.window_start AND w.data_through) AS n_243_facilities,
       (SELECT count(DISTINCT dws) FROM result_243, meta_window w WHERE param = 'Lead' AND over
          AND sample_date BETWEEN w.window_start AND w.data_through) AS n_243_lead_over,
       (SELECT count(*) FROM awqi WHERE dws IN (SELECT id FROM system_summary)) AS n_awqi,
       (SELECT count(*) FROM orders) AS n_orders,
       (SELECT count(*) FROM convictions) AS n_convictions;

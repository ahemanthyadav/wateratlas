-- Slovenia: the bottom line per supply zone (oskrbovalno območje), and its cards.
--
-- THE STATUS RULE (repeated in plain words in meta.json status_rule):
--   Window: every state-monitoring (MPV) sample of the zone dated from window_start to
--   data_through (three years; see 03_prepare.sql). "Recent" = the last 12 months.
--   Health-based = Uredba o pitni vodi, Priloga 1, Del A and Del B (cls 'health' in
--   02_params.sql). A result is "over" when its value is above the limit in force on
--   the sample date (pH: outside 6.5–9.5); "<x" results are never over.
--   act     - for at least one health-based parameter, the zone's latest result in the
--             window is over its limit (not followed by a passing result), in a sample
--             NLZOH did not mark compliant.
--   watch   - not act, and any of:
--               a health-based limit was exceeded earlier in the window and the latest
--               result of that parameter passed;
--               a health-based value over its limit in a sample NLZOH nevertheless marked
--               compliant (Skladen), e.g. metolachlor ESA, probably under an exemption;
--               indicator bacteria (coliforms, Clostridium perfringens, colony count at
--               36 °C) over their limit in a recent sample;
--               NLZOH marked a recent sample "Neskladen" (non-compliant) and no value in
--               it is over a numeric limit (the reason is not in the file).
--   ok      - at least one sample in the window, and none of the above.
--   unknown - no sample in the window ("no recent tests"). The zone is listed because it
--             appears in an earlier yearly file. When its name and operator reappear under
--             a new id in the window (replaced_by), it was renumbered: it keeps its page,
--             pointing to the new id, but is left out of counts, search and the map.
--   Chemical indicators (iron, manganese, pH, ammonium, aluminium, …) are shown on the
--   page but never change the level. Lead counts like any other health-based parameter:
--   the decree's limit applies at the consumer's tap, where MPV samples are taken.

CREATE OR REPLACE TABLE zone_summary AS
WITH open_key AS (SELECT DISTINCT zone, key FROM result WHERE open),
f AS (
    SELECT r.zone,
           count(DISTINCT r.key) FILTER (open) AS n_open,
           count(*) FILTER (over AND cls = 'health' AND in_window) AS n_over_health,
           list(DISTINCT en ORDER BY en) FILTER (open) AS open_names,
           list(DISTINCT en ORDER BY en) FILTER (over AND cls = 'health' AND in_window AND o.key IS NULL) AS past_names,
           max(date) FILTER (over AND cls = 'health' AND in_window) AS last_over_health,
           list(DISTINCT en ORDER BY en) FILTER (accepted AND in_window) AS accepted_names,
           count(*) FILTER (over AND card = 'coliforms' AND recent) AS n_bact_recent,
           list(DISTINCT en ORDER BY en) FILTER (over AND card = 'coliforms' AND recent) AS bact_names,
           max(date) FILTER (over AND card = 'coliforms' AND in_window) AS last_bact,
           count(*) FILTER (over AND card = 'coliforms' AND in_window) AS n_bact,
           count(*) FILTER (over AND cls = 'indicator' AND card <> 'coliforms' AND in_window) AS n_ind_chem,
           list(DISTINCT en ORDER BY en) FILTER (over AND cls = 'indicator' AND card <> 'coliforms' AND in_window) AS ind_chem_names
    FROM result r LEFT JOIN open_key o ON o.zone = r.zone AND o.key = r.key
    GROUP BY r.zone
), s AS (
    SELECT zone,
           count(*) FILTER (in_window AND verdict = 'Neskladen') AS n_nesk,
           count(*) FILTER (recent AND verdict = 'Neskladen' AND n_over = 0) AS n_flag_only,
           max(date) FILTER (in_window AND verdict = 'Neskladen' AND n_over = 0) AS last_flag_only,
           max(date) FILTER (in_window) AS last_sample_window
    FROM sample GROUP BY zone
), renumbered AS (
    -- A zone missing from the window whose name and operator reappear under another id
    -- in the window was renumbered (Ljubljana's zones were in 2023).
    SELECT o.id, min(n.id) AS replaced_by, arg_min(n.name, n.id) AS replaced_name
    FROM zone o JOIN zone n ON n.n_samples > 0 AND o.n_samples = 0
         AND lower(n.name) = lower(o.name) AND n.operator = o.operator
    GROUP BY o.id
)
SELECT z.id, z.name, z.operator, z.system, z.users, z.region, u.name AS region_name, z.nuts, n.name AS nuts_name,
       z.source, z.treatment, z.lon, z.lat,
       z.n_samples, z.n_samples_all, z.first_sample, z.last_sample, z.first_year,
       z.n_samples > 0 AS current, rn.replaced_by, rn.replaced_name,
       s.n_nesk, s.n_flag_only, s.last_flag_only,
       coalesce(f.n_open, 0) AS n_open, f.open_names, coalesce(f.n_over_health, 0) AS n_over_health,
       f.past_names, f.last_over_health, f.accepted_names,
       coalesce(f.n_bact_recent, 0) AS n_bact_recent, f.bact_names, f.n_bact, f.last_bact,
       f.n_ind_chem, f.ind_chem_names,
       CASE WHEN z.n_samples = 0 THEN 'unknown'
            WHEN coalesce(f.n_open, 0) > 0 THEN 'act'
            WHEN len(coalesce(f.past_names, [])) > 0 OR coalesce(f.n_bact_recent, 0) > 0
                 OR coalesce(s.n_flag_only, 0) > 0 THEN 'watch'
            ELSE 'ok' END AS status
FROM zone z
LEFT JOIN f ON f.zone = z.id
LEFT JOIN s ON s.zone = z.id
LEFT JOIN renumbered rn ON rn.id = z.id
LEFT JOIN nuts n ON n.code = z.nuts
LEFT JOIN nijz_unit u ON u.code = z.region;

-- One card per zone and parameter group tested in the window. The headline is the
-- parameter with an open failure, else one over the limit in the window, else the
-- group's main parameter (prio), else the one closest to its limit; with its latest result.
CREATE OR REPLACE TABLE zone_card AS
WITH c AS (
    SELECT * FROM (VALUES ('bacteria', 1), ('lead', 2), ('pfas', 3), ('nitrate', 4), ('arsenic', 5),
                          ('pesticides', 6), ('byproducts', 7), ('metals', 8), ('other', 9), ('coliforms', 10)) t(card, card_order)
), latest AS (
    SELECT * FROM (
        SELECT *, row_number() OVER (PARTITION BY zone, key ORDER BY date DESC, over DESC, value DESC, sid DESC) rn
        FROM result WHERE in_window AND card IS NOT NULL)
    WHERE rn = 1
), per_param AS (
    SELECT l.*, bool_or(r.over) AS any_over
    FROM latest l JOIN result r ON r.zone = l.zone AND r.key = l.key AND r.in_window
    GROUP BY ALL
), head AS (
    SELECT * FROM (
        SELECT *, row_number() OVER (PARTITION BY zone, card ORDER BY open DESC, any_over DESC, limited DESC, prio,
                                     CASE WHEN qual = '' AND lim > 0 THEN value / lim ELSE 0 END DESC, en) hn
        FROM per_param)
    WHERE hn = 1
), agg AS (
    SELECT zone, card,
           count(DISTINCT sid) AS n,
           count(DISTINCT key) AS n_params,
           count(*) FILTER (limited) AS n_limited,
           bool_or(open) AS any_open,
           count(*) FILTER (over) AS n_over,
           count(*) FILTER (accepted) AS n_accepted,
           count(*) FILTER (over AND recent) AS n_over_recent,
           max(date) FILTER (over) AS last_over,
           list(DISTINCT en ORDER BY en) FILTER (over) AS over_names
    FROM result WHERE in_window AND card IS NOT NULL GROUP BY ALL
), found AS (
    -- Quantified results (not "<x") per parameter, for groups of many substances.
    SELECT zone, card, list({'name': en, 'max': mx, 'unit': unit} ORDER BY ratio DESC, mx DESC, en)[1:8] AS found
    FROM (SELECT zone, card, en, unit, max(value) AS mx, max(CASE WHEN lim > 0 THEN value / lim ELSE 0 END) AS ratio
          FROM result WHERE in_window AND qual = '' AND value > 0
                        AND card IN ('pfas', 'pesticides', 'byproducts', 'metals', 'other')
          GROUP BY ALL)
    GROUP BY ALL
)
SELECT a.zone AS id, a.card, c.card_order,
       CASE WHEN a.any_open THEN 'act'
            WHEN a.card = 'coliforms' AND a.n_over_recent > 0 THEN 'watch'
            WHEN a.card <> 'coliforms' AND a.n_over > 0 THEN 'watch'
            WHEN a.n_limited = 0 THEN 'info'
            ELSE 'ok' END AS state,
       a.n, a.n_params, a.n_over, a.n_accepted, a.n_over_recent, a.last_over, a.over_names,
       h.en AS name, h.qual AS q, h.value, h.unit, h.lim_text AS lim, h.date, h.over, h.limited,
       f.found
FROM agg a JOIN c USING (card)
JOIN head h ON h.zone = a.zone AND h.card = a.card
LEFT JOIN found f ON f.zone = a.zone AND f.card = a.card;

-- Indicator and descriptive parameters: latest result per zone, for the detail table.
CREATE OR REPLACE TABLE zone_indicator AS
WITH l AS (
    SELECT * FROM (
        SELECT *, row_number() OVER (PARTITION BY zone, key ORDER BY date DESC, over DESC, value DESC, sid DESC) rn
        FROM result WHERE in_window AND card IN ('indicators', 'coliforms'))
    WHERE rn = 1
), a AS (
    SELECT zone, key, count(*) AS n, count(*) FILTER (over) AS n_over, max(date) FILTER (over) AS last_over
    FROM result WHERE in_window AND card IN ('indicators', 'coliforms') GROUP BY ALL
)
SELECT l.zone AS id, l.prio + CASE WHEN l.card = 'coliforms' THEN 0 ELSE 10 END AS ord,
       l.en AS name, l.qual AS q, l.value, l.unit, l.lim_text AS lim, l.date, l.over, l.cls,
       a.n, a.n_over, a.last_over
FROM l JOIN a USING (zone, key);

CREATE OR REPLACE TABLE meta_counts AS
SELECT (SELECT count(*) FROM sample WHERE in_window) AS n_samples,
       (SELECT count(*) FROM result WHERE in_window) AS n_results,
       (SELECT count(*) FROM sample WHERE in_window AND verdict = 'Neskladen') AS n_nesk,
       (SELECT sum(users)::BIGINT FROM zone_summary WHERE status <> 'unknown') AS users_tested;

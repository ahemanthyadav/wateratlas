-- town_summary: one row per town in OSE's file.
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Coverage: OSE publishes six parameters only (E. coli, total coliforms,
-- turbidity, pH, true colour, odour) and only for towns of 10,000 people or
-- more. Nothing here says anything about chemicals, lead or PFAS.
-- Time: results carry a year and quarter, no date. Window = the latest 12
-- quarters in the file (window_qi .. last_qi); "recent" = the latest 4
-- (recent_qi .. last_qi); "latest quarter" = last_qi, the newest quarter in
-- the file (the same for every town). Limits: see 02_prepare.sql.
--
--   unknown  no E. coli result for the town in the recent 4 quarters (OSE's
--            file has no bacteria results for the Maldonado towns, for
--            example). Never shown as "ok".
--   act      E. coli was found ("Presencia") in at least one sample of the
--            latest quarter. The file has no dates inside a quarter, so it
--            cannot show whether a passing sample followed; the quarter is
--            the finest step available.
--   watch    otherwise, if E. coli was found in an earlier quarter of the
--            window, or total coliform bacteria were found in any sample of
--            the recent 4 quarters (an indicator that treatment or the
--            network let bacteria through).
--   ok       otherwise: E. coli tested in the recent 4 quarters and none of
--            the above.
--
-- Turbidity, pH, colour and odour never set the level: they describe how the
-- water looks and smells, and over a year nearly every large town has an
-- occasional reading outside the range. They are shown on the town page
-- (cards and the quarter table), with their counts.

CREATE TABLE town_param AS
WITH w AS (SELECT * FROM meta_window),
r AS (SELECT t.id, r.* FROM result r JOIN town t USING (dept_ose, loc_ose)),
last AS (  -- each town's latest quarter for each parameter (implausible values skipped)
    SELECT id, param, max(qi) AS last_qi FROM r WHERE NOT implausible GROUP BY ALL
)
SELECT r.id, r.param, p.ord, p.health,
       count(*) FILTER (qi >= w.window_qi AND NOT implausible) AS n_window,
       count(*) FILTER (qi >= w.window_qi AND over) AS n_over_window,
       count(*) FILTER (qi >= w.recent_qi AND NOT implausible) AS n_recent,
       count(*) FILTER (qi >= w.recent_qi AND over) AS n_over_recent,
       count(*) FILTER (qi = w.last_qi AND over) AS n_over_file_last,
       count(*) FILTER (qi >= w.window_qi AND qi < w.last_qi AND over) AS n_over_earlier,
       last.last_qi,
       count(*) FILTER (qi = last.last_qi AND NOT implausible) AS n_last,
       count(*) FILTER (qi = last.last_qi AND over) AS n_over_last,
       max(value_num) FILTER (qi = last.last_qi AND NOT implausible AND NOT below) AS max_last,
       min(value_num) FILTER (qi = last.last_qi AND NOT implausible) AS min_last,
       median(value_num) FILTER (qi = last.last_qi AND NOT implausible AND NOT below) AS median_last,
       max(qi) FILTER (qi >= w.window_qi AND over) AS last_over_qi,
       count(*) FILTER (implausible) AS n_implausible
FROM r JOIN param p USING (param) JOIN last USING (id, param), w
GROUP BY ALL;

CREATE TABLE town_summary AS
WITH w AS (SELECT * FROM meta_window),
p AS (
    SELECT id,
           coalesce(max(n_recent) FILTER (param = 'ecoli'), 0) AS ecoli_recent,
           coalesce(max(n_over_file_last) FILTER (param = 'ecoli'), 0) AS ecoli_over_latest,
           coalesce(max(n_over_earlier) FILTER (param = 'ecoli'), 0) AS ecoli_over_earlier,
           max(last_over_qi) FILTER (param = 'ecoli') AS ecoli_last_over_qi,
           coalesce(max(n_over_recent) FILTER (param = 'coliforms'), 0) AS coliforms_over_recent,
           coalesce(max(n_recent) FILTER (param = 'coliforms'), 0) AS coliforms_recent,
           max(last_qi) FILTER (param = 'ecoli') AS ecoli_last_qi,
           coalesce(sum(n_over_recent) FILTER (NOT health AND param <> 'coliforms'), 0) AS appearance_over_recent
    FROM town_param GROUP BY 1
),
s AS (
    SELECT t.id, count(DISTINCT sample_id) AS n_samples,
           count(DISTINCT sample_id) FILTER (qi >= w.window_qi) AS n_samples_window,
           min(qi) AS first_qi, max(qi) AS last_qi,
           list(DISTINCT lab ORDER BY lab) FILTER (qi >= w.window_qi) AS labs
    FROM result r JOIN town t USING (dept_ose, loc_ose), w GROUP BY ALL
)
SELECT t.id, t.name, t.loc_ose, t.dept, t.dept_ose,
       s.n_samples, s.n_samples_window, s.first_qi, s.last_qi, s.labs,
       p.ecoli_recent, p.ecoli_over_latest, p.ecoli_over_earlier, p.ecoli_last_over_qi, p.ecoli_last_qi,
       p.coliforms_recent, p.coliforms_over_recent, p.appearance_over_recent,
       CASE
         WHEN p.ecoli_recent = 0 THEN 'unknown'
         WHEN p.ecoli_over_latest > 0 THEN 'act'
         WHEN p.ecoli_over_earlier > 0 OR p.coliforms_over_recent > 0 THEN 'watch'
         ELSE 'ok'
       END AS status
FROM town t JOIN s USING (id) LEFT JOIN p USING (id);

-- One card per parameter on the town page. state: see the header; for the
-- appearance parameters 'watch' means a reading outside the range in the
-- recent 4 quarters and never changes the bottom line.
CREATE TABLE town_card AS
SELECT tp.*, p.label, p.label_es, p.grp, p.unit, p.lim, p.lim_es, p.lim_source,
       CASE
         WHEN tp.n_recent = 0 THEN 'unknown'
         WHEN tp.param = 'ecoli' AND tp.n_over_file_last > 0 THEN 'act'
         WHEN tp.param = 'ecoli' AND tp.n_over_window > 0 THEN 'watch'
         WHEN tp.param <> 'ecoli' AND tp.n_over_recent > 0 THEN 'watch'
         ELSE 'ok'
       END AS state
FROM town_param tp JOIN param p USING (param);

-- Per town and quarter, every quarter in the file: results and results
-- outside the limit for each parameter.
CREATE TABLE town_quarter AS
SELECT t.id, r.qi,
       count(DISTINCT sample_id) AS samples,
       count(*) FILTER (param = 'ecoli' AND NOT implausible) AS ecoli_n,
       count(*) FILTER (param = 'ecoli' AND over) AS ecoli_over,
       count(*) FILTER (param = 'coliforms' AND NOT implausible) AS coliforms_n,
       count(*) FILTER (param = 'coliforms' AND over) AS coliforms_over,
       count(*) FILTER (param = 'turbidity' AND NOT implausible) AS turbidity_n,
       count(*) FILTER (param = 'turbidity' AND over) AS turbidity_over,
       count(*) FILTER (param = 'ph' AND NOT implausible) AS ph_n,
       count(*) FILTER (param = 'ph' AND over) AS ph_over,
       count(*) FILTER (param = 'colour' AND NOT implausible) AS colour_n,
       count(*) FILTER (param = 'colour' AND over) AS colour_over,
       count(*) FILTER (param = 'odour' AND NOT implausible) AS odour_n,
       count(*) FILTER (param = 'odour' AND over) AS odour_over
FROM result r JOIN town t USING (dept_ose, loc_ose)
GROUP BY ALL;

CREATE TABLE meta_counts AS
SELECT (SELECT count(*) FROM result) AS n_results,
       (SELECT count(DISTINCT sample_id) FROM result) AS n_samples,
       (SELECT count(*) FROM result WHERE implausible) AS n_implausible,
       (SELECT count(*) FROM town) AS n_towns,
       (SELECT count(DISTINCT dept) FROM town) AS n_depts;

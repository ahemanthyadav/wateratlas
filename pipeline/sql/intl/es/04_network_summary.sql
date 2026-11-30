-- network_summary: one row per distribution network (red de distribución).
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Window: every result dated in the data years loaded (window_start = 1
-- January of the earlier year .. data_through = the latest sampling date);
-- "recent" = the latest data year (recent_start ..). Limits and kinds: see
-- 03_results.sql (Real Decreto 3/2023, annex I and IV).
--
--   act      n_open > 0: for at least one health-based parameter (annex I
--            parts A and B), a result on the network's most recent test date
--            for that parameter is above its legal limit (above the higher
--            alternative value where the decree allows one). That is, a
--            failure not yet followed by a passing result of the same
--            parameter in the same network.
--   watch    otherwise, if any of:
--            n_over_lim > 0   a health-based limit failed in the window and a
--                             later result of that parameter passed;
--            n_cond > 0       a boron or selenium result between the general
--                             limit and the higher value the decree allows
--                             only in some areas (notes 2 and 11);
--            n_watchlist > 0  a watch-list substance over its reference value;
--            n_unfit > 0      in the recent year, an indicator over the value
--                             at which the decree calls the water unfit ("valor
--                             de no aptitud", notes to annex I table 3);
--            n_micro > 0      in the recent year, coliform bacteria or somatic
--                             coliphages found (a sign that the hygiene
--                             barrier may have been breached).
--   ok       at least one health-based result in the window and none of the
--            above.
--   unknown  no health-based result in the window (a network with only
--            chlorine, pH or turbidity readings is unknown, not ok).
--
-- Chlorate and chlorite between 0.25 and 0.70 mg/L (n_cond_dbp) do not set
-- the level: note 3 applies 0.70 mg/L wherever chlorine dioxide or
-- hypochlorite is used, which is how nearly every Spanish network is
-- disinfected; they are listed on the page.
-- Other indicator results over their parametric value (free chlorine,
-- colony counts, iron, sodium ...) do not set the level (article 6.2: they do
-- not make the water unfit); they are counted (n_ind) and listed.
--
-- est_size is NOT published: the number of samples, used only to order
-- search results and choose pages to pre-render (the files have no
-- population; sampling frequency grows with the volume supplied).

CREATE OR REPLACE TABLE network_summary AS
WITH s AS (
    SELECT id, count(*) AS n_samples, min(date) AS first_sample, max(date) AS last_sample,
           count(DISTINCT punto) AS n_points,
           count(*) FILTER (clase = 'Vigilancia sanitaria') AS n_vigilancia
    FROM sample GROUP BY 1
), h AS (
    SELECT id, count(DISTINCT sample_id) AS n_health_samples, max(date) AS last_health
    FROM result WHERE compared AND kind = 'health' GROUP BY 1
), f AS (
    SELECT id,
           count(DISTINCT param) FILTER (open) AS n_open,
           count(*) FILTER (fail = 'limit' AND NOT param_open) AS n_over_lim,
           max(date) FILTER (fail = 'limit') AS last_over_lim,
           count(*) FILTER (fail = 'cond' AND param IN ('Boro', 'Selenio')) AS n_cond,
           count(*) FILTER (fail = 'cond' AND param IN ('Clorato', 'Clorito')) AS n_cond_dbp,
           count(*) FILTER (fail = 'watchlist') AS n_watchlist,
           count(*) FILTER (fail = 'unfit' AND date >= (SELECT recent_start FROM meta_window)) AS n_unfit,
           count(*) FILTER (fail = 'micro' AND date >= (SELECT recent_start FROM meta_window)) AS n_micro,
           count(*) FILTER (fail = 'indicator') AS n_ind,
           list(DISTINCT en ORDER BY en) FILTER (fail = 'limit' AND NOT param_open)[1:6] AS past_names,
           list(DISTINCT en ORDER BY en) FILTER (fail = 'cond' AND param IN ('Boro', 'Selenio'))[1:6] AS cond_names,
           list(DISTINCT en ORDER BY en) FILTER (fail = 'cond' AND param IN ('Clorato', 'Clorito')) AS cond_dbp_names,
           list(DISTINCT en ORDER BY en) FILTER (fail = 'watchlist')[1:6] AS watchlist_names,
           list(DISTINCT en ORDER BY en) FILTER (fail = 'unfit' AND date >= (SELECT recent_start FROM meta_window))[1:6] AS unfit_names,
           list(DISTINCT en ORDER BY en) FILTER (fail = 'micro' AND date >= (SELECT recent_start FROM meta_window))[1:6] AS micro_names,
           list(DISTINCT en ORDER BY en) FILTER (fail = 'indicator')[1:8] AS ind_names
    FROM failure GROUP BY 1
)
SELECT n.id, n.name, n.gestor AS operator, n.muni, coalesce(m.name, n.muni_name) AS muni_name,
       n.prov, coalesce(pr.name, n.prov_name) AS prov_name, n.ccaa,
       coalesce(s.n_samples, 0) AS n_samples, s.first_sample, s.last_sample, s.n_points,
       coalesce(s.n_vigilancia, 0) AS n_vigilancia,
       coalesce(h.n_health_samples, 0) AS n_health_samples, h.last_health,
       coalesce(f.n_open, 0) AS n_open, coalesce(f.n_over_lim, 0) AS n_over_lim, f.last_over_lim, f.past_names,
       coalesce(f.n_cond, 0) AS n_cond, f.cond_names, coalesce(f.n_cond_dbp, 0) AS n_cond_dbp, f.cond_dbp_names,
       coalesce(f.n_watchlist, 0) AS n_watchlist, f.watchlist_names,
       coalesce(f.n_unfit, 0) AS n_unfit, f.unfit_names,
       coalesce(f.n_micro, 0) AS n_micro, f.micro_names,
       coalesce(f.n_ind, 0) AS n_ind, f.ind_names,
       CASE
         WHEN coalesce(h.n_health_samples, 0) = 0 THEN 'unknown'
         WHEN coalesce(f.n_open, 0) > 0 THEN 'act'
         WHEN coalesce(f.n_over_lim, 0) + coalesce(f.n_cond, 0) + coalesce(f.n_watchlist, 0)
              + coalesce(f.n_unfit, 0) + coalesce(f.n_micro, 0) > 0 THEN 'watch'
         ELSE 'ok'
       END AS status,
       -- seen in the latest data year (networks closed or renamed drop out)
       coalesce(s.last_sample >= (SELECT recent_start FROM meta_window), false) AS current,
       coalesce(s.n_samples, 0) AS est_size
FROM network n
LEFT JOIN s USING (id) LEFT JOIN h USING (id) LEFT JOIN f USING (id)
LEFT JOIN muni_ref m ON m.code = n.muni
LEFT JOIN prov_ref pr ON pr.prov = n.prov;

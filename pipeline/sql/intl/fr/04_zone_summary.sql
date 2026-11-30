-- zone_summary: one row per supply zone (unité de distribution, UDI).
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- Window: every sample dated from window_start (1 January, three years before
-- the latest year) to data_through (latest sample date); see 02_prepare.sql.
-- "Limit" = a limite de qualité (health-based, field limitequal of the result);
-- "reference" = a référence de qualité (indicator, field refqual). A result
-- fails when valtraduite is above the "<=" bound or below the ">=" bound.
--
--   act      n_open > 0: for at least one health-based parameter, a result on
--            the zone's most recent test date for that parameter is above its
--            limit, outside a dérogation. In other words a failure that has not
--            yet been followed by a passing result of the same parameter
--            (SANDRE code cdparametre) in the same zone.
--   watch    otherwise, if any of:
--            n_over_lim > 0     a health-based limit failed in the window and a
--                               later result of that parameter passed;
--            n_derog > 0        over a limit under a dérogation (sample flag
--                               plvconformitechimique = 'D');
--            n_flag_only > 0    the ARS marked a sample non-conform to the limits
--                               (plvconformitebacterio or plvconformitechimique
--                               = 'N') but no result in it is above its limit as
--                               published (limit missing or result withheld);
--            n_ref_micro > 0    a microbiological indicator reference (coliform
--                               bacteria, sulfite-reducing spores, colony
--                               counts: unit "/100mL" and the like) failed in
--                               the last 12 months (recent_start ..
--                               data_through). These show that the hygiene
--                               barrier may have been breached.
--   ok       sampled in the window and none of the above.
--   unknown  no sample in the window.
--
-- Chemical and physical indicator failures (conductivity, calco-carbonic
-- balance, temperature, pH, turbidity, iron, manganese, radon ...) do NOT set
-- the level: they mostly describe the natural character of the water or the
-- running of the plant, and over the last 12 months alone they touch about
-- two thirds of all zones, which would drown the health-based findings. They
-- are counted (n_ref, n_ref_recent) and listed on the zone page.
-- Microbiological indicators count for 12 months only, for the same reason.
--
-- current: the zone is in the commune links of the latest year or the year
-- before (small zones are not sampled every year, so they can miss one list).
-- Zones only in older lists have probably been merged or closed; they keep a
-- page and a status but are left out of commune and national counts.
--
-- est_pop is NOT published: sum over the zone's communes of the commune's
-- legal population divided by the number of zones serving that commune. It
-- only ranks zones for pre-rendering and search order.

CREATE TABLE zone_summary AS
WITH ids AS (
    SELECT cdreseau AS id FROM zone_commune UNION SELECT cdreseau FROM sample
), s AS (
    SELECT cdreseau AS id, count(DISTINCT referenceprel) AS n_samples,
           min(dateprel) AS first_sample, max(dateprel) AS last_sample,
           arg_max(distrlib, dateprel) AS operator, arg_max(moalib, dateprel) AS owner,
           arg_max(ugelib, dateprel) AS uge, arg_max(cddept, dateprel) AS cddept
    FROM sample GROUP BY 1
), f AS (
    SELECT cdreseau AS id,
           count(*) FILTER (kind = 'limit' AND NOT derog) AS n_over_lim,
           count(*) FILTER (derog) AS n_derog,
           count(DISTINCT cdparametre) FILTER (open) AS n_open,
           max(dateprel) FILTER (kind = 'limit') AS last_over_lim,
           count(*) FILTER (kind = 'reference') AS n_ref,
           count(*) FILTER (kind = 'reference' AND dateprel >= (SELECT recent_start FROM meta_window)) AS n_ref_recent,
           count(*) FILTER (kind = 'reference' AND micro AND dateprel >= (SELECT recent_start FROM meta_window)) AS n_ref_micro,
           max(dateprel) FILTER (kind = 'reference') AS last_ref,
           list(DISTINCT name ORDER BY name) FILTER (kind = 'limit' AND NOT param_open AND NOT derog)[1:6] AS past_names,
           list(DISTINCT name ORDER BY name) FILTER (derog)[1:6] AS derog_names,
           list(DISTINCT name ORDER BY name) FILTER (kind = 'reference' AND micro AND dateprel >= (SELECT recent_start FROM meta_window))[1:6] AS micro_ref_names,
           list(DISTINCT name ORDER BY name) FILTER (kind = 'reference' AND NOT micro AND dateprel >= (SELECT recent_start FROM meta_window))[1:8] AS ref_names
    FROM failure GROUP BY 1
), flag AS (
    SELECT s.cdreseau AS id, count(*) AS n_flag_only, max(s.dateprel) AS last_flag_only
    FROM sample s
    WHERE (s.conf_bact = 'N' OR s.conf_chim = 'N')
      AND NOT EXISTS (SELECT 1 FROM failure x WHERE x.referenceprel = s.referenceprel
                      AND x.cdreseau = s.cdreseau AND x.kind = 'limit')
    GROUP BY 1
), c AS (
    SELECT zc.cdreseau AS id, any_value(zc.nomreseau) AS name, count(*) AS n_communes, max(zc.year) AS links_year,
           sum(cr.pop / n.k) AS est_pop
    FROM zone_commune zc
    LEFT JOIN commune_ref cr ON cr.code = zc.insee
    JOIN (SELECT insee, count(*) AS k FROM zone_commune GROUP BY 1) n USING (insee)
    GROUP BY 1
)
SELECT ids.id,
       coalesce(c.name, ids.id) AS name,
       d.code AS dept, d.name AS dept_name, rg.code AS region, rg.name AS region_name,
       s.operator, s.owner, s.uge,
       coalesce(s.n_samples, 0) AS n_samples, s.first_sample, s.last_sample,
       coalesce(c.n_communes, 0) AS n_communes, c.links_year,
       coalesce(c.links_year >= (SELECT max(year) - 1 FROM zone_commune), false) AS current,
       coalesce(f.n_open, 0) AS n_open,
       coalesce(f.n_over_lim, 0) AS n_over_lim, f.last_over_lim, f.past_names,
       coalesce(f.n_derog, 0) AS n_derog, f.derog_names,
       coalesce(flag.n_flag_only, 0) AS n_flag_only, flag.last_flag_only,
       coalesce(f.n_ref, 0) AS n_ref, coalesce(f.n_ref_recent, 0) AS n_ref_recent,
       coalesce(f.n_ref_micro, 0) AS n_ref_micro, f.micro_ref_names, f.last_ref, f.ref_names,
       CASE
         WHEN coalesce(s.n_samples, 0) = 0 THEN 'unknown'
         WHEN coalesce(f.n_open, 0) > 0 THEN 'act'
         WHEN coalesce(f.n_over_lim, 0) + coalesce(f.n_derog, 0) + coalesce(flag.n_flag_only, 0)
              + coalesce(f.n_ref_micro, 0) > 0 THEN 'watch'
         ELSE 'ok'
       END AS status,
       round(c.est_pop) AS est_pop
FROM ids
LEFT JOIN s USING (id) LEFT JOIN f USING (id) LEFT JOIN flag USING (id) LEFT JOIN c USING (id)
-- cddept is "001", "02A", "971": the INSEE département code without the
-- padding zero for metropolitan départements.
LEFT JOIN departement d ON d.code = CASE WHEN coalesce(s.cddept, substr(ids.id, 1, 3)) LIKE '0%'
                                         THEN substr(coalesce(s.cddept, substr(ids.id, 1, 3)), 2)
                                         ELSE coalesce(s.cddept, substr(ids.id, 1, 3)) END
LEFT JOIN region rg ON rg.code = d.region;

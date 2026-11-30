-- Results per supply zone: failures, unresolved failures, and one card per
-- parameter group.
--
-- A result is attached to every zone its sample is reported against (see
-- 01_load.sql: upstream samples count for each zone they feed, as the ARS
-- reports them).
--
-- failure       every result in the window outside its limit or reference.
--   kind        'limit'     = above a limite de qualité (health-based);
--               'reference' = outside a référence de qualité only (indicator).
--   derog       an over-limit chemical result in a sample the ARS marked "D"
--               (conforme dans le cadre d'une dérogation): the limit is exceeded
--               under a temporary official exemption.
--   open        the result is on the zone's latest test date for that parameter
--               (and not under a dérogation): nothing has passed since.
-- open_failure  the open limit failures (these make a zone "act").
-- zone_card     per zone and group: latest headline value, number of samples
--               with the group tested, failures, state (act/watch/ok, same rule
--               as the zone). No row = not tested in the window.

CREATE TEMP VIEW zone_result AS
SELECT s.cdreseau, s.referenceprel, s.dateprel, s.conf_chim, r.*  EXCLUDE (referenceprel), p.grp, p.headline
FROM sample s JOIN result r USING (referenceprel) LEFT JOIN param p USING (cdparametre);

CREATE TABLE failure AS
SELECT cdreseau, referenceprel, dateprel, cdparametre, name, rq, value, unit, limitequal, refqual, grp,
       CASE WHEN over_lim THEN 'limit' ELSE 'reference' END AS kind,
       micro,
       over_lim AND NOT micro AND conf_chim = 'D' AS derog,
       false AS open
FROM zone_result WHERE over_lim OR over_ref;

-- Latest test date per (zone, parameter) for parameters that failed a limit.
CREATE TEMP TABLE last_test AS
SELECT z.cdreseau, z.cdparametre, max(z.dateprel) AS last_date
FROM zone_result z
SEMI JOIN (SELECT DISTINCT cdreseau, cdparametre FROM failure WHERE kind = 'limit') f USING (cdreseau, cdparametre)
WHERE z.limitequal IS NOT NULL
GROUP BY 1, 2;

UPDATE failure f SET open = true
FROM last_test l
WHERE f.cdreseau = l.cdreseau AND f.cdparametre = l.cdparametre AND f.dateprel = l.last_date
  AND f.kind = 'limit' AND NOT f.derog;

-- param_open: this parameter is currently failing in this zone (earlier
-- failures of it are not "resolved").
CREATE OR REPLACE TABLE failure AS
SELECT *, bool_or(open) OVER (PARTITION BY cdreseau, cdparametre) AS param_open FROM failure;

CREATE TABLE open_failure AS
SELECT * FROM failure WHERE open;

CREATE TABLE zone_card AS
WITH g AS (
    SELECT cdreseau AS id, grp,
           count(DISTINCT referenceprel) AS n,
           arg_max(struct_pack(value := value, rq := rq, unit := unit, lim := limitequal, date := dateprel,
                               name := name, over := over_lim),
                   (dateprel, coalesce(value, -1))) FILTER (headline) AS h
    FROM zone_result WHERE grp IS NOT NULL AND limitequal IS NOT NULL
    GROUP BY 1, 2
), f AS (
    SELECT cdreseau AS id, grp, count(*) AS n_over, max(dateprel) AS last_over,
           bool_or(open) AS open, bool_or(derog) AS derog,
           list(DISTINCT name ORDER BY name)[1:6] AS over_names
    FROM failure WHERE kind = 'limit' GROUP BY 1, 2
)
SELECT g.id, g.grp,
       list_position(['lead', 'pfas', 'nitrate', 'arsenic', 'bacteria', 'pesticides', 'byproducts', 'other'], g.grp) AS grp_order,
       CASE WHEN f.open THEN 'act' WHEN f.n_over > 0 THEN 'watch' ELSE 'ok' END AS state,
       g.n,
       g.h.name AS name, g.h.value AS value, g.h.rq AS rq, g.h.unit AS unit, g.h.lim AS lim,
       g.h.date AS date, g.h.over AS over,
       coalesce(f.n_over, 0) AS n_over, f.last_over, f.derog, f.over_names
FROM g LEFT JOIN f USING (id, grp);

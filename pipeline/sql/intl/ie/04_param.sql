-- Per zone and parameter: what was tested in the window and what failed.
--
-- Window   ${window_start} .. ${data_through}: the last three calendar years of
--          EPA results that are loaded (ie.py sets the dates from the data).
-- Recent   ${recent_start} .. ${data_through}: the last 12 months of results.
--
-- group    which card the parameter is shown on. Health-based parameters are the
--          microbiological and chemical parameters with a legal limit in the
--          European Union (Drinking Water) Regulations 2023 (S.I. 99/2023,
--          Schedule 1 Tables A and B). Everything else is an indicator parameter
--          (Table C: taste, colour, turbidity, aluminium, iron, manganese, coliform
--          bacteria, ...), whose values are "solely for monitoring purposes"
--          (Regulation 6(3)): a quality check rather than a health limit.
--            microbes   E. coli, enterococci (health)
--            lead       lead (health)
--            dbp        disinfection by-products: THMs, bromate, chlorate, chlorite,
--                       haloacetic acids (health)
--            nitrate    nitrate, nitrite (health)
--            pfas       PFAS (health; monitoring required from 12 January 2026)
--            pesticides individual and total pesticides (health). A parameter not
--                       named here but with a 0.1 ug/l limit is a pesticide.
--            chemical   other Part B chemicals: arsenic, fluoride, copper, ...
--            indicator  everything else (not health-based)
-- result   One row per zone, parameter and sampling date (several taps on one
--          day count once). A date fails if any line that day failed.
-- state    per parameter, the same levels as the zone:
--            act    health-based, failed in the recent 12 months, and no later
--                   passing result for that parameter in the zone;
--            watch  failed at some point in the window otherwise (an older or
--                   since-passed health failure, or any indicator failure);
--            ok     tested in the window, never failed.

CREATE OR REPLACE TABLE ie_param_class AS
WITH p AS (
    SELECT parameter, lower(parameter) AS p,
           mode(limit_value) AS lim, lower(mode(unit)) AS unit
    FROM ie_sample GROUP BY parameter
)
SELECT parameter,
       CASE
           WHEN regexp_matches(p, '(^|[^a-z])e\.? ?coli([^a-z]|$$)|escherichia|enterococ') THEN 'microbes'
           WHEN regexp_matches(p, 'coliform|clostridium|colony|cryptosporid') THEN 'indicator'
           WHEN regexp_matches(p, '(^|[^a-z])lead([^a-z]|$$)') THEN 'lead'
           WHEN regexp_matches(p, 'trihalomethane|(^|[^a-z])thms?([^a-z]|$$)|bromate|chlorate|chlorite|haloacetic|haa5|chloroform|bromoform|bromodichloromethane|dibromochloromethane') THEN 'dbp'
           WHEN regexp_matches(p, 'nitrate|nitrite') THEN 'nitrate'
           WHEN regexp_matches(p, 'pfas|perfluoro|polyfluoro|pfoa|pfos') THEN 'pfas'
           WHEN regexp_matches(p, 'pesticide|mcpa|mcpb|mecoprop|glyphosate|ampa|2,4-d|2,4 d|clopyralid|triclopyr|fluroxypyr|dicamba|atrazine|simazine|bentazone|isoproturon|diuron|chlorotoluron|chlortoluron|linuron|metaldehyde|dichlorprop|aminopyralid|picloram|propyzamide|carbetamide|glufosinate|aldrin|dieldrin|heptachlor|terbuthylazine|tebuconazole|dichlorobenzamide|metsulfuron|ethofumesate|bromoxynil|ioxynil|chlorpyrifos|cypermethrin|permethrin|diazinon|pendimethalin|prosulfocarb|flufenacet|metazachlor|epoxiconazole|propiconazole') THEN 'pesticides'
           WHEN lim = 0.1 AND regexp_matches(coalesce(unit, ''), '(µ|u|μ)g') THEN 'pesticides'
           WHEN regexp_matches(p, 'arsenic|fluoride|copper|nickel|antimony|cadmium|chromium|mercury|selenium|boron|benzene|benzo|polycyclic|aromatic hydrocarbon|cyanide|dichloroethane|tetrachloroethene|trichloroethene|vinyl chloride|acrylamide|epichlorohydrin|uranium|bisphenol|microcystin|tritium|radon|indicative dose') THEN 'chemical'
           ELSE 'indicator'
       END AS grp
FROM p;

CREATE OR REPLACE TABLE ie_result AS
SELECT s.code, s.sample_date, s.parameter, c.grp, c.grp <> 'indicator' AS health,
       bool_or(coalesce(s.over, false)) AS over,
       max(s.value) AS value,
       mode(s.unit) AS unit,
       mode(s.limit_value) AS limit_value
FROM ie_sample s JOIN ie_param_class c USING (parameter)
WHERE s.sample_date BETWEEN DATE '${window_start}' AND DATE '${data_through}'
GROUP BY ALL;

CREATE OR REPLACE TABLE ie_zone_param AS
WITH agg AS (
    SELECT code, parameter, grp, health,
           count(*) AS n_days,
           count(*) FILTER (over) AS n_over,
           min(sample_date) AS first_date,
           max(sample_date) AS last_date,
           max(sample_date) FILTER (over) AS last_over,
           max(sample_date) FILTER (NOT over) AS last_pass,
           max(value) FILTER (over) AS worst,
           arg_max(sample_date, value) FILTER (over AND value IS NOT NULL) AS worst_date,
           mode(unit) AS unit,
           mode(limit_value) AS limit_value
    FROM ie_result
    GROUP BY ALL
)
SELECT *,
       last_over IS NOT NULL AND (last_pass IS NULL OR last_pass <= last_over) AS unresolved,
       CASE
           WHEN health AND last_over >= DATE '${recent_start}'
                AND (last_pass IS NULL OR last_pass <= last_over) THEN 'act'
           WHEN n_over > 0 THEN 'watch'
           ELSE 'ok'
       END AS state
FROM agg;

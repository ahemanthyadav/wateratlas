-- supply_summary: one row per registered drinking-water supply, with its
-- bottom line for the reporting year ${year} (1 January to 31 December).
--
-- THE BOTTOM LINE (status). This is the definition; the site only words it.
-- New Zealand publishes no test results per supply, so (per the second-wave
-- decision in docs/INTERNATIONAL.md) the bottom line rests on the regulator's
-- own records for the year: consumer advisories, notifications, the treatment
-- barriers on the register, and, for council and government supplies, the
-- supplier's self-reported performance against the Drinking Water Quality
-- Assurance Rules (DWQAR). "Germ treatment rules" means the three DWQAR
-- treatment categories: bacterial treatment, protozoa treatment, and
-- treatment for small and medium supplies. Verdict words are the regulator's:
-- All met = 100 % of reported requirements met, Almost met = 95–99 %,
-- Partially met = 1–94 %, None met = 0 %.
--
--   act      any of:
--            act_advisory  a long-term boil-water, do-not-drink or do-not-use
--                          advisory was still in force on 31 December
--                          (lt_end > lt_info and lt_boil + lt_dnd + lt_dnu > 0:
--                          the file counts long-term advisories in force at
--                          year end without their category, so an informational
--                          notice is taken to be the one still in force first);
--            act_barrier   the register says a required bacterial or protozoal
--                          treatment barrier is missing from at least one
--                          treatment plant (bacteria_barrier or
--                          protozoa_barrier = 'No');
--            act_rules     a germ treatment rule category was Partially met or
--                          None met (under 95 % of requirements met).
--   watch    otherwise, any of:
--            w_advisory    any temporary advisory during the year, a long-term
--                          advisory lifted before year end, or a long-term
--                          informational notice;
--            w_ecoli       a laboratory notified E. coli (at or above 1 per
--                          100 mL) in the supply's drinking water;
--            w_chem        a laboratory notified a chemical above its maximum
--                          acceptable value (MAV);
--            w_supplier    the supplier notified that the water was or may have
--                          been unsafe, or of a MAV exceedance;
--            w_rules       any DWQAR category Almost met, Partially met or None
--                          met (other than the act_rules cases);
--            w_unreported  the supply is in the rules file and has at least one
--                          category with a verdict, but another applicable
--                          category has "No reports submitted" or "Invalid
--                          reports";
--            w_residual    the register says residual disinfection is missing
--                          from a distribution zone where it is required;
--            w_plan        a required drinking water safety plan was not lodged.
--   ok       none of the above, and the supply reported against the Rules:
--            at least one applicable DWQAR category, every one of them All met.
--   unknown  none of the above and no DWQAR verdict: private and community
--            supplies (not in the rules file) and council or government
--            supplies that sent no valid report. Never shown as ok.
--
-- A record in this file is a compliance record, not a test result and not a
-- statement that the water was or is unsafe.

CREATE OR REPLACE TABLE supply_summary AS
WITH v AS (
    SELECT *,
        -- every DWQAR category with its verdict, in the order the site lists them
        [{'k': 'source', 'v': r_source}, {'k': 'cyano', 'v': r_cyano},
         {'k': 'bacteria', 'v': r_bacteria}, {'k': 'protozoa', 'v': r_protozoa},
         {'k': 'small', 'v': r_small}, {'k': 'treat_chem', 'v': r_treat_chem},
         {'k': 'dz_chem', 'v': r_dz_chem}, {'k': 'dz_micro', 'v': r_dz_micro},
         {'k': 'dz_safety', 'v': r_dz_safety}, {'k': 'residual', 'v': r_residual}] AS cats
    FROM supply
), f AS (
    SELECT * EXCLUDE (cats),
        (lt_end > lt_info AND lt_boil + lt_dnd + lt_dnu > 0) AS act_advisory,
        (bacteria_barrier = 'no' OR protozoa_barrier = 'no') AS act_barrier,
        [c.k FOR c IN cats IF c.k IN ('bacteria', 'protozoa', 'small') AND c.v IN ('partly', 'none')] AS germ_failed,
        [c.k FOR c IN cats IF c.v IN ('almost', 'partly', 'none')] AS rules_short,
        [c.k FOR c IN cats IF c.v IN ('no_report', 'invalid')] AS rules_unreported,
        len([c FOR c IN cats IF c.v IN ('met', 'almost', 'partly', 'none')]) AS n_rules_verdicts,
        len([c FOR c IN cats IF c.v = 'met']) AS n_rules_met
    FROM v
), g AS (
    SELECT *,
        len(germ_failed) > 0 AS act_rules,
        (tmp_n > 0 OR (lt_n > 0 AND lt_end < lt_n) OR lt_info > 0) AS w_advisory,
        n_lab_ecoli > 0 AS w_ecoli,
        n_lab_chem > 0 AS w_chem,
        (n_sup_unsafe > 0 OR n_sup_mav > 0) AS w_supplier,
        len(rules_short) > 0 AS w_rules,
        (n_rules_verdicts > 0 AND len(rules_unreported) > 0) AS w_unreported,
        residual_barrier = 'no' AS w_residual,
        dwsp = 'missing' AS w_plan
    FROM f
)
SELECT *,
    CASE
        WHEN act_advisory OR act_barrier OR act_rules THEN 'act'
        WHEN w_advisory OR w_ecoli OR w_chem OR w_supplier OR w_rules OR w_unreported
             OR w_residual OR w_plan THEN 'watch'
        WHEN n_rules_verdicts > 0 AND n_rules_met = n_rules_verdicts THEN 'ok'
        ELSE 'unknown'
    END AS status,
    [x.k FOR x IN [{'k': 'advisory', 'b': act_advisory}, {'k': 'barrier', 'b': act_barrier},
                   {'k': 'rules', 'b': act_rules}] IF x.b] AS act_why,
    [x.k FOR x IN [{'k': 'advisory', 'b': w_advisory}, {'k': 'ecoli', 'b': w_ecoli}, {'k': 'chem', 'b': w_chem},
                   {'k': 'supplier', 'b': w_supplier}, {'k': 'rules', 'b': w_rules},
                   {'k': 'unreported', 'b': w_unreported}, {'k': 'residual', 'b': w_residual},
                   {'k': 'plan', 'b': w_plan}] IF x.b] AS watch_why
FROM g;

-- region_summary: supplies per region by status (counts of supplies, and of
-- the people they report serving where a population is given).
CREATE OR REPLACE TABLE region_summary AS
SELECT r.code, r.name, r.slug,
    count(s.id) AS supplies,
    count(s.id) FILTER (s.status = 'act') AS act,
    count(s.id) FILTER (s.status = 'watch') AS watch,
    count(s.id) FILTER (s.status = 'ok') AS ok,
    count(s.id) FILTER (s.status = 'unknown') AS unknown,
    sum(s.pop) AS pop,
    sum(s.pop) FILTER (s.status = 'act') AS pop_act,
    CASE WHEN count(s.id) FILTER (s.status = 'act') > 0 THEN 'act'
         WHEN count(s.id) FILTER (s.status = 'watch') > 0 THEN 'watch'
         WHEN count(s.id) FILTER (s.status = 'ok') > 0 THEN 'ok' ELSE 'unknown' END AS worst
FROM region r LEFT JOIN supply_summary s ON s.region = r.code
GROUP BY ALL;

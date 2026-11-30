-- Staging tables, filled one source file at a time by 01-04.
--
-- result: one row per (sample, parameter) from the three sample-level files
-- (controle semestral, vigilância parâmetros básicos, vigilância demais
-- parâmetros), for water systems (SAA) and collective alternative supplies
-- (SAC) only. Individual supplies (SAI) are not water systems and are left out.
-- Samples at the intake (raw water) and before disinfection are left out too:
-- they are not the water people drink.
--
--   src      'controle' (the operator's own monitoring) or 'vigilancia'
--            (the health sector's independent sampling)
--   point    'plant' (treatment outlet), 'network' (distribution system, the
--            alternative supply itself, public taps) or 'building' (a tap or
--            tank inside a building, after its own storage)
--   vmp      the legal maximum (valor máximo permitido) as given in the file;
--            for the basic parameters, which carry none, from Portaria GM/MS
--            888/2021 as used in the operators' own monthly classes (02_vig_basic).
--   vmin     a legal minimum, where there is one (pH 6.0)
--   value    the numeric result; NULL for censored results (MENOR_LD/MENOR_LQ)
--   present  E. coli / total coliforms: true = present in 100 mL
CREATE TABLE result (
    src VARCHAR, sid VARCHAR, code VARCHAR, tipo VARCHAR, mun6 VARCHAR,
    inst VARCHAR, sys_name VARCHAR,
    date DATE, point VARCHAR, point_label VARCHAR,
    grp_src VARCHAR, param VARCHAR, unit VARCHAR,
    vmp DOUBLE, vmin DOUBLE, rq VARCHAR, value DOUBLE, present BOOLEAN
);

-- ctl_month: the operators' monthly basic-parameter report, already counted
-- by SISAGUA: per system, município, month, monitoring point and parameter,
-- the number of samples analysed and the number in each class.
CREATE TABLE ctl_month (
    code VARCHAR, tipo VARCHAR, mun6 VARCHAR, inst VARCHAR, sys_name VARCHAR,
    year INTEGER, month INTEGER, point VARCHAR, point_label VARCHAR,
    param VARCHAR, campo VARCHAR, valor DOUBLE
);

-- Regulatory monitoring results for public supply zones, from the EPA's yearly
-- workbooks ("Drinking Water Monitoring Results and Water Supply Details for
-- Ireland - Year NNNN", SAFER-Data). ie.py fills this table: it finds the results
-- and exceedance sheets and their columns from the header text, because the
-- layout is not documented and has changed between years.
--
-- One row per result line in the workbook. Only public supply zones (codes
-- NNNNPUBNNNN) are kept; group schemes and private supplies are dropped.
--
-- over     TRUE when the workbook marks the line as failing its limit (an
--          exceedance sheet, or a pass/fail column), or when the numeric result
--          is above the numeric limit given on the same line. NULL = not known.
-- source   'results' (the all-results sheet) or 'exceedances'.

CREATE OR REPLACE TABLE ie_sample (
    code VARCHAR,
    sample_date DATE,
    parameter VARCHAR,
    value DOUBLE,
    value_text VARCHAR,
    unit VARCHAR,
    limit_value DOUBLE,
    over BOOLEAN,
    source VARCHAR,
    file VARCHAR
);

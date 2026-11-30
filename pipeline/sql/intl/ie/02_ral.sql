-- The EPA Remedial Action List (RAL): "a register of public water supplies that are
-- in need of corrective action" (EPA). Read from the EPA's WFS layer EPA:DW_RAL,
-- listed on data.gov.ie under CC BY 4.0. One row per listed supply.
--
-- reasons  the EPA's tick-boxes, as short keys:
--            crypto       inadequate treatment for Cryptosporidium
--            disinfection inadequate disinfection
--            ecoli        E. coli / enterococci failure
--            thm          elevated trihalomethanes
--            pesticides   elevated pesticides
--            hse          the HSE raised treatment concerns
--            aluminium    excessive aluminium
--            turbidity    poor turbidity removal
--            audit        an EPA audit observation (lack of operational control)
-- due      the action programme completion date, as the EPA writes it ("June 2026").

CREATE OR REPLACE TABLE ie_ral AS
WITH f AS (SELECT unnest(features) AS f FROM read_json('${ral}', maximum_object_size = 100000000)),
p AS (SELECT f.properties AS p FROM f)
SELECT trim(p.Scheme_Code) AS code,
       trim(p.Water_Supply_Name) AS ral_name,
       TRY_CAST(p.Population_Served AS INTEGER) AS ral_pop,
       trim(p.County) AS ral_county,
       nullif(trim(p.Proposed_Action_Programme), '') AS action,
       nullif(trim(p.Action_Programme_Completion_Date), '') AS due,
       list_filter([
           CASE WHEN p."Inadequate_Treatment_for_Cryptosporidium" = 'True' THEN 'crypto' END,
           CASE WHEN p."Inadequate_Treatment_-_Inadequate_Disinfection" = 'True' THEN 'disinfection' END,
           CASE WHEN p."E_coli/Enterococci_Failure" = 'True' THEN 'ecoli' END,
           CASE WHEN p."Elevated_THMs" = 'True' THEN 'thm' END,
           CASE WHEN p."Elevated_Pesticides" = 'True' THEN 'pesticides' END,
           CASE WHEN p."HSE_Raised_Treatment_Concerns" = 'True' THEN 'hse' END,
           CASE WHEN p."Excessive_Aluminium" = 'True' THEN 'aluminium' END,
           CASE WHEN p."Poor_Turbidity_Removal" = 'True' THEN 'turbidity' END,
           CASE WHEN p."EPA_Audit_Observation" = 'True' THEN 'audit' END
       ], lambda x: x IS NOT NULL) AS reasons
FROM p;

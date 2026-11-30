-- Public water supply zones, from Uisce Éireann's open-data workbook (CC BY 4.0).
-- One row per zone. The zone code is the EPA's EDEN code: the same key as the
-- Remedial Action List (Scheme_Code) and the EPA monitoring results.
--
-- la      the Water Services Area, i.e. the local authority (31 of them).
-- county  the traditional county the authority is in (the four Dublin
--         authorities -> Dublin; Cork City -> Cork; Galway City -> Galway).
-- pop     Uisce Éireann's population for the zone; the date is in the column
--         header and is recorded in meta by ie.py.

CREATE OR REPLACE TABLE ie_zone AS
WITH src AS (
    SELECT trim("EDEN Water Supply Zone Code") AS code,
           trim("Water Supply Zone Name") AS name,
           trim("Water Services Area") AS la,
           nullif(nullif(trim("Water Resource Zone Code"), 'NA'), '') AS wrz,
           trim("WSZ ID") AS wsz_id,
           TRY_CAST(COLUMNS('(?i)^population') AS INTEGER) AS pop
    FROM read_xlsx('${zones}', all_varchar = true)
    WHERE "EDEN Water Supply Zone Code" IS NOT NULL
)
SELECT code, name, la,
       regexp_replace(regexp_replace(lower(la), '[^a-z0-9]+', '-', 'g'), '(^-|-$$)', '', 'g') AS la_slug,
       CASE WHEN la IN ('Dublin City', 'Fingal', 'South Dublin', 'Dun Laoghaire-Rathdown') THEN 'Dublin'
            WHEN la = 'Cork City' THEN 'Cork'
            WHEN la = 'Galway City' THEN 'Galway'
            ELSE la END AS county,
       wrz, wsz_id, pop
FROM src;

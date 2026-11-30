-- Raw tables, from the CSVs that pipeline/intl/ee.py flattens out of the
-- Health Board's XML files, and the Land Board's settlement units.
--
-- sample_raw   one row per sampling (proovivõtt) in the yearly files.
-- result_raw   one row per parameter result (näitaja) of each lab report
--              (katseprotokoll) of a sampling. `verdict` and `report_verdict`
--              are the inspector's: "vastab nõuetele" (meets the requirements)
--              or "ei vasta nõuetele" (does not); a few say "Kvaliteediklass I".
-- system_raw   the register of water systems (veevärgid). x/y are L-EST97
--              (EPSG:3301) with x = northing and y = easting, as in the file.
-- settlement   settlement units (asustusüksused, EHAK) with a point inside
--              each, in WGS84; only used to place systems without coordinates.

CREATE TABLE sample_raw AS
SELECT * FROM read_csv('${samples}', header = false, quote = '"', escape = '"',
    columns = {'sample_id': 'BIGINT', 'system_id': 'BIGINT', 'system_name': 'VARCHAR', 'water_type': 'VARCHAR',
               'sampled': 'DATE', 'purpose': 'VARCHAR', 'point_id': 'BIGINT', 'point': 'VARCHAR'});

CREATE TABLE result_raw AS
SELECT * FROM read_csv('${results}', header = false, quote = '"', escape = '"',
    columns = {'sample_id': 'BIGINT', 'report_n': 'INTEGER', 'report': 'VARCHAR', 'report_verdict': 'VARCHAR',
               'param_id': 'INTEGER', 'name': 'VARCHAR', 'value_raw': 'VARCHAR', 'unit': 'VARCHAR',
               'verdict': 'VARCHAR'});

CREATE TABLE system_raw AS
SELECT * FROM read_csv('${systems}', header = false, quote = '"', escape = '"',
    columns = {'id': 'BIGINT', 'name': 'VARCHAR', 'operator_id': 'BIGINT', 'operator': 'VARCHAR',
               'consumers': 'BIGINT', 'm3_day': 'DOUBLE', 'm3_year': 'DOUBLE', 'areas': 'VARCHAR',
               'x': 'DOUBLE', 'y': 'DOUBLE', 'sp_x': 'DOUBLE', 'sp_y': 'DOUBLE', 'types': 'VARCHAR',
               'last_inspection': 'DATE', 'rating': 'VARCHAR', 'rating_date': 'DATE', 'notes': 'VARCHAR',
               'n_points': 'INTEGER', 'control_plan': 'VARCHAR', 'control_plan_until': 'DATE'});

CREATE TABLE settlement AS
SELECT ANIMI AS name, AKOOD AS code, TYYP AS kind, ONIMI AS municipality, OKOOD AS municipality_code,
       MNIMI AS county, MKOOD AS county_code,
       ST_Transform(ST_PointOnSurface(geom), 'EPSG:3301', 'EPSG:4326') AS pt
FROM ST_Read('${settlements}');

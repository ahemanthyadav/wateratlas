-- Raw K-water file, one row per treatment plant x month, turned into one row per
-- plant x month x parameter. Blank cells are untested parameters and are dropped
-- (UNPIVOT skips NULLs). Plus the lookup tables kept next to this file:
--   params.csv     the 60 parameters in the file, with the legal limit
--   provinces.csv  the 17 provinces / metropolitan cities, with the names used
--                  in the K-water file and their English names
--   areas.csv      city and county names (시·군) inside the provinces, with
--                  English names
-- and the city/county outlines (admdongkor, from Statistics Korea SGIS).

CREATE TABLE raw AS
SELECT * FROM read_csv('${csv}', header = true, all_varchar = true, encoding = 'utf-8');

CREATE TABLE raw_long AS
SELECT 검사연월 AS ym, 수도사업자 AS supplier, 시설명 AS facility, nullif(trim(소재지), '') AS location,
       수원 AS source, TRY_CAST(시설용량 AS DOUBLE) AS capacity, 채수일자::DATE AS date,
       col, trim(val) AS val
FROM (UNPIVOT raw ON COLUMNS(* EXCLUDE (검사연월, 수도사업자, 시설명, 소재지, 수원, 시설용량, 채수일자))
      INTO NAME col VALUE val)
WHERE trim(val) <> '';

CREATE TABLE param AS
SELECT *, row_number() OVER () AS ord
FROM read_csv('${params}', header = true, all_varchar = false,
              columns = {'col': 'VARCHAR', 'key': 'VARCHAR', 'en': 'VARCHAR', 'unit': 'VARCHAR',
                         'lim': 'DOUBLE', 'lim_lo': 'DOUBLE', 'kind': 'VARCHAR', 'cls': 'VARCHAR',
                         'card': 'VARCHAR', 'law': 'VARCHAR'});

CREATE TABLE province AS
SELECT * FROM read_csv('${provinces}', header = true,
                       columns = {'sido': 'VARCHAR', 'key': 'VARCHAR', 'ko': 'VARCHAR', 'aliases': 'VARCHAR',
                                  'en': 'VARCHAR', 'whole': 'BOOLEAN'});

CREATE TABLE area_name AS
SELECT * FROM read_csv('${areas}', header = true,
                       columns = {'sido': 'VARCHAR', 'ko': 'VARCHAR', 'en': 'VARCHAR'});

CREATE TABLE boundary AS
SELECT sggcd, sggnm, sidocd, sidonm, geometry AS geom FROM read_parquet('${sgg}');

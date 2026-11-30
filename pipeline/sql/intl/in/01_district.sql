-- Districts: Survey of India boundaries as published on the National Water Data Portal
-- ("District NWIC"), keyed by LGD district code (dtcode, leading zeros dropped: '006' -> '6').
--
-- The shapefile is in EPSG:7755 (WGS 84 / India NSF LCC). Invalid rings are repaired with
-- ST_Buffer(geom, 0) in the projected system, then the geometry is moved to EPSG:4326.
--
-- Two polygons (Mirpur, Muzaffarabad) carry dtcode 999. They are part of Survey of India's
-- depiction of Jammu & Kashmir but have no LGD code and no monitoring data, so they stay on
-- the map (has_page = false) and get no district page.
--
-- State names are the file's, with three spelling slips corrected for display.
CREATE TABLE district AS
SELECT
    CASE WHEN dtcode = '999' THEN 'x-' || lower(regexp_replace(district, '[^A-Za-z]', '', 'g'))
         ELSE CAST(CAST(dtcode AS INTEGER) AS VARCHAR) END                AS code,
    trim(district)                                                       AS name,
    stcode                                                               AS state_code,
    CASE state_name
        WHEN 'Arunanchal Pradesh' THEN 'Arunachal Pradesh'
        WHEN 'Andaman & Nicobar Island' THEN 'Andaman & Nicobar Islands'
        WHEN 'Dadra & Nagar Havelli and Daman & Diu' THEN 'Dadra & Nagar Haveli and Daman & Diu'
        ELSE state_name END                                              AS state_name,
    dtcode <> '999'                                                      AS has_page,
    ST_Transform(CASE WHEN ST_IsValid(geom) THEN geom ELSE ST_Buffer(geom, 0) END,
                 'EPSG:7755', 'EPSG:4326')                               AS geom
FROM ST_Read('${shp}');

UPDATE district SET geom = ST_Buffer(geom, 0) WHERE NOT ST_IsValid(geom);

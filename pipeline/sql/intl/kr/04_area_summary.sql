-- area_summary: one row per city/county area with at least one plant: how many
-- plants it has at each level. Areas have no bottom line of their own; the map
-- colours an area by its most serious plant, and light red when only some of its
-- plants need attention (zones / zones_act in map.geojson).
-- area_geom: the area's outline (dissolved city/county outlines), for the map.

CREATE TABLE area_summary AS
SELECT a.id, a.en, a.ko, a.province, a.province_ko, a.whole,
       count(*) AS n_plants,
       count(*) FILTER (NOT s.kwater) AS n_local,
       count(*) FILTER (s.kwater) AS n_kwater,
       count(*) FILTER (s.status = 'act') AS n_act,
       count(*) FILTER (s.status = 'watch') AS n_watch,
       count(*) FILTER (s.status = 'ok') AS n_ok,
       count(*) FILTER (s.status = 'unknown') AS n_unknown,
       sum(s.capacity) FILTER (NOT s.kwater) AS capacity_local,
       CASE WHEN count(*) FILTER (s.status = 'act') > 0 THEN 'act'
            WHEN count(*) FILTER (s.status = 'watch') > 0 THEN 'watch'
            WHEN count(*) FILTER (s.status = 'ok') > 0 THEN 'ok'
            ELSE 'unknown' END AS worst
FROM area a JOIN plant_summary s ON s.area = a.id
GROUP BY ALL;

CREATE TABLE area_geom AS
SELECT area AS id, ST_Union_Agg(geom) AS geom, count(*) AS n_outlines
FROM boundary_area WHERE area IS NOT NULL GROUP BY area;

CREATE TABLE meta_counts AS
SELECT (SELECT count(*) FROM plant_summary) AS n_plants,
       (SELECT count(*) FROM area_summary) AS n_areas,
       (SELECT count(DISTINCT supplier) FROM plant) AS n_suppliers,
       (SELECT count(*) FROM plant WHERE kwater) AS n_kwater,
       (SELECT count(*) FROM plant WHERE area IS NULL) AS n_no_area,
       (SELECT count(*) FROM raw) AS n_rows,
       (SELECT count(*) FROM result) AS n_results,
       (SELECT count(*) FROM result WHERE over) AS n_over;

-- EPA service-area polygons, and the final system -> county table.
-- Expects TEMP TABLE sab_raw, loaded by build_db.py (ST_Read cannot glob).

-- One row per source feature (a handful of systems have more than one). About
-- 7% arrive self-intersecting after generalisation; a zero buffer repairs them
-- (ST_MakeValid fails on some with a "mixed-dimension" error).
CREATE TABLE service_area AS
SELECT pwsid, name, provider_type, method, verification, ST_Buffer(geom, 0) AS geom
FROM sab_raw;

-- Overlap of each service area with each county. Areas are in square degrees,
-- which is fine because only same-place ratios are used:
--   area_share   = part of the system's service area inside the county
--   county_cover = part of the county covered by the service area
CREATE TEMP TABLE boundary_county AS
WITH x AS (
    SELECT s.pwsid, k.fips, any_value(ST_Area(k.geom)) AS county_area,
           sum(ST_Area(ST_Intersection(s.geom, k.geom))) AS a
    FROM service_area s JOIN county k ON ST_Intersects(s.geom, k.geom)
    GROUP BY s.pwsid, k.fips
)
SELECT pwsid, fips, a / sum(a) OVER (PARTITION BY pwsid) AS area_share,
       least(a / county_area, 1.0) AS county_cover
FROM x WHERE a > 0;

-- A county counts as served when SDWIS says so, or when the mapped service
-- area puts at least 5% of itself inside the county, or covers at least a
-- quarter of the county (small independent cities inside a big utility).
-- Smaller overlaps are mostly boundary slivers.
--
-- pop_share splits the system's reported population across its counties so
-- county totals do not count the same people several times. With a polygon,
-- each county's weight is (county population x county_cover): the people
-- living under the service area if the county were evenly populated. Without
-- one, the weight is county population. It is an estimate, not a reported figure.
CREATE TABLE system_county AS
WITH u AS (
    SELECT coalesce(s.pwsid, b.pwsid) AS pwsid, coalesce(s.fips, b.fips) AS fips,
           s.pwsid IS NOT NULL AS in_sdwis, b.area_share, b.county_cover
    FROM sdwis_county s
    FULL JOIN (SELECT * FROM boundary_county
               WHERE area_share >= 0.05 OR county_cover >= 0.25) b
      ON s.pwsid = b.pwsid AND s.fips = b.fips
), w AS (
    SELECT u.*, coalesce(k.population, 50000) AS cpop,
           count(u.area_share) OVER p > 0 AS has_boundary
    FROM u JOIN county k USING (fips)
    WINDOW p AS (PARTITION BY pwsid)
), x AS (
    SELECT *, CASE WHEN has_boundary THEN cpop * coalesce(county_cover, 0) ELSE cpop END AS weight
    FROM w
)
SELECT pwsid, fips,
       CASE WHEN in_sdwis AND area_share IS NOT NULL THEN 'both'
            WHEN in_sdwis THEN 'sdwis' ELSE 'boundary' END AS source,
       area_share, county_cover,
       coalesce(weight / nullif(sum(weight) OVER (PARTITION BY pwsid), 0),
                1.0 / count(*) OVER (PARTITION BY pwsid)) AS pop_share
FROM x;

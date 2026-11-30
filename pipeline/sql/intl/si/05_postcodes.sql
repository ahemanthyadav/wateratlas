-- Slovenia: postcode search. One row per (poštna številka, supply zone) it leads to.
--
-- Source: GURS Register prostorskih enot (CC BY 4.0): postal areas (poštni okoliši) and
-- municipalities (občine), WGS84 polygons. Supply-zone outlines are not published, so a
-- zone is placed by its state-monitoring sampling points (every year on disk, exact
-- points; they are used here only for the join and never published):
--   in_area      - at least one sampling point of the zone lies inside the postal area.
--   municipality - fallback for a postal area with no sampling point of any zone: the
--                  zones with a sampling point in a municipality that covers at least
--                  ${min_ob_share} of the postal area (the municipality with the largest
--                  share when none does).
--   nearby       - last resort, when neither finds a zone (municipalities with no sampling
--                  point, served by a neighbour's system): the ${max_nearby} zones whose
--                  nearest sampling point is closest to the postal area, within ${nearby_km} km.
-- Only listed zones (not renumbered) are used. Order: in_area, municipality, nearby; then
-- municipality share or distance, zones sampled in the window first, then users (largest first).

CREATE OR REPLACE TABLE postal_area AS
SELECT SIFRA::VARCHAR AS code, NAZIV AS name, ST_MakeValid(geom) AS geom
FROM ST_Read('${postal}');

CREATE OR REPLACE TABLE municipality AS
SELECT SIFRA::INTEGER AS code, NAZIV AS name, ST_MakeValid(geom) AS geom
FROM ST_Read('${municipalities}');

CREATE OR REPLACE TEMP TABLE zone_point AS
SELECT DISTINCT s.zone, ST_Point(round(s.lon, 6), round(s.lat, 6)) AS pt
FROM sample s JOIN zone_summary z ON z.id = s.zone
WHERE z.replaced_by IS NULL AND s.lon IS NOT NULL;

CREATE OR REPLACE TEMP TABLE pz_in AS
SELECT p.code, zp.zone, count(*) AS n_points
FROM postal_area p JOIN zone_point zp ON ST_Contains(p.geom, zp.pt)
GROUP BY ALL;

CREATE OR REPLACE TEMP TABLE pt_ob AS
SELECT p.code, m.code AS ob, m.name AS ob_name,
       ST_Area(ST_Intersection(p.geom, m.geom)) / ST_Area(p.geom) AS share
FROM postal_area p JOIN municipality m ON ST_Intersects(p.geom, m.geom);

CREATE OR REPLACE TEMP TABLE ob_zone AS
SELECT m.code AS ob, zp.zone
FROM municipality m JOIN zone_point zp ON ST_Contains(m.geom, zp.pt)
GROUP BY ALL;

CREATE OR REPLACE TABLE postcode_zone AS
WITH fallback_ob AS (
    SELECT code, ob, ob_name, share FROM (
        SELECT *, row_number() OVER (PARTITION BY code ORDER BY share DESC) AS rn FROM pt_ob)
    WHERE (share >= ${min_ob_share} OR rn = 1)
      AND code NOT IN (SELECT code FROM pz_in)
), m AS (
    SELECT f.code, oz.zone, max(f.share) AS share, arg_max(f.ob_name, f.share) AS ob_name
    FROM fallback_ob f JOIN ob_zone oz USING (ob)
    GROUP BY ALL
), near AS (
    SELECT code, zone, km FROM (
        SELECT code, zone, km, row_number() OVER (PARTITION BY code ORDER BY km, zone) AS rn FROM (
            SELECT p.code, zp.zone,
                   min(ST_Distance(ST_Transform(p.geom, 'EPSG:4326', 'EPSG:3794', always_xy := true),
                                   ST_Transform(zp.pt, 'EPSG:4326', 'EPSG:3794', always_xy := true))) / 1000 AS km
            FROM postal_area p, zone_point zp
            WHERE p.code NOT IN (SELECT code FROM pz_in UNION SELECT code FROM m)
              AND ST_DWithin(p.geom, zp.pt, ${nearby_km} / 75.0)  -- coarse prefilter in degrees
            GROUP BY ALL))
    WHERE rn <= ${max_nearby} AND km <= ${nearby_km}
), u AS (
    SELECT code, zone, 'in_area' AS how, NULL::DOUBLE AS share, NULL::VARCHAR AS ob_name, NULL::DOUBLE AS km FROM pz_in
    UNION ALL
    SELECT code, zone, 'municipality', share, ob_name, NULL FROM m
    UNION ALL
    SELECT code, zone, 'nearby', NULL, NULL, km FROM near
)
SELECT u.code, p.name AS postal_name, u.zone, u.how, u.ob_name, round(u.km, 1) AS km,
       z.name AS zone_name, z.operator, z.users, z.current,
       row_number() OVER (PARTITION BY u.code ORDER BY list_position(['in_area', 'municipality', 'nearby'], u.how),
                          round(u.share, 1) DESC NULLS FIRST, u.km NULLS FIRST,
                          z.current DESC, z.users DESC NULLS LAST, z.id) AS rank
FROM u JOIN postal_area p USING (code) JOIN zone_summary z ON z.id = u.zone;

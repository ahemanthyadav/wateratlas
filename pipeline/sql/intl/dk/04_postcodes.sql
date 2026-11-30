-- Postcode search: postnummer -> the municipality pages it leads to, best first.
--
-- Source: Klimadatastyrelsen's postnumre (DAWA /postnumre, CC BY 4.0), which lists for
-- each postnummer every municipality its area touches, plus a visual centre and a
-- bounding box. Order within a postnummer:
--   1. the municipality whose outline (GEUS kommunegraenser, land only) holds the visual
--      centre; postnummer areas include the sea, so for ~15% the centre is offshore and
--      no municipality holds it;
--   2. the others by the share of the postnummer's bounding box they cover (a rough
--      stand-in for land area: the postnummer outlines themselves are not available).
-- Christiansø (411) has no page and is dropped.

INSTALL spatial;
LOAD spatial;

CREATE TABLE postnummer AS
SELECT nr, navn AS name,
       ST_Point(visueltcenter[1], visueltcenter[2]) AS centre,
       ST_MakeEnvelope(bbox[1], bbox[2], bbox[3], bbox[4]) AS box,
       kommuner
FROM read_json('${postnumre}', format = 'array', sample_size = -1,
               columns = {nr: 'VARCHAR', navn: 'VARCHAR', bbox: 'DOUBLE[]', visueltcenter: 'DOUBLE[]',
                          kommuner: 'STRUCT(href VARCHAR, kode VARCHAR, navn VARCHAR)[]', "ændret": 'VARCHAR'});

-- GEUS serves each municipality as a single Polygon whose rings are its islands as well
-- as its holes (lakes, enclaves such as Frederiksberg inside København), in no set order.
-- Rebuild it: a ring inside an odd number of the municipality's other rings is a hole.
CREATE TABLE muni_shape AS
WITH src AS (
    SELECT kommunenr::INTEGER AS code, geom FROM ST_Read('${muni_shapes}')
), ring_line AS (
    SELECT code, ST_ExteriorRing(geom) AS line FROM src
    UNION ALL
    SELECT code, ST_InteriorRingN(geom, i::INTEGER) FROM src, range(1, ST_NInteriorRings(geom) + 1) AS t(i)
), ring AS (
    SELECT row_number() OVER () AS rid, code,
           ST_Buffer(ST_MakePolygon(line), 0) AS g  -- some rings self-touch
    FROM ring_line
), depth AS (
    SELECT a.code, a.g,
           (SELECT count(*) FROM ring b
             WHERE b.code = a.code AND b.rid <> a.rid AND ST_Area(b.g) > ST_Area(a.g) AND ST_Covers(b.g, a.g)) AS d
    FROM ring a WHERE NOT ST_IsEmpty(a.g)
)
SELECT code,
       CASE WHEN count(*) FILTER (d % 2 = 1) = 0 THEN ST_Union_Agg(g)
            ELSE ST_Difference(ST_Union_Agg(g) FILTER (d % 2 = 0), ST_Union_Agg(g) FILTER (d % 2 = 1)) END AS geom
FROM depth
GROUP BY code;

CREATE TABLE postcode_target AS
WITH pk AS (
    SELECT p.nr, p.name, p.centre, p.box, k.kode::INTEGER AS code, len(p.kommuner) AS n_listed
    FROM postnummer p, unnest(p.kommuner) AS t(k)
), scored AS (
    SELECT pk.nr, pk.name, pk.code, m.name AS muni_name, pk.n_listed,
           coalesce(ST_Contains(s.geom, pk.centre), false) AS at_centre,
           CASE WHEN pk.n_listed = 1 THEN 1.0
                ELSE coalesce(ST_Area(ST_Intersection(s.geom, pk.box)) / nullif(ST_Area(pk.box), 0), 0) END AS box_share
    FROM pk
    JOIN municipality m ON m.code = pk.code
    LEFT JOIN muni_shape s ON s.code = pk.code
)
SELECT nr, name, code, muni_name, at_centre, box_share,
       row_number() OVER (PARTITION BY nr ORDER BY at_centre DESC, box_share DESC, code) AS rank,
       count(*) OVER (PARTITION BY nr) AS n
FROM scored;

-- No geometry left in the database, so read-only readers need no spatial extension.
DROP TABLE muni_shape;
ALTER TABLE postnummer DROP COLUMN centre;
ALTER TABLE postnummer DROP COLUMN box;
ALTER TABLE postnummer DROP COLUMN kommuner;

-- Postcode search: forward sortation area (FSA, the first three characters of a
-- postal code) -> the municipalities it overlaps, best first.
--
-- fsa          Ontario's census FSAs (Statistics Canada, 2021 cartographic boundary
--              file), simplified to ~300 m like the municipal outlines.
-- fsa_muni     one row per FSA and municipality they share land with:
--                share       part of the FSA's area inside the municipality (0-1)
--                muni_share  part of the municipality's area inside the FSA
--                rank        1 = the municipality with the largest part of the FSA
--              Kept when share >= 2 % or muni_share >= 25 %, and always the largest;
--              smaller overlaps are slivers from simplified boundaries. Areas are in
--              square degrees, which is fine for ratios between shapes in the same place.
--              Parts of an FSA outside every municipality (unorganized territory,
--              First Nations reserves) count for no one, so shares can sum below 1.
-- Full postal codes are Canada Post's and are not used.

CREATE TABLE fsa AS
-- ST_MakeValid, not ST_Buffer(geom, 0): some simplified FSAs come back with a
-- reversed ring, which the buffer turns into an empty shape.
SELECT CFSAUID AS fsa, LANDAREA AS land_km2, ST_CollectionExtract(ST_MakeValid(geom), 3) AS geom
FROM ST_Read('${fsa}')
WHERE regexp_matches(CFSAUID, '^[KLMNP][0-9][A-Z]$$');

CREATE TABLE fsa_muni AS
WITH pairs AS (
    SELECT f.fsa, m.munid,
           ST_Area(ST_Intersection(f.geom, m.geom)) AS a,
           ST_Area(f.geom) AS fa, ST_Area(m.geom) AS ma
    FROM fsa f JOIN municipality m ON ST_Intersects(f.geom, m.geom)
), ranked AS (
    SELECT fsa, munid, a / nullif(fa, 0) AS share, a / nullif(ma, 0) AS muni_share,
           row_number() OVER (PARTITION BY fsa ORDER BY a DESC, munid) AS rank
    FROM pairs WHERE a > 0
)
SELECT * FROM ranked WHERE rank = 1 OR share >= 0.02 OR muni_share >= 0.25;

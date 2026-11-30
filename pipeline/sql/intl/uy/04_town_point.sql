-- town_point: one map point per town, from the Dirección Nacional de Catastro
-- localities layer (Licencia de Datos Abiertos – Uruguay). The layer is in
-- SIRGAS-ROU98 geographic coordinates, which match WGS84 at map scale.
-- A town's point is a point inside the outline of its Catastro locality (or,
-- for Ciudad del Plata, the centre of the union of its parts). Towns are
-- matched on department letter + name (town_ref.cad_dept, cad_names).

CREATE TABLE cad_locality AS
SELECT CODDEPTO AS cad_dept, LOCALIDAD AS cad_name, geom
FROM ST_Read('/vsizip/${localidades}/PaisLocalidades.shp');

CREATE TABLE town_point AS
WITH parts AS (
    SELECT t.id, ST_Union_Agg(c.geom) AS geom, count(*) AS n_parts, len(any_value(t.cad_names)) AS n_wanted
    FROM town t JOIN cad_locality c
      ON c.cad_dept = t.cad_dept AND list_contains(t.cad_names, c.cad_name)
    GROUP BY 1
)
SELECT id, n_parts, n_wanted,
       CASE WHEN n_parts = 1 THEN ST_PointOnSurface(geom) ELSE ST_Centroid(geom) END AS pt
FROM parts;

-- Postcode search: código postal -> municipality pages.
--
-- Source: CartoCiudad (IGN/CNIG, CC BY 4.0), fetched by es.py.
-- postcode_raw: one row per (postcode, municipality) pair in the INSPIRE
-- addresses WFS (ad:PostalDescriptor). CartoCiudad assigns a postcode to every
-- address point and lists each postcode once per municipality it occurs in;
-- the municipality id is 34 + community + province + the INE code, so the INE
-- code is its last 5 digits.
-- postcode_count: for postcodes listed in more than one municipality, the
-- number of CartoCiudad address points with that postcode in each (OGC API
-- "address", filtered by postcode and CartoCiudad's municipality name).
--
-- postcode: one row per (postcode, municipality with a page), ranked by share of
-- the postcode's address points, largest first; ties (and pairs with no count)
-- put the municipality in the postcode's own province (its first two digits)
-- first, then by INE code. `share` is null for single-municipality postcodes.
-- Postcode polygons (Correos) are view-only in CartoCiudad and are not used.

CREATE OR REPLACE TABLE postcode_raw AS
SELECT postcode, right(muni_id, 5) AS code, muni_id
FROM read_csv('${pairs}', header = true, all_varchar = true)
WHERE postcode IS NOT NULL AND muni_id IS NOT NULL;

CREATE OR REPLACE TABLE postcode_count AS
SELECT postcode, right(muni_id, 5) AS code, max(CAST(n AS INTEGER)) AS n
FROM read_csv('${counts}', header = true, all_varchar = true)
GROUP BY ALL;

CREATE OR REPLACE TABLE postcode AS
WITH p AS (
    SELECT DISTINCT r.postcode, r.code, m.name, m.prov_name
    FROM postcode_raw r JOIN muni_summary m USING (code)
),
c AS (
    SELECT p.*, c.n, count(*) OVER (PARTITION BY p.postcode) AS n_munis,
           sum(c.n) OVER (PARTITION BY p.postcode) AS n_total
    FROM p LEFT JOIN postcode_count c USING (postcode, code)
)
SELECT postcode, code, name, prov_name, n,
       CASE WHEN n_munis > 1 AND n_total > 0 THEN coalesce(n, 0) / n_total END AS share,
       row_number() OVER (PARTITION BY postcode
                          ORDER BY coalesce(n, 0) DESC, left(code, 2) = left(postcode, 2) DESC, code) AS rank
FROM c;

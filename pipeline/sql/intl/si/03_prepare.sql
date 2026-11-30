-- Slovenia: typed samples and results, the window, and one row per supply zone.
--
-- Window: the ${window_years} years ending at the latest sample date (data_through),
-- not at today's date. "Recent" (for indicator bacteria and NLZOH's own flags) is the
-- last 12 months of that window.
--
-- Sampling-point coordinates are "x=<northing>, y=<easting>" in the Slovenian grid
-- D96/TM (EPSG:3794; Slovenian surveying writes x for northing). They are transformed
-- to WGS84 only to place one point per zone; they are never published.

CREATE OR REPLACE TABLE meta_window AS
WITH d AS (SELECT max(date::DATE) AS data_through FROM sample_raw WHERE date::DATE <= DATE '${built}')
SELECT DATE '${built}' AS built, data_through,
       (data_through - INTERVAL (${window_years}) YEAR + INTERVAL 1 DAY)::DATE AS window_start,
       (data_through - INTERVAL 1 YEAR + INTERVAL 1 DAY)::DATE AS recent_start
FROM d;

CREATE OR REPLACE TABLE nuts AS
SELECT * FROM (VALUES
    ('SI031', 'Pomurska'), ('SI032', 'Podravska'), ('SI033', 'Koroška'), ('SI034', 'Savinjska'),
    ('SI035', 'Zasavska'), ('SI036', 'Posavska'), ('SI037', 'Jugovzhodna Slovenija'),
    ('SI038', 'Primorsko-notranjska'), ('SI041', 'Osrednjeslovenska'), ('SI042', 'Gorenjska'),
    ('SI043', 'Goriška'), ('SI044', 'Obalno-kraška')
) t(code, name);

-- NIJZ regional units (območne enote), by the region code in the files.
CREATE OR REPLACE TABLE nijz_unit AS
SELECT * FROM (VALUES
    ('CE', 'Celje'), ('KP', 'Koper'), ('KR', 'Kranj'), ('LJ', 'Ljubljana'), ('MB', 'Maribor'),
    ('MS', 'Murska Sobota'), ('NG', 'Nova Gorica'), ('NM', 'Novo mesto'), ('RK', 'Ravne na Koroškem')
) t(code, name);

-- The 2023 file lower-cases "Ž" inside upper-case names ("žUSEM" for "ŽUSEM").
CREATE OR REPLACE MACRO si_fix_case(s) AS
    CASE WHEN NOT regexp_matches(replace(s, 'ž', ''), '[a-zčšćđ]') THEN replace(s, 'ž', 'Ž') ELSE s END;

CREATE OR REPLACE TABLE sample AS
WITH s AS (
    SELECT sid, year::INTEGER AS year, verdict, date::DATE AS date, nullif(region, '') AS region,
           nullif(nuts, '') AS nuts, si_fix_case(nullif(operator, '')) AS operator, si_fix_case(nullif(system, '')) AS system,
           zone, si_fix_case(regexp_replace(nullif(zone_name, ''), '\s+', ' ', 'g')) AS zone_name,
           try_cast(users AS INTEGER) AS users,
           nullif(source, '') AS source, nullif(treatment, '') AS treatment,
           try_cast(regexp_extract(coords, 'x\s*=\s*([0-9.]+)', 1) AS DOUBLE) AS gk_n,
           try_cast(regexp_extract(coords, 'y\s*=\s*([0-9.]+)', 1) AS DOUBLE) AS gk_e
    FROM sample_raw WHERE zone <> ''
), g AS (
    SELECT s.*, CASE WHEN gk_e BETWEEN 350000 AND 650000 AND gk_n BETWEEN 0 AND 220000
                     THEN ST_Transform(ST_Point(gk_e, gk_n), 'EPSG:3794', 'EPSG:4326', always_xy := true) END AS pt
    FROM s
)
SELECT sid, year, verdict, date, region, nuts, operator, system, zone, zone_name, users, source, treatment,
       ST_X(pt) AS lon, ST_Y(pt) AS lat,
       date >= w.window_start AS in_window, date >= w.recent_start AS recent
FROM g, meta_window w;

CREATE OR REPLACE TABLE result AS
WITH r AS (
    SELECT r.sid, r.param, r.raw,
           CASE WHEN r.raw LIKE '<%' THEN '<' WHEN r.raw LIKE '>%' THEN '>' ELSE '' END AS qual,
           try_cast(replace(ltrim(r.raw, '<>= '), ',', '.') AS DOUBLE) AS v
    FROM result_raw r
), t AS (
    SELECT r.sid, s.zone, s.date, s.in_window, s.recent, s.verdict, r.param, p.key, p.en, p.unit, p.lim, p.lim_lo,
           p.lim_text, p.cls, p.card, p.prio, r.qual,
           CASE WHEN r.v = 0 THEN 0.0 ELSE round(r.v, greatest(0, 4 - floor(log10(abs(r.v))))::INTEGER) END AS value,
           -- A limit applies to this result: it has one, and it was in force on the sample date.
           p.lim IS NOT NULL AND (p.valid_from IS NULL OR s.date >= p.valid_from) AS limited
    FROM r JOIN sample s USING (sid)
    LEFT JOIN param p ON p.norm = si_norm(r.param)
)
, o AS (
    SELECT *,
           limited AND value IS NOT NULL AND (
               (qual = '' AND value > lim) OR (qual = '>' AND value >= lim)
               OR (lim_lo IS NOT NULL AND qual IN ('', '<') AND value < lim_lo)) AS over
    FROM t
)
-- accepted: over a health-based limit, yet NLZOH marked the whole sample compliant
-- (Skladen). This happens for metolachlor ESA in some zones, probably under an official
-- exemption (odstopanje, Article 16) that the files do not record. NLZOH's verdict
-- is not overruled: such a result never makes a zone "act" on its own.
SELECT *, over AND cls = 'health' AND verdict = 'Skladen' AS accepted
FROM o;

-- Latest result per zone and parameter in the window (ties: the highest value), and
-- "open" = a health-based limit exceeded on that latest result (and not accepted).
ALTER TABLE result ADD COLUMN open BOOLEAN DEFAULT false;
UPDATE result SET open = true
FROM (SELECT sid, key FROM (
        SELECT sid, key, over, accepted, cls,
               row_number() OVER (PARTITION BY zone, key ORDER BY date DESC, over DESC, value DESC, sid DESC) AS rn
        FROM result WHERE in_window AND limited)
      WHERE rn = 1 AND over AND NOT accepted AND cls = 'health') l
WHERE result.sid = l.sid AND result.key = l.key AND result.over;

ALTER TABLE sample ADD COLUMN n_over INTEGER DEFAULT 0;
UPDATE sample SET n_over = o.n
FROM (SELECT sid, count(*) AS n FROM result WHERE over GROUP BY 1) o
WHERE sample.sid = o.sid;

-- One row per zone: the newest sample's description.
CREATE OR REPLACE TABLE zone AS
SELECT zone AS id,
       arg_max(zone_name, (date, sid)) AS name,
       arg_max(operator, (date, sid)) AS operator,
       arg_max(system, (date, sid)) AS system,
       arg_max(users, (date, sid)) FILTER (users IS NOT NULL) AS users,
       arg_max(region, (date, sid)) FILTER (region IS NOT NULL) AS region,
       arg_max(nuts, (date, sid)) FILTER (nuts IS NOT NULL) AS nuts,
       arg_max(source, (date, sid)) FILTER (source IS NOT NULL) AS source,
       arg_max(treatment, (date, sid)) FILTER (treatment IS NOT NULL) AS treatment,
       -- Map point: the centroid of the sampling points, in the window when it has any.
       coalesce(avg(lon) FILTER (in_window), avg(lon)) AS lon,
       coalesce(avg(lat) FILTER (in_window), avg(lat)) AS lat,
       count(*) FILTER (in_window) AS n_samples,
       count(*) AS n_samples_all,
       min(date) FILTER (in_window) AS first_sample,
       max(date) AS last_sample,
       min(year) AS first_year
FROM sample GROUP BY zone;

CREATE OR REPLACE TABLE zone_year AS
SELECT zone, year, count(*) AS n, count(*) FILTER (verdict = 'Neskladen') AS n_nesk
FROM sample GROUP BY ALL;

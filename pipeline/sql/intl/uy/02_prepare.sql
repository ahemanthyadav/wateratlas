-- Reference tables: the six parameters with their legal limits, the towns, and
-- the time window. Then `over` on every result.
--
-- LIMITS. OSE's file has no limit column. Uruguay's drinking-water standard is
-- the Reglamento Bromatológico Nacional (Decreto 315/994), chapter 25, as
-- replaced by Decreto 375/011 (3 November 2011), which adopts Norma UNIT
-- 833:2008 (reimpresión corregida julio 2010), numerals 3.2 to 6, as its annex.
-- Values below are copied from that annex (as published by URSEA) and the
-- decree text (IMPO):
--   UNIT 833 Tabla 1  Coliformes totales            VMP "Ausencia en 100 ml"
--   UNIT 833 Tabla 1  Coliformes fecales (termotolerantes) o Escherichia coli
--                                                   VMP "Ausencia en 100 ml"
--   UNIT 833 Tabla 3  Color verdadero               VMP 15 (escala Pt-Co)
--   UNIT 833 Tabla 3  Olor                          "Característico" – "Ausencia de olor extraño"
--   UNIT 833 Tabla 3  pH                            6,5 – 8,5
--   UNIT 833 Tabla 3  Turbidez                      1,0 NTU, "a la salida del tratamiento"
--                                                   for water supplied through a network
--   Decreto 375/011 numeral 25.1.5  Turbidez        "será de 3,0 NTU" for water
--                                                   distributed by networks.
-- The file does not say where a sample was taken, so turbidity is compared with
-- the 3.0 NTU limit for distributed water; the 1.0 NTU plant-outlet value is
-- shown alongside it.
--
-- health = TRUE only for E. coli, which OSE describes as "bacteria indicadora
-- de contaminación". Total coliforms are a legal limit too, but OSE describes
-- them as indicators "de la eficacia de la potabilización y del estado
-- sanitario de las instalaciones de distribución" (observatorio, calidad de
-- agua). The other four describe how the water looks and smells.

CREATE TABLE param AS
SELECT * FROM (VALUES
  ('ecoli',     1, 'E. coli',                 'Escherichia coli',   'bacteria',   TRUE,  NULL::DOUBLE, NULL::DOUBLE, '',      'absent in 100 mL',            'Ausencia en 100 ml',  'UNIT 833:2008, Table 1 (Decreto 375/011)'),
  ('coliforms', 2, 'Total coliform bacteria', 'Coliformes totales', 'bacteria',   FALSE, NULL, NULL,                 '',      'absent in 100 mL',            'Ausencia en 100 ml',  'UNIT 833:2008, Table 1 (Decreto 375/011)'),
  ('turbidity', 3, 'Turbidity',               'Turbidez',           'appearance', FALSE, NULL, 3.0,                  'NTU',   '3.0 NTU or less in the network (1.0 NTU leaving the treatment plant)', '3,0 NTU (red); 1,0 NTU (salida del tratamiento)', 'Decreto 375/011, numeral 25.1.5; UNIT 833:2008, Table 3'),
  ('ph',        4, 'pH',                      'pH',                 'appearance', FALSE, 6.5, 8.5,                   '',      'between 6.5 and 8.5',         '6,5 – 8,5',           'UNIT 833:2008, Table 3 (Decreto 375/011)'),
  ('colour',    5, 'Colour',                  'Color verdadero',    'appearance', FALSE, NULL, 15.0,                 'Pt-Co', '15 Pt-Co units or less',      '15 (escala Pt-Co)',   'UNIT 833:2008, Table 3 (Decreto 375/011)'),
  ('odour',     6, 'Odour',                   'Olor',               'appearance', FALSE, NULL, NULL,                 '',      'characteristic (no foreign odour)', 'Característico',  'UNIT 833:2008, Table 3 (Decreto 375/011)')
) t(param, ord, label, label_es, grp, health, lim_lo, lim_hi, unit, lim, lim_es, lim_source);

-- Towns as OSE names them, with the department spelled properly and a display
-- name (accents restored; "Sistema X" is OSE's name for the X supply system).
-- cad = the Catastro locality names (department letter + name) whose outline
-- gives the town's map point; Ciudad del Plata is several Catastro localities.
CREATE TABLE town_ref AS
SELECT * FROM (VALUES
  ('Artigas', 'Artigas', 'Artigas', 'Artigas', 'G', ['ARTIGAS']),
  ('Artigas', 'Bella Union', 'Artigas', 'Bella Unión', 'G', ['BELLA UNION']),
  ('Canelones', 'Atlántida - Laguna del Cisne', 'Canelones', 'Atlántida', 'A', ['ATLANTIDA']),
  ('Canelones', 'Barros Blancos', 'Canelones', 'Barros Blancos', 'A', ['BARROS BLANCOS']),
  ('Canelones', 'Canelones', 'Canelones', 'Canelones', 'A', ['CANELONES']),
  ('Canelones', 'Ciudad de la Costa', 'Canelones', 'Ciudad de la Costa', 'A', ['CIUDAD DE LA COSTA']),
  ('Canelones', 'La Paz', 'Canelones', 'La Paz', 'A', ['LA PAZ']),
  ('Canelones', 'Las Piedras', 'Canelones', 'Las Piedras', 'A', ['LAS PIEDRAS']),
  ('Canelones', 'Pando', 'Canelones', 'Pando', 'A', ['PANDO']),
  ('Canelones', 'Progreso', 'Canelones', 'Progreso', 'A', ['PROGRESO']),
  ('Canelones', 'Santa Lucia-Colonia Etchepare', 'Canelones', 'Santa Lucía', 'A', ['SANTA LUCIA']),
  ('Cerro Largo', 'Melo', 'Cerro Largo', 'Melo', 'E', ['MELO']),
  ('Cerro Largo', 'Río Branco', 'Cerro Largo', 'Río Branco', 'E', ['RIO BRANCO']),
  ('Colonia', 'Colonia', 'Colonia', 'Colonia del Sacramento', 'L', ['COLONIA']),
  ('Colonia', 'Rosario', 'Colonia', 'Rosario', 'L', ['ROSARIO']),
  ('Colonia', 'Sistema Carmelo', 'Colonia', 'Carmelo', 'L', ['CARMELO']),
  ('Colonia', 'Sistema Juan Lacaze', 'Colonia', 'Juan Lacaze', 'L', ['JUAN LACAZE']),
  ('Colonia', 'Sistema Nueva Helvecia', 'Colonia', 'Nueva Helvecia', 'L', ['NUEVA HELVECIA']),
  ('Durazno', 'Durazno', 'Durazno', 'Durazno', 'Q', ['DURAZNO']),
  ('Flores', 'Trinidad', 'Flores', 'Trinidad', 'N', ['TRINIDAD']),
  ('Florida', 'Florida', 'Florida', 'Florida', 'O', ['FLORIDA']),
  ('Lavalleja', 'Minas', 'Lavalleja', 'Minas', 'P', ['MINAS']),
  ('Maldonado', 'Maldonado', 'Maldonado', 'Maldonado', 'B', ['MALDONADO']),
  ('Maldonado', 'Piriapolis', 'Maldonado', 'Piriápolis', 'B', ['PIRIAPOLIS']),
  ('Maldonado', 'Punta del Este', 'Maldonado', 'Punta del Este', 'B', ['PUNTA DEL ESTE']),
  ('Maldonado', 'San Carlos', 'Maldonado', 'San Carlos', 'B', ['SAN CARLOS']),
  ('Montevideo', 'Montevideo', 'Montevideo', 'Montevideo', 'V', ['MONTEVIDEO']),
  ('Paysandú', 'Paysandú', 'Paysandú', 'Paysandú', 'I', ['PAYSANDU']),
  ('Rivera', 'Rivera', 'Rivera', 'Rivera', 'F', ['RIVERA']),
  ('Rocha', 'Rocha', 'Rocha', 'Rocha', 'C', ['ROCHA']),
  ('Río Negro', 'Fray Bentos', 'Río Negro', 'Fray Bentos', 'J', ['FRAY BENTOS']),
  ('Río Negro', 'Young', 'Río Negro', 'Young', 'J', ['YOUNG']),
  ('Salto', 'Salto', 'Salto', 'Salto', 'H', ['SALTO']),
  ('San Jose', 'Ciudad del Plata', 'San José', 'Ciudad del Plata', 'M', ['PLAYA PASCUAL', 'AUTODROMO', 'DELTA DEL TIGRE', 'SAFICI', 'PARQUE POSTEL']),
  ('San Jose', 'Libertad', 'San José', 'Libertad', 'M', ['LIBERTAD']),
  ('San Jose', 'San Jose', 'San José', 'San José de Mayo', 'M', ['SAN JOSE']),
  ('Soriano', 'Dolores', 'Soriano', 'Dolores', 'K', ['DOLORES']),
  ('Soriano', 'Mercedes', 'Soriano', 'Mercedes', 'K', ['MERCEDES']),
  ('Tacuarembó', 'Paso de los Toros', 'Tacuarembó', 'Paso de los Toros', 'R', ['PASO DE LOS TOROS']),
  ('Tacuarembó', 'Tacuarembó', 'Tacuarembó', 'Tacuarembó', 'R', ['TACUAREMBO']),
  ('Treinta y Tres', 'Treinta y Tres', 'Treinta y Tres', 'Treinta y Tres', 'D', ['TREINTA Y TRES'])
) t(dept_ose, loc_ose, dept, name, cad_dept, cad_names);

-- One row per town in the file. id = URL slug of the display name.
CREATE TABLE town AS
SELECT DISTINCT r.dept_ose, r.loc_ose,
       coalesce(t.name, r.loc_ose) AS name,
       coalesce(t.dept, r.dept_ose) AS dept,
       regexp_replace(lower(strip_accents(coalesce(t.name, r.loc_ose))), '[^a-z0-9]+', '-', 'g') AS id,
       t.cad_dept, t.cad_names
FROM result r LEFT JOIN town_ref t USING (dept_ose, loc_ose);

-- The window: the latest 12 quarters in the file; "recent" = the latest 4.
CREATE TABLE meta_window AS
SELECT max(qi) AS last_qi, max(qi) - 11 AS window_qi, max(qi) - 3 AS recent_qi,
       min(qi) AS first_qi, current_date AS built
FROM result;

CREATE MACRO qlabel(qi) AS (qi // 4)::VARCHAR || ' Q' || (qi % 4 + 1)::VARCHAR;

ALTER TABLE result ADD COLUMN over BOOLEAN;
UPDATE result SET over = CASE
    WHEN implausible THEN NULL
    WHEN param IN ('ecoli', 'coliforms') THEN value = 'Presencia'
    WHEN param = 'odour' THEN value = 'No Característico'
    WHEN param = 'ph' THEN value_num < 6.5 OR value_num > 8.5
    -- "<x" is below the reporting limit; ">5" (colour) says nothing about 15.
    WHEN param = 'turbidity' THEN NOT below AND NOT above_sign AND value_num > 3.0
    WHEN param = 'colour' THEN NOT below AND NOT above_sign AND value_num > 15.0
  END;

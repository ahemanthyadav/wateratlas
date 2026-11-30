# Uruguay

Report per town (*localidad*), grouped by department, from the laboratory results that OSE
(*Obras Sanitarias del Estado*, the state water company that supplies nearly the whole
country) publishes as open data. **Bacteria and appearance only:** six parameters (E. coli,
total coliforms, turbidity, pH, true colour, odour). No chemicals, no lead, no PFAS; every page
says so. Rules shared by all countries are in `docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.uy [--refresh] [fetch|build|check|export ...]`
(default: all four steps, ~2 s after the download). Site: `/uy`, `/uy/town/[id]`. Dev port 5200.

## Sources and licences

| Source | Publisher | Used for | Licence |
|---|---|---|---|
| [Calidad de agua](https://catalogodatos.gub.uy/dataset/calidad-de-agua) ([CKAN on datos.ose.com.uy](https://datos.ose.com.uy/api/3/action/package_show?id=calidad-de-agua)) — `Bacteriología desde 2017-Trimestre 1 a 2025-Trimestre 4` (31 MB) and `Fisicoquímico …` (96 MB) CSVs, plus the metadata CSV | OSE | every result | Licencia de Datos Abiertos – Uruguay |
| [Shapes del parcelario rural y urbano](https://catalogodatos.gub.uy/dataset/direccion-nacional-de-catastro-shapes-del-parcelario-rural-y-urbano) — `Total País - Localidades` (`paislocalidades_shp.zip`, 0.4 MB) | Dirección Nacional de Catastro (MEF) | one map point per town (map only) | Licencia de Datos Abiertos – Uruguay |

**The licence** ([PDF, AGESIC, "Versión 0.1"](https://www.gub.uy/agencia-gobierno-electronico-sociedad-informacion-conocimiento/sites/agencia-gobierno-electronico-sociedad-informacion-conocimiento/files/documentos/publicaciones/licencia_de_datos_abiertos_0.pdf),
read 2026-11-28; CKAN `license_id` `dag-uy`, `isopen: true`). Full text:

> **Autorización.** Los datos abiertos y los metadatos abiertos proporcionados, para uso
> comercial y no comercial podrán ser:
> - enajenados, reproducidos, distribuidos, publicados, traducidos, adaptados, transformados,
>   comunicados o puestos a disposición del público mediante cualquier forma o procedimiento;
> - fusionados con datos propios y de terceros, pudiendo combinarse para formar conjuntos de
>   datos nuevos e independientes;
> - integrados en los procesos de negocio, productos y aplicaciones internas y externas en las
>   redes electrónicas públicas y privadas.
>
> **Nota de Origen.** A los efectos de utilizar los datos abiertos y metadatos abiertos en los
> términos referidos en el artículo anterior se deberá en todos los casos citar la siguiente
> información:
> - el nombre del proveedor,
> - la referencia a la "Licencia de Datos Abiertos – Uruguay".
> - la referencia al conjunto de datos que está siendo utilizado.
>
> Los cambios, las ediciones, los nuevos diseños o modificaciones deben ser mencionados en la
> nota de origen.

It is an attribution licence with one extra duty: the attribution must mention changes. So
every attribution string in `meta.json.sources` names the provider, the licence, the dataset
and says what Water Atlas did (grouped by town and quarter, compared with UNIT 833 limits;
Catastro outlines reduced to points). It is compatible with publishing our derived files under
CC BY 4.0 as long as that attribution travels with them. No share-alike, no non-commercial
clause.

**Not used:** OSE's own "Regiones, departamentos y localidades" list (no coordinates), OSE's
GIS layers of networks (not needed), INE census locality layers (Catastro's layer is the
same licence and already in the national catalogue).

## The limits (no limit column in the file)

Uruguay's standard is the *Reglamento Bromatológico Nacional* (Decreto 315/994), chapter 25,
numerals 25.1.1–25.1.6 as replaced by [Decreto 375/011](https://www.impo.com.uy/bases/decretos-reglamento/375-2011/1)
(3 Nov 2011), which adopts Norma UNIT 833:2008 (corrected reprint July 2010), numerals 3.2–6,
as its annex ([annex as published by URSEA](https://www.ursea.gub.uy/web/mnormativo2.nsf/2B6B0DFB7980B41283257A8500649386/$file/Dec%20375-011.pdf?OpenElement)).
Both read 2026-11-28. Values, quoted:

| Parameter | VMP as written | Where |
|---|---|---|
| Coliformes totales | Ausencia en 100 ml | UNIT 833 Tabla 1 |
| Coliformes fecales (termotolerantes) o *Escherichia coli* | Ausencia en 100 ml | UNIT 833 Tabla 1 |
| Color verdadero | 15 (escala Pt-Co) | UNIT 833 Tabla 3 |
| Olor | Característico — "Ausencia de olor extraño" | UNIT 833 Tabla 3 |
| pH | 6,5 – 8,5 | UNIT 833 Tabla 3 |
| Turbidez | 1,0 NTU — "En el caso de agua potable suministrada por un sistema de distribución, el VMP establecido en la tabla es a la salida del tratamiento" | UNIT 833 Tabla 3 |
| Turbidez | "El valor máximo permitido (VMP) del parámetro Turbidez que deberá cumplir el agua potable distribuida por redes destinada total o parcialmente a terceros será de 3,0 NTU" | Decreto 375/011, 25.1.5 |

OSE's file does not say where a sample was taken, so turbidity is compared with **3.0 NTU**
and the pages show the 1.0 NTU plant-outlet value alongside. The limits are coded in
`pipeline/sql/intl/uy/02_prepare.sql` (`param` table) and shown on `/uy` and on every card.

## Files and window

- `data/raw/intl/uy/`: `bacteriologia.csv`, `fisicoquimico.csv`, `metadatos.csv`,
  `localidades_shp.zip` (123 MB in all), dated hard-link snapshots under
  `data/snapshots/intl-uy/<Last-Modified date>/`. The fetch step re-downloads a CSV when its
  CKAN URL changes (the file name carries the last quarter).
- `data/intl/uy.duckdb` (11 MB).
- **Time:** results have a year and quarter, no date. `qi = year × 4 + quarter − 1`.
  Window = the latest 12 quarters in the file; recent = the latest 4. In the 2026-11-28 build:
  file 2017 Q1 – 2025 Q4, window 2023 Q1 – 2025 Q4, recent 2025 Q1 – Q4. `meta.json` carries
  both quarter labels (`quarter_last`, …) and dates (`data_through` 2025-12-31,
  `window_start` 2023-01-01).

## Tables (`data/intl/uy.duckdb`)

| Table | One row per | Notes |
|---|---|---|
| `result` | sample × parameter (684,646) | `qi`, `param`, `value` (as published), `value_num`, `below` ("<x"), `above_sign` (">x"), `implausible`, `over` |
| `param` | parameter (6) | labels, `grp` bacteria/appearance, `health` (E. coli only), limits as text and numbers, `lim_source` |
| `town_ref` | town (41) | OSE name → proper name and department, Catastro department letter and locality names |
| `town` | town in the file | `id` = slug of the display name |
| `meta_window`, `meta_counts` | build | window quarters; totals |
| `town_param` | (town, parameter) | counts in window / recent / file's last quarter / the town's own last quarter; max, min, median there |
| `town_summary` | town | **status** (header of `03_town_summary.sql` is the definition) |
| `town_card` | (town, parameter) | `town_param` + labels and card `state` |
| `town_quarter` | (town, quarter), all quarters | results and results outside the limit per parameter |
| `cad_locality`, `town_point` | Catastro locality / town | map point |

## The bottom line (exact rule)

Defined in `pipeline/sql/intl/uy/03_town_summary.sql`, worded in `meta.status_rule`:

- **unknown** — no E. coli result for the town in the recent 4 quarters.
- **act** — E. coli "Presencia" in ≥ 1 sample of the latest quarter in the file. The file
  has no dates inside a quarter, so "not followed by a passing sample" cannot be tested more
  finely; the quarter is the step.
- **watch** — otherwise, E. coli in an earlier quarter of the 12-quarter window, or total
  coliforms "Presencia" in any sample of the recent 4 quarters.
- **ok** — E. coli tested in the recent 4 quarters and none of the above.

Turbidity, pH, colour and odour never set the level (each has occasional readings outside the
range in most large towns; they are shown on cards, marked "does not change the bottom line").
Total coliforms are a legal limit in UNIT 833 but count only as *watch*: OSE itself describes
them as indicators "de la eficacia de la potabilización y del estado sanitario de las
instalaciones de distribución", and E. coli as "bacteria indicadora de contaminación"
([OSE observatorio](https://www.ose.com.uy/observatorio/calidad-de-agua)). This mirrors France
(coliforms = indicator, 12 months).

Distribution (2026-11-28 build, 41 towns): act 4 (Florida, Nueva Helvecia, Salto,
Tacuarembó), watch 25, ok 8, unknown 4 (Maldonado, Piriápolis, Punta del Este, San Carlos).

## Map

`map.geojson`, 41 points, 8 KB, per the second-wave contract (`id`, `name`, `status`,
`href` = `/uy/town/<id>`, `sub` = department). Each point is `ST_PointOnSurface` of the town's
Catastro locality outline (SIRGAS-ROU98 geographic, treated as WGS84); Ciudad del Plata is the
centroid of the union of Playa Pascual, Autódromo, Delta del Tigre, Safici and Parque Postel.
Atlántida stands for OSE's "Atlántida - Laguna del Cisne" and Santa Lucía for "Santa
Lucia-Colonia Etchepare". The point marks the town, not a supply area: OSE publishes no
supply-area outlines.

## Data quality

- **Coverage:** only towns of ≥ 10,000 people (OSE's own filter): 41 towns in 19 departments.
  Smaller towns and rural supplies are absent; the search says so.
- **No bacteria for Maldonado:** Maldonado, Piriápolis and San Carlos have no E. coli or
  coliform rows at all; Punta del Este has 4 (2023 Q4). Their appearance results come from
  "UGD - Usina Laguna Sauce". They are *unknown*, never *ok*. Ask OSE why (owner action).
- **One result per sample and parameter**, the "valor más desfavorable" when a sample was
  analysed more than once (OSE's description); checked: no duplicates.
- **No sampling point and no date.** Sample IDs are pseudonymised and stay within one town and
  quarter (checked).
- **Mixed decimal separators** ("0,2" and "0.2") — both parsed.
- **Implausible values** (8 of 684,646, left out of every count, `implausible`): pH 251, 1.6,
  1.8, 2.0; turbidity "017", "02" (decimal point lost).
- **Below reporting limit** ("<5", "<0,2") is never over a limit; colour ">5" says nothing
  about 15 and is not counted as over. Two bacteria results read "<1" (treated as absent).
- **Operator's own data.** These are OSE's laboratory results, not the regulator's
  (URSEA/MSP) surveillance.
- **Annual updates.** The file of 2026-06-29 ends at 2025 Q4; the check allows up to 24 months
  between the last quarter and the build.

## Refresh

1. `uv run python -m pipeline.intl.uy` (re-downloads only when OSE's CKAN URL changes;
   `--refresh` forces all).
2. If OSE adds towns, add them to `town_ref` in `02_prepare.sql` (the check "every town has a
   proper name and department" fails until you do) with their Catastro department letter and
   locality names.
3. Re-check the limits (Decreto 375/011 and any new decree; URSEA's home page listed a public
   consultation on a "Reglamento de Calidad del…" in Nov 2026; see below) and the licence PDF.

## Open questions / owner actions

- **Licence:** attribution-style, read in full; no letter needed. Keep the "changes" note in
  every attribution.
- **Maldonado bacteria:** ask OSE (datosabiertos@ose.com.uy) whether Laguna Sauce's
  bacteriology can be added to the open file.
- **Narrow bottom line accepted?** The report recommended accepting a bottom line based on
  bacteria only; that is what is built. Owner to confirm.
- **Possible new regulation:** URSEA's home page (2026-11-28) headlines "Ursea abre Consulta
  Pública sobre el Reglamento de Calidad del…" (title cut off; not read, may be about service
  quality rather than water quality). Check it; if a new rule replaces Decreto 375/011's
  limits, update `param`.


## Owner decision (2026-11-28)

A bottom line based on bacteria only is accepted; every page states that only bacteria and appearance are covered.

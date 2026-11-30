# Spain (`es`)

A report per **distribution network** (*red de distribución*) and per **municipality**
(INE code), from every analysis result in the Ministry of Health's SINAC citizen files.
Built 2026-11-28 from the 2023 and 2024 data years. Not published (nothing is).

- Pipeline: `pipeline/intl/es.py` (fetch → build → check → export), SQL in
  `pipeline/sql/intl/es/`, Access reader `pipeline/intl/es_access.py`.
- Database: `data/intl/es.duckdb`. Raw: `data/raw/intl/es/` (ZIPs, CSV dumps of the Access
  tables, IGN pages in `ign/`). Snapshots: `data/snapshots/intl-es/<Last-Modified date>/`.
- Published: `site/static/v1/intl/es/` — `meta.json`, `search.json`, `prerender.json`
  (1,401 paths), `red/<id>.json` (17,285), `municipio/<code>.json` (8,212), `map.pmtiles`, `postcodes.json`.
- Site: `/es`, `/es/municipio/[code]`, `/es/red/[id]`; code in `site/src/lib/intl/es.ts`
  and `site/src/lib/intl/es/`.

## Sources

| Source | Publisher | What | Licence |
|---|---|---|---|
| [SINAC – Información al ciudadano](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/publicaciones/home.htm), `INFORMACION_CIUDADANO_<year>.zip` | Ministerio de Sanidad | Every analysis result reported to SINAC, per network | Ministry legal notice (below) |
| [Unidades administrativas](https://www.ign.es/wfs-inspire/unidades-administrativas) (INSPIRE WFS, `au:AdministrativeUnit`) | Instituto Geográfico Nacional | Municipality outlines and INE codes (map only; also used to code municipalities) | CC BY 4.0 ("CC BY 4.0 ign.es" in the service's AccessConstraints) |
| [CartoCiudad](https://www.cartociudad.es/web/portal/directorio-de-servicios/descarga) (addresses WFS `ad:PostalDescriptor` + OGC API `address` counts) | IGN / CNIG | Postcode → municipality pairs and address shares (postcode search only) | CC BY 4.0 ("CC BY 4.0 scne.es" in the WFS AccessConstraints) |
| [Real Decreto 3/2023](https://www.boe.es/buscar/act.php?id=BOE-A-2023-628) | BOE | The limits (typed into `03_results.sql`) | Official journal |

Files used (HTTP `Last-Modified`): 2024 data, 221,326,403 bytes, **21 January 2026**
(`datos red 2024 indicadores.accdb` + `datos red 2024 sin indicadores.accdb`); 2023 data,
95,187,842 bytes, **10 January 2025** (`INFORMACIÓN_CIUDADANO_2023.accdb`). No 2025 file
existed on 2026-11-28; by the 2024 timing it should appear around January 2027.

### Licence, exact wording

[Aviso legal, Ministerio de Sanidad](https://www.sanidad.gob.es/avisoLegal/home.htm)
(read 2026-11-28), section "Derechos de Propiedad Intelectual y de Propiedad Industrial":

> La información disponible en este sitio web, salvo indicación expresa en contrario, es
> susceptible de reutilización; quedando autorizada su reproducción total o parcial,
> modificación, distribución y comunicación, para usos comerciales y no comerciales, con
> sujeción a las siguientes condiciones:
>
> - Queda prohibida en cualquier circunstancia la desnaturalización del contenido de la información.
> - El usuario queda obligado a citar la fuente de los documentos objeto de la reutilización.
>
> El usuario queda obligado a mencionar la fecha de la última actualización de los
> documentos objeto de la reutilización.

So: reuse, modification and redistribution allowed for any purpose, on condition of (1) not
distorting the content, (2) citing the source, (3) stating the date of the last update.
`meta.json` carries both: attribution "Fuente: Ministerio de Sanidad – SINAC, Información al
ciudadano 2023 (última actualización 2025-01-10); 2024 (última actualización 2026-01-21)"
and `sources[0].updated`. Every page footer repeats the source and the update date. No
separate open-data licence is attached to the ZIPs; the notice is the site-wide one.
Derived files could be offered under CC BY 4.0 with that attribution, but the "no
desnaturalización" clause argues for keeping the published wording close to the source
(test results, not verdicts), which the pages do.

IGN: CC BY 4.0, attribution "© Instituto Geográfico Nacional" / "CC BY 4.0 ign.es".

## Reading the Access files

`mdbtools` is not installed (no sudo). The files are read with the pure-Python
[access-parser](https://pypi.org/project/access-parser/) 0.0.6 through
`uv run --with access-parser python -m pipeline.intl.es_access <in.accdb> <out.csv.gz>`
(not a project dependency). It parses a table into memory, so `es_access.py` feeds it 2,000
data pages at a time and streams rows out; a slice whose columns come back with unequal
lengths is re-read page by page and only the bad page is dropped (0 rows dropped in all
three files). About 2 minutes per file. Rows: 2024 indicators 2,189,359; 2024 others
2,459,103; 2023 3,026,597.

## What the files contain

One table per file, one row per analysis result, 13 columns: Comunidad Autónoma,
Provincia, Municipio, Red Distribución, Organismo gestor, Punto Muestreo, Fecha toma de
muestra, Laboratorio, Clase de boletín, Tipo de análisis, Denominación del parámetro, Valor
cuantificado, Unidad de medida.

**There is no fitness verdict.** Neither *apta / no apta* nor any per-sample or per-result
compliance flag is in the files, nor the legal value of each parameter, nor a "<"
qualifier, nor any code (INE, network or sample id). The verdict exists in law (RD 3/2023
art. 6) and on the SINAC citizen site's bulletins, but not in the open download. Water
Atlas applies the limits itself.

## Tables (`data/intl/es.duckdb`)

| Table | Grain | Notes |
|---|---|---|
| `ign_unit` | IGN administrative unit | code, level, names, simplified outline (0.002°) |
| `muni_ref`, `prov_ref` | municipality / province | INE code = last 5 digits of IGN `nationalCode` |
| `province`, `muni_match` | SINAC name → INE code | see "Place matching" |
| `network` | network | key (province code, network name); `id` = INE code + `-` + md5(prov\|name)[:6] |
| `network_muni` | network × municipality | 9 networks name two municipalities |
| `sample` | sample | (network, point, date-time, bulletin class, analysis type, laboratory) |
| `param` | parameter | limits from RD 3/2023 (see `03_results.sql` header) |
| `result` | result | with `compared` = has a limit and the expected unit |
| `failure`, `open_failure` | failing result | `fail` = limit / cond / watchlist / unfit / micro / indicator |
| `network_card` | network × group | lead, pfas, nitrate, arsenic, bacteria, pesticides, byproducts, other |
| `network_summary` | network | **status** (definition in `04_network_summary.sql`) |
| `muni_summary` | municipality | worst status of its current networks; every IGN municipality |
| `meta_window` | — | window, data_through, vintage |

## The bottom line (exact rule)

Defined in the header of `pipeline/sql/intl/es/04_network_summary.sql`; window = all
results in 2023 and 2024; "recent" = 2024.

- **act**: for at least one health-based parameter (RD 3/2023 annex I parts A and B), a
  result on the network's latest test date for that parameter is above its limit (above
  the higher alternative value where there is one).
- **watch**: otherwise, any of: a health-based failure later followed by a pass; boron or
  selenium between the general limit and the higher value allowed only in some areas; a
  watch-list substance (annex IV) over its reference value; in 2024 an indicator over the
  *valor de no aptitud* (notes to annex I table 3); in 2024 coliform bacteria or somatic
  coliphages present.
- **ok**: at least one health-based result in the window and none of the above.
- **unknown**: no health-based result in the window.

Not counted: other indicators over their parametric value (art. 6.2: not unfit), and
chlorate/chlorite between 0.25 and 0.70 mg/L (note 3: 0.70 applies with chlorine dioxide
or hypochlorite, i.e. nearly everywhere). Both are listed on the pages.

Limits as in force in 2023–2024: lead 10 µg/L (5 from 2030), chromium 50 µg/L (25 from
2030), PFOA/PFOS/PFNA/PFHxS 0.07 µg/L each (until 2 January 2026; then the sum of 20 PFAS,
0.10 µg/L), nitrite 0.50 mg/L (network value), individual pesticides 0.10 µg/L or 0.03 µg/L
when marked `NA_` (not authorised, note 9), metabolites (`MET:`) 0.10 µg/L.

Distribution (networks sampled in 2024, 16,906): act 867 (5.1%), watch 3,041 (18.0%),
ok 12,532 (74.1%), unknown 466 (2.8%). Leading "act" parameters: chlorate (249 networks,
over 0.70 mg/L), nitrate 188, enterococci 132, E. coli 120, haloacetic acids 93,
trihalomethanes 53. Municipalities: act 687, watch 2,025, ok 4,530, unknown 970 (of which
927 have no network in the files).

## Map

`map.pmtiles`, layer `map` (the GeoJSON would be 6.1 MB): 8,212 IGN municipality
polygons, simplified to 0.002° (~150–200 m), 6.1 MB, zoom 4–10. Properties `id` (INE code),
`name`, `status` (worst current network; `unknown` when none), `href`
(`/es/municipio/<code>`), `sub` (province), `zones`, `zones_act`. Network outlines do not
exist in any open source.

## Data quality issues

- **No limits, no verdict, no "<".** Results below the quantification limit appear as 0 or
  as the quantification limit (e.g. most pesticides at 0.025 µg/L); a value exactly at a
  limit counts as meeting it. Where a lab's quantification limit is above the legal value,
  a non-detect could read as a failure; none was seen for the main parameters.
- **Sampling point type unknown.** Plant outlet, tank, network and tap are not
  distinguished, so the network values (e.g. nitrite 0.50, turbidity unfit 6 NTU) are
  used throughout.
- **Typing errors pass through**: e.g. fluoride 314 mg/L, free chlorine 654.9 mg/L, pH 14.
  They are the official record and are shown as such; a single such value can make a
  network "act" until a later passing result.
- **Names, not codes.** Province spellings change between years ("Alava" / "Araba/Álava");
  municipalities are matched by name to IGN (99.994% of results matched; unmatched: LA
  BISBAL DE FALSET (Tarragona), CANDÍN (León) — not found under those names in the IGN
  list). Eleven renamed or merged municipalities are mapped by hand in `02_places.sql`.
- **Network identity** is (province, network name): a renamed network gets a new id and the
  old one is marked "seen only in 2023" (379 networks).
- **Operator field** sometimes holds the reporting system rather than the operator (Basque
  Country: "EKUIS: SISTEMA DE INFORMACIÓN DE AGUAS DE CONSUMO DE LA CAPV").
- **PFAS**: only four substances, and only in 2024 (2023 has no PFAS, chlorate, chlorite,
  uranium, bisphenol A or haloacetic acids: those parameters started with RD 3/2023's
  phase-in).
- **No population** per network or municipality; samples are used to rank pages.
- The 2024 technical report counts 10,867 supply zones; the files have 16,906 networks
  (a zone can contain several networks).

## Postcode search

The search box on `/es` also takes a 5-digit *código postal* and lists the municipality
pages it leads to (`site/static/v1/intl/es/postcodes.json`, matched in the browser by the
shared `PostcodeHits`; nothing typed is sent anywhere).

**Source:** [CartoCiudad](https://www.cartociudad.es/web/portal/directorio-de-servicios/descarga)
(IGN / CNIG), two of its download services:

- INSPIRE addresses WFS `https://www.cartociudad.es/wfs-inspire/direcciones`, feature type
  `ad:PostalDescriptor`: 15,258 records, one per postcode × municipality in which
  CartoCiudad's addresses carry that postcode (`situatedWithin` → `AD_ADMINUNITNAME_MUN_34cc pp mmm`,
  INE code = last 5 digits); `ad:AdminUnitName` for CartoCiudad's municipality names.
  Version `beginLifespanVersion` 2026-09-21.
- OGC API Features `https://api-features.idee.es/collections/address` (15.7 million address
  points with postcode and municipality): for each of the 2,121 postcodes listed in more than
  one municipality, `numberMatched` for `component_PostalDescriptor=<cp>&component_AdminUnitName_4=<name>`
  (5,573 requests, 4 at a time). Quirks: "+" is not read as a space (use `%20`), and under load
  the API sometimes answers 0 (with no features) for a pair it counts correctly minutes
  later, so every 0 is asked again in up to 12 later rounds a minute apart. On 2026-11-28
  the first pass gave 747 zeros; 66 pairs (1.2%) were still 0 after all rounds and are
  probably real (the postcode is listed for the municipality but none of the API's address
  points there carry it). They are listed last, with no percentage.

Raw files: `data/raw/intl/es/cartociudad/{postal_descriptor,muni_name,address_count}.csv`,
snapshot `data/snapshots/intl-es-cartociudad/2026-09-21/`. SQL: `06_postcodes.sql`.

**Not used:** CartoCiudad's postcode *polygons* — they are Correos data, and the CartoCiudad
page on postcodes says "Los códigos postales solo se pueden visualizar a través del servicio
de visualización, WMS … por lo que no están disponibles para su descarga"
([cartociudad.es/web/portal/codigos-postales](https://www.cartociudad.es/web/portal/codigos-postales)).
Correos' own postcode database is proprietary. Only the postcode attribute of CartoCiudad's
downloadable address data is used.

**Licence evidence** (read 2026-11-28):

- WFS GetCapabilities: `<ows:Fees>No se aplican condiciones</ows:Fees>`,
  `<ows:AccessConstraints>CC BY 4.0 scne.es</ows:AccessConstraints>`.
- [CartoCiudad FAQ](https://www.cartociudad.es/web/portal/faq), "¿Cuál es la licencia de uso
  de los datos de CartoCiudad?": "Se permite el uso libre y gratuito de los datos para
  cualquier propósito legítimo, incluido el comercial y la publicación, siempre y cuando se
  reconozca y se mencione en todo momento el origen y propiedad … El acceso y uso de los
  servicios web de CartoCiudad son gratuitos en cualquier caso, siempre que se mencionen la
  autoría y propiedad del siguiente modo: «CC BY 4.0 www.scne.es/productos.html#CartoCiudad»."
- [Servicios web de CartoCiudad (PDF)](https://www.idee.es/resources/documentos/Cartociudad/CartoCiudad_ServiciosWeb.pdf),
  "Política de uso": "se pueden usar de modo libre y gratuito para cualquier uso, sea
  comercial o no comercial. La única obligación indispensable es la de mencionar procedencia
  y autoría, según la licencia implícita, es decir CC BY 4.0 SCNE"; the product specification
  lists "Restricciones de uso: Datos sujetos a licencia CC BY 4.0" (Orden FOM/2807/2015).

`meta.json` credits it as "CartoCiudad – códigos postales de las direcciones (postcode search
only)", attribution "CC BY 4.0 scne.es/productos.html#CartoCiudad".

**Matching:** every CartoCiudad municipality code is an IGN code, so 100% of the 10,854
postcodes lead to at least one `/es/municipio/<INE>` page (all 8,212 municipality pages
exist, pre-rendered or not); 14,304 postcode × municipality pairs. Single-municipality
postcodes (8,733) go to that page. Where a postcode spans several municipalities, they are
ordered by their share of the postcode's address points, largest first, shown as "N% of
addresses"; ties put the municipality in the postcode's own province (first two digits)
first. Examples: 28013 → Madrid; 08001 → Barcelona; 50001 → Zaragoza; 28400 → Collado
Villalba (96%), Galapagar (4%); 03788 → la Vall de Gallinera (80%), la Vall d'Alcalà (20%).
File: `postcodes.json`, 0.77 MB (0.14 MB gzipped).

**Caveats:** address points, not people — a share counts portals and road kilometre points,
so a rural municipality with many scattered addresses can outrank a denser one. Postcodes
are CartoCiudad's assignment (yearly, with Correos), which can lag new postcodes; a code not
in the list says "No area is known". INE municipality codes are also five digits, so typing
an INE code also shows the postcode lookup (often "No area is known") above the municipality
match.

## Refresh

```bash
uv run python -m pipeline.intl.es            # fetch (skips files present), build, check, export
uv run python -m pipeline.intl.es --refresh  # re-download and re-dump the Access files
```

`fetch` looks for `INFORMACION_CIUDADANO_<year>.zip` from the current year down and keeps
the newest two; downloads resume (the ministry's server drops long transfers) and are
length-checked. Each ZIP's Access tables are dumped to `red-<year>-<n>.csv.gz` (redone when
the ZIP is newer). When the 2025 file appears: check that the column names, parameter names
and units are unchanged (the check "results of parameters not in the limit table" fails on
any new parameter), then **update the limits**: from 2026 the PFAS limit is the sum of 20
PFAS (0.10 µg/L), and the four individual 0.07 µg/L values lapse. Re-read RD 3/2023 on the
BOE for amendments before each refresh.

CartoCiudad (postcode search) is fetched once and kept until `--refresh` (it changes about
yearly); the address counts take about 40 minutes and resume if interrupted.

## Open questions / owner actions

- The site-wide *aviso legal* is treated as the licence for the SINAC downloads: it covers
  "todos los subdominios y directorios" of sanidad.gob.es, the files sit under it, and no
  other notice ("indicación expresa en contrario") is on the publications page or in the
  ZIPs (checked 2026-11-28). Reuse with attribution and the update date, per that notice.
- Decide whether derived files may be offered for download under CC BY 4.0 with the
  ministry's attribution and update date (the notice allows it; the site currently only
  publishes the derived JSON its pages use).
- 2025 data (expected ~January 2027): refresh and switch PFAS to the sum-of-20 limit.

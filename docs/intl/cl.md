# Chile (`/cl`)

Report per urban **service area** (SISS *servicio*: a company + a localidad), grouped by
comuna, from the water regulator's monthly compliance files. Built 2026-11-28; not
published. **Licence not confirmed: derived per-service summaries only** (see Open
questions / owner actions).

Pipeline: `pipeline/intl/cl.py` (`uv run python -m pipeline.intl.cl [--refresh] [fetch build check export]`),
SQL in `pipeline/sql/intl/cl/`, database `data/intl/cl.duckdb`, raw files in
`data/raw/intl/cl/`, snapshots in `data/snapshots/intl-cl/<Last-Modified date>/`.
Site: `site/src/routes/(content)/cl/`, `site/src/lib/intl/cl.ts`, `site/src/lib/intl/cl/`.

## Sources and licences

| Source | Used for | Licence |
|---|---|---|
| SISS, "Datos abiertos → Parámetros calidad del agua", monthly "Detalle por servicios – <mes> <año>" XLSX, <https://www.siss.gob.cl/589/w3-propertyvalue-8974.html> (e.g. <https://www.siss.gob.cl/589/articles-23695_recurso_202606.xlsx>) | everything on the pages | **None stated** |
| OCHA ROLAC / Biblioteca del Congreso Nacional (BCN), "Chile – Subnational Administrative Boundaries" (COD-AB), <https://data.humdata.org/dataset/cod-ab-chl>: the attribute table `chl_admin_boundaries.xlsx` (codes, names, centre points) | comuna codes and names, map | "Creative Commons Attribution for Intergovernmental Organisations (CC BY-IGO)", <http://creativecommons.org/licenses/by/3.0/igo/legalcode> (HDX `license_title`) |
| geoBoundaries CHL ADM3 simplified GeoJSON (`gbOpen`, boundaryID `CHL-ADM3-31580391`), a copy of the same BCN / OCHA ROLAC data, <https://www.geoboundaries.org/api/current/gbOpen/CHL/ADM3/> | comuna outlines (map only) | API: `"boundaryLicense": "Creative Commons Attribution 3.0 Intergovernmental Organisations (CC BY 3.0 IGO)"`, `"boundarySource": "La Biblioteca del Congreso Nacional de Chile (BCN), OCHA ROLAC"` |
| GeoNames `CL.zip` (populated places), <https://download.geonames.org/export/dump/> | placing six services in a comuna by name | readme: "This work is licensed under a Creative Commons Attribution 4.0 License" |

**SISS terms.** Checked 2026-11-28: the data page, the site footer (only "Política de
privacidad" and "Política de cookies") and the privacy page state no licence or reuse
terms. Ley 20.285 makes the information public, but that is not an open-data licence.
Following `docs/INTERNATIONAL.md`, the site publishes only Water Atlas's own derived
summaries (status, per-parameter latest value and verdict, failure list), attributed to
SISS, and links to SISS for the original files. No SISS file is republished. The raw
XLSX stay on disk.

The comuna outlines are **not** the service areas: SISS concession maps were not used
(licence unknown) and there is no open service-area layer.

## Files and window

- 24 monthly files, July 2024 – June 2026 (`WINDOW_MONTHS`), ~0.6 MB each. Each has one
  sheet: rows 1–12 notes and title, row 13 header, then one row per company × service ×
  parameter (400 × 43 = 17,200 rows in June 2026). Read with DuckDB's `excel` extension.
- Status window: the last 12 months (July 2025 – June 2026). Failures are listed back to July 2024.
- SISS publishes each month about two months later; on 2026-11-28 the latest file was
  June 2026 (server Last-Modified 2026-08-26 on every file, so all snapshots share that date).
- The "Resultados año" workbooks (percent compliance per company/service) are not used.

## Tables (`data/intl/cl.duckdb`)

| Table | Grain | Notes |
|---|---|---|
| `raw_row`, `raw_note` | file row / footnote | text as in the files |
| `region`, `comuna` | 16 regions / 345 comunas | CUT code = COD-AB pcode without `CL`; outline joined by the table's centre point (all 345 match one outline) |
| `company_region` | company × region | hand list, only to keep name matches local |
| `service` | 400 services in the latest file | `id` = slug of short company + service name |
| `service_place_csv`, `service_comuna` | service × comuna | location, see below |
| `param` | 43 NCh409/1 parameters | English name, card group, NCh409/1 type, `health` |
| `service_alias` | old (company, service) → id | renamed companies |
| `result` | service × parameter × month (411,940) | `verdict`, `measured`, value |
| `param_window` | service × parameter | last 12 months; `open` |
| `service_summary`, `service_card`, `comuna_summary` | | published |

## The status rule

Defined in the header of `pipeline/sql/intl/cl/04_service_summary.sql`; plain words in
`meta.status_rule`.

- A **test** is a month in which a parameter carries a value (the monthly average) or a
  failure. SISS repeats twice-yearly and yearly parameters every month as "Cumple" with
  an empty value; those months are not tests.
- **Health-based** = NCh409/1:2005 Type I microbiological (total coliforms) and Type II
  (elements/substances "de importancia para la salud": Tables 1–5, i.e. Cu, Cr, F, Fe,
  Mn, Mg, Se, Zn, As, Cd, CN, Hg, NO3, NO2, ratio, Pb, organics, pesticides, disinfection
  by-products). Fe, Mn, Mg and Zn count as health-based because NCh409/1 puts them in Type II.
  **Indicators**: turbidity (Type I but a treatment indicator), Type IV organoleptic, Type V free chlorine.
- **act**: for ≥1 health-based parameter, the latest test in the 12 months was "No Cumple".
- **watch**: otherwise, a health-based failure followed by a passing test, or any
  indicator failure, in the 12 months.
- **ok**: tested in the window, none of the above. **unknown**: no test in the window.
- "No Informado" (not reported) and "En Evaluación"/"En revisión" do not set the level;
  they are counted and shown.

### Distribution (build of 2026-11-28, data to June 2026)

act 7 · watch 39 · ok 353 · unknown 1 (ESETO Totoralillo: "Sin Servicio", no water delivered).
Act drivers: arsenic 4 (Sacyr Aguas Metropolitana: Valle Escondido, Umbral, Tullerías,
Esmeralda), nitrate 1 (Aguas Santiago Norte, Reina Norte), trihalomethanes 1 (Nuevosur,
Hualañé), selenium 1 (Aguas Décima, Valdivia). 115 failed monthly results in the window,
203 since July 2024.

## Location of services

SISS gives no geography. `02_geo.sql` places each service, in order:

1. `pipeline/sql/intl/cl/service_place.csv` (184 rows, hand-checked; blank comunas = "not identified");
2. service name (or the part before " - " / "(") = a comuna name in the company's regions (211);
3. name = a GeoNames populated place in the company's regions, all candidates in one comuna (6).

Result: 379 placed, **21 not placed** (shown with a page, left off the map). Notable choices
that need owner review:
- **"MAIPO LAGUNA NEGRA" (Aguas Andinas) is taken to be the Gran Santiago system** (named after
  its sources; there is no "Gran Santiago" service in the file). It is placed in 28 comunas of
  the Santiago conurbation (not Las Condes/Vitacura/Lo Barnechea = Aguas Cordillera, Maipú/
  Cerrillos = SMAPA, Quilicura = own service). An inference, not from SISS.
- Sacyr Aguas Metropolitana services (merger of Sacyr Aguas Santiago + Sacyr Aguas Chacabuco,
  Jan 2025): Barnechea, Valle Escondido, Estanque Cota 1040 → Lo Barnechea; the rest → Colina
  (from Sacyr's and Lo Barnechea's own descriptions).
- Unplaced: BCC; De la Estación; La Leonera; Lo Prado (SEPRA); Santa Rosa del Peral; Reina
  Norte; Barrancas (ASP); five Aguas San Pedro services; three ESSSI; two SMAPA; La Punta and
  Población (Essbio); San Isidro (Esval); Aguas del Centro (Nuevosur).

## Published files (`site/static/v1/intl/cl/`)

`meta.json`, `search.json` (282 comunas + 400 services), `prerender.json` (683 paths: home,
every comuna, every service), `service/<id>.json` (400), `comuna/<code>.json` (282),
`map.geojson` (282 comuna polygons with ≥1 placed service; `id` = CUT code, `name`,
`status` = most serious service status, `href` = `/cl/comuna/<code>`, `sub`, `zones`,
`zones_act`; simplified 0.002°, 3 decimals; 1.94 MB). 7.9 MB in all.

## Known data-quality issues

- Results are the companies' self-monitoring (autocontrol), monthly averages only; "No Cumple (1)"
  means the average met the limit but samples exceeded the tolerance.
- Many values repeat a round number (e.g. lead 0.005 mg/L) that is probably a reporting limit;
  the files do not say "<". Shown as published.
- The COD-AB table names CUT 01401 "Tocopilla"; it is Pozo Almonte and is renamed.
- Company renames: Sacyr Aguas Santiago/Chacabuco → Sacyr Aguas Metropolitana; Aguas Quepe →
  Aguas Araucanía (Quepe). Older rows are attached by unique service name (100 % matched).
- Some services report many "No Informado" (ESSSI Quilicura Parcela 7, Los Molles; El Colorado;
  Aguas Décima Valdivia: 147 in 24 months).
- `company_region` and `service_place.csv` are hand-made from public descriptions; a wrong
  placement only moves a service on the map, not its status.

## Refresh

```bash
uv run python -m pipeline.intl.cl --refresh   # re-reads the SISS page, keeps the latest 24 months
```
The fetch re-downloads a month when SISS changes the file's `?ts=` stamp. New services in a
new file are placed automatically when their name matches; check the "services placed" check
and the list of unplaced services, and add rows to `service_place.csv`. The `data_through`
check fails if the newest file is more than 200 days old.

At each refresh, re-check: NCh409/1 revision (a draft prNCh409/1 went to public consultation in
2025 with lead at 10 µg/L and other units in µg/L; not in force on 2026-11-28); the SISS page
for licence terms.

## Open questions / owner actions

1. **Permission letter to SISS** (owner): ask SISS in writing for permission to reuse and
   republish the "Detalle por servicios" files (ideally under CC BY 4.0 or Chile's open-data
   terms), with attribution. Until then: derived summaries only, no raw-file mirror, no CC BY
   claim on the Chile files. Record the answer here and in `PLAN.md`.
2. Confirm the Gran Santiago placement of "MAIPO LAGUNA NEGRA" (ask SISS for a service →
   comuna table, which would also place the 21 unplaced services).
3. Rural systems (APR / SSR) are not covered; no machine-readable source was found.


## Licence resolved (2026-11-28)

SISS's datasets on datos.gob.cl, including its drinking-water quality tables (Cuadro 45 "Ranking de calidad del agua potable", Cuadro 46), are licensed Creative Commons Attribution (license_id cc-by), and SISS's Agenda Sector Sanitario 2030 (goal 9.1) commits to free public access to the information it receives from the companies. The monthly 'Detalle por servicios' files are treated the same way, with attribution. No letter needed; asking SISS for a service→comuna table remains useful.

Owner policy (2026-11-28): where a source states no clear licence, follow what the source's own documentation, portal and national reuse law say, reproduce the data with attribution, and record the evidence here.

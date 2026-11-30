# Brazil

Report per water system (SAA) and collective alternative supply (SAC), and a page per IBGE
município, from SISAGUA, the Ministry of Health's drinking-water information system. Rules
shared by all countries are in `docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.br [--refresh] [fetch|build|check|export ...]`
(default: all four steps; build ≈45 s, export ≈1 min). Site: `/br`, `/br/system/[id]`,
`/br/municipio/[code]`.

## Sources and licences

| Source | Publisher | Used for | Licence as stated |
|---|---|---|---|
| SISAGUA – Controle mensal, parâmetros básicos (`controle_mensal_parametros_basicos_<year>_csv.zip`) | Ministério da Saúde (SVSA/Vigiagua), [Portal de Dados Abertos do SUS](https://dadosabertos.saude.gov.br/dataset/sisagua-controle-mensal-parametros-basicos) and dados.gov.br | operators' monthly counts: samples analysed and samples outside a limit (E. coli, total coliforms, fluoride, turbidity, free chlorine, colour, pH) | see below |
| SISAGUA – Controle semestral (`controle_semestral_<year>_csv.zip`) | same, [dataset page](https://dadosabertos.saude.gov.br/dataset/sisagua-controle-semestral) | operators' sample results for chemicals, by-products, radioactivity, organoleptic parameters, each with its VMP | see below |
| SISAGUA – Vigilância parâmetros básicos (`vigilancia_parametros_basicos_<year>_csv.zip`) | same, [dataset page](https://dadosabertos.saude.gov.br/dataset/sisagua-vigilancia-parametros-basicos) | health surveillance samples, basic parameters | see below |
| SISAGUA – Vigilância demais parâmetros (`vigilancia_demais_parametros_csv.zip`, all years in one file) | same, [dataset page](https://dadosabertos.saude.gov.br/dataset/sisagua-vigilancia-demais-parametros) | health surveillance samples: lead, arsenic, nitrate, pesticides … (VMP written into the parameter name) | see below |
| SISAGUA – População abastecida (`cadastro_populacao_abastecida_csv.zip`) | same, [dataset page](https://dadosabertos.saude.gov.br/dataset/sisagua-populacao-abastecida) | register: system name, operator, municípios served, estimated population, treatment, source type | see below |
| [API de localidades](https://servicodados.ibge.gov.br/api/docs/localidades) and population estimates, SIDRA table 6579 | IBGE | município names, states, regions, 2026 population | IBGE: "Dados … que tenham como fonte exclusiva o IBGE, podem ser utilizados por terceiros em publicações, devendo ser citado como fonte o IBGE" ([Biblioteca – serviços](https://biblioteca.ibge.gov.br/biblioteca-servicos.html)); no named licence |
| [API de malhas v3](https://servicodados.ibge.gov.br/api/docs/malhas?versao=3), `qualidade=intermediaria` (map only) | IBGE | município outlines for `map.pmtiles` | "O IBGE disponibiliza a MMD e todos produtos e informações dela derivados sob licença compatível com 'Creative Commons BY 4.0'" ([Malha Municipal Digital 2025, notas metodológicas 01/2026](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102268.pdf)) |

All SISAGUA files are on the public bucket
`https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SISAGUA/` (no key), with a data dictionary
(`dicionario_<dataset>.odt`) beside each. Encoding ISO-8859-1, `;`-separated, decimal comma in
results and decimal point in `VMP`.

### The SISAGUA licence conflict (owner action)

Checked on 2026-11-28 on the dataset pages above (embedded CKAN package JSON):
`"license_id":"cc-by"`, `"license_title":"Creative Commons Atribuição"`,
`"license_url":"http://www.opendefinition.org/licenses/cc-by"` — no version. The footer of the
same pages says: "Todo o conteúdo deste site está publicado sob a licença Creative Commons
Atribuição-SemDerivações 3.0" (CC BY-ND 3.0). dados.gov.br lists "Licença: Creative Commons
Attribution".

Until this is settled the section publishes **derived per-system summaries only**, with
attribution and a "not endorsed" line: no copy of the source files, and per system only the
latest result per group, the failures (newest 60) and counts. The Brazil page says so.
**Owner action:** write to the Ministry of Health (Fala.BR, or the SVSA/Vigiagua contact on the
SISAGUA page) asking whether the SISAGUA open datasets are CC BY (and which version) or CC BY-ND
3.0, and whether derived summaries and a computed bottom line may be republished. Record the
reply here and in `PLAN.md` before anything is published.

## Files and window

- **Window:** 1 January of the latest full year to the latest sample date. Build of 2026-11-28:
  2025-01-01 to 2026-11-17 (`meta_window`). Only the latest full year and the current year are
  downloaded (≈1.1 GB of ZIPs in `data/raw/intl/br/`; older yearly files are deleted by the
  fetch step; dated hard links under `data/snapshots/intl-br/<date>/`). Each CSV (up to 3.4 GB)
  is re-encoded to UTF-8 in `data/raw/intl/br/_extract/`, loaded and deleted at once.
- `data/intl/br.duckdb` (≈300 MB). The staging tables `result` and `ctl_month` are dropped at
  the end of the build; `test` (≈13 M rows) is kept for checks and ad-hoc queries.

## Tables (`data/intl/br.duckdb`)

| Table | One row per | Notes |
|---|---|---|
| `meta_window`, `meta_counts` | build | window; samples, results and monthly tests loaded |
| `municipio_ref` | IBGE município (7-digit code) | name, state, region, IBGE 2026 estimate; SISAGUA uses the first 6 digits |
| `cadastro` | (system, município) | latest register year ≥ window start: name, operator, `pop`, treatment, source |
| `param` | parameter name | `health`, card group `grp` |
| `test` | sample-level result, or monthly count (`monthly`, `n_tests`) | `src` controle/vigilancia, `point` plant/network/building, `over`, `odd` |
| `failure`, `open_failure` | test outside its limit / currently failing | `open`, `param_open` |
| `dbp_avg` | (system, by-product) | 12-month average for the Art. 40 rule |
| `sys_card` | (system, health group) | latest test, counts, state; by-products carry `avg12` |
| `system_summary` | system (SISAGUA code) | status and its inputs (definition in `07_system_summary.sql`) |
| `sys_mun` | (system, município) | from the register; municípios sampled when not registered |
| `municipio_summary` | município | systems by status, `worst`, population served and in "act" systems |

Points: intake (raw water) and pre-disinfection samples are not loaded. `plant` = treatment
outlet; `network` = distribution system, public taps, the alternative supply itself;
`building` = vigilância samples "intra-domiciliar / intra-predial" (taps after the building's
storage, building tanks, drinking fountains). Individual supplies (SAI) are left out.

Limits: chemical results carry their VMP (controle semestral in a column, vigilância demais in
the parameter name). Basic parameters carry none; they get the class limits SISAGUA itself uses
in the operators' monthly report, which follow Portaria GM/MS 888/2021: E. coli and total
coliforms absent in 100 mL, fluoride ≤1.5 mg/L, turbidity ≤5.0 uT, colour ≤15 uH, free
chlorine 0.2–5.0 mg/L (minimum in the network only), pH 6.0–9.0.

Health-based (`param.health`): E. coli, fluoride, and every parameter in the groups Substâncias
inorgânicas, Substâncias orgânicas, Agrotóxicos, Produtos secundários de desinfecção, plus
specific radionuclides. Indicators: total coliforms, turbidity, free chlorine, colour, pH, the
organoleptic group, the "Outros" group, and gross alpha/beta (screening values that trigger
further analysis). Cards: bacteria (E. coli), lead, arsenic, nitrate (nitrate and nitrite as
N), fluoride, pesticides, by-products, other.

## The status rule

Defined in the header of `pipeline/sql/intl/br/07_system_summary.sql`; worded in
`meta.json.status_rule` and `site/src/lib/intl/br.ts` (`brVerdict`). Controle and vigilância
tests are pooled per system.

- **act** — for at least one health-based parameter, a test on the system's latest test date
  for that parameter (outside buildings) failed. Monthly operator counts are dated to the last
  day of their month and fail when any sample in the month failed. **Disinfection by-products**
  instead: act when the average of the system's results (non-detects as zero) in the 12 months
  up to its latest test is over the VMP — Art. 40 of the Portaria judges them on a 12-month
  moving average per sampling point; the files have no sampling-point ID, so the average is
  system-wide.
- **watch** — otherwise: an earlier health failure followed by a pass (or a by-product result
  over the limit with the average below it); a health failure in a building sample; or total
  coliforms at the treatment outlet in the last 12 months.
- **ok** — at least one health-based test in the window and none of the above.
- **unknown** — no health-based test in the window.

### Distribution (build of 2026-11-28)

| Status | SAA | SAC | People (register, all systems) |
|---|---|---|---|
| act | 1,566 (8%) | 5,093 | 41.9 M |
| watch | 5,940 (32%) | 11,248 | 99.5 M |
| ok | 6,854 (36%) | 31,033 | 28.0 M |
| unknown | 4,475 (24%) | 32,724 | 7.8 M |

Behind "act": E. coli (5,116 systems, 4,295 of them SAC), fluoride (549), total trihalomethanes
(466), total haloacetic acids (311), nitrate (118), 2,4,6-trichlorophenol (68); lead in 27.
Large systems are mostly "watch": with hundreds of E. coli samples a month, an occasional
positive followed by a clean month is common. Municípios (map colour = most serious status
among their systems): act 2,228, watch 2,560, ok 611, unknown 119, no system 53.

## Published files (`site/static/v1/intl/br/`)

- `meta.json` — shared shape plus `window_start`, `states` (SAA status counts by state),
  `act_drivers`, and `counts` by type (`saa_*`, `sac_*`) and people (`pop_*`).
- `search.json` — 5,571 municípios (by population) then every SAA with a page and SACs with
  ≥500 people (≈2.4 MB). Small SACs are found on their município page.
- `prerender.json` — `/br`, the 900 most populous municípios and the 550 systems serving the
  most people (1,451 paths).
- `system/<code>.json` — 66,209 files: `system_summary` row, `municipios`, `cards`, `open`,
  `dbp`, `failed` (newest 60, health first), `indicators` (per indicator: tests, failures).
  Registered SACs with no test at all (32,724) get no file; the município page lists them.
- `municipio/<code7>.json` — 5,571 files: summary plus `systems` (`page: false` for the above).
- `map.pmtiles` — layer `map`, z3–10, 5,570 IBGE município polygons, ≈12 MB, properties `id`,
  `name`, `status` (`worst`, `unknown` when no system), `href` `/br/municipio/<code>`, `sub` (state),
  `zones` (systems), `zones_act`.

## Known data-quality issues

- **Unit errors.** Some results are hundreds of times their limit (e.g. lead 5.0 "mg/L",
  trihalomethanes 26 mg/L), most likely µg/L entered as mg/L. They are counted as reported and
  flagged `odd` (>100× the limit) with a note on the page. 248 systems are "act" only because
  of such results — review this with the owner; a later rule could treat them as "watch".
- **Results equal to the VMP or LD typed as the result** (e.g. pesticide "30" for VMP 30) are
  common in vigilância files; only results strictly above the VMP fail.
- **Monthly counts vs samples.** The operators' monthly file is already aggregated, so a
  failure inside a month cannot be ordered against a pass in the same month; months are dated
  to their last day. The current month's report is dated to `data_through`.
- **System codes** repeat across municípios for one SAA (a system serving several); results
  are pooled per code. Codes can change when a system is re-registered.
- **Distrito Federal:** vigilância uses pseudo-codes for its administrative regions; all are
  mapped to Brasília (5300108).
- **Population** is the operator's estimate in the register; SISAGUA caps the per-município sum
  at the IBGE reference population. Systems sampled in a município they are not registered for
  are linked to it without a population.
- **Completeness:** 24% of SAA and 41% of SAC have no health-based test since 2025 in the data.

## Refresh

1. `uv run python -m pipeline.intl.br` (`--refresh` re-downloads everything; the current-year
   files are replaced monthly around the middle of the month, so refresh monthly). The latest
   year is the newest year with a `controle_semestral_<year>` file.
2. Read the check output; a failed check stops before export.
3. Re-check the licence question and the open questions below; rebuild the site.

## Open questions / owner actions

- **Licence letter to the Ministry of Health** (above). Nothing goes public before the answer.
- Whether "act" from probable unit errors should be softened (see above).
- The by-products rule uses a system-wide average because sampling points are not identified;
  ask the ministry whether the API exposes the point.
- PFAS: not in Portaria GM/MS 888/2021; re-check if the standard is revised.
- Shared files to change (not done here): `site/src/lib/intl/countries.ts` (`on: true` for
  `br`; the map entry already points at `intl/br/map.pmtiles`, `tiles: true`),
  `docs/INTERNATIONAL.md` table, `README.md`, `PLAN.md`, `/data` page sources.


## Licence resolved (2026-11-28)

Every SISAGUA dataset on dados.gov.br shows "Licença: Creative Commons Attribution" (e.g. https://dados.gov.br/dados/conjuntos-dados/sisagua-controle-mensal-parametros-basicos, metadata updated 2026-11-17). The Ministry of Health's Plano de Dados Abertos 2026–2028 says portal data "pode ser utilizada, reutilizada e redistribuída" with the source cited. The CC BY-ND 3.0 notice is the footer of the portal's own web pages, not the dataset licence. Open question closed; no letter needed.

Owner policy (2026-11-28): where a source states no clear licence, follow what the source's own documentation, portal and national reuse law say, reproduce the data with attribution, and record the evidence here.


## Owner decision (2026-11-28)

A failing result more than 100 times its limit (likely unit error) gives **Worth knowing**, not Needs attention, with a "possible unit error" note on the page (248 systems/supplies).

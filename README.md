# Water Atlas

Public drinking-water supply for every US county and community water system:
who the utilities are, where the water comes from, and what regulators have
found — plus sections for other countries built from their own official data
(France, Ireland, Denmark, India, and a second wave in progress). Pipelines pull
public data into DuckDB databases and export versioned data files; a statically
generated site reads them.

Not published yet — see `PLAN.md` for the roadmap and open decisions.

| Document | What it covers |
|---|---|
| `docs/ARCHITECTURE.md` | Diagrams of the system, pipeline, county matching, site run time and target deployment; design reasons; failure modes |
| `docs/DATA.md` | Every table, column and published file, with metric definitions |
| `docs/OPERATIONS.md` | Quarterly refresh, what to verify, what to do when a check fails, publishing |
| `docs/INTERNATIONAL.md` | Rules for every non-US country section, the country list, the map-file contract |
| `docs/intl/<cc>.md` | Per country: sources, licences, tables, status rule, open questions |
| `reports/` | Research behind the country choices (India and Europe; world survey) |
| `PLAN.md` | Roadmap, phase status, open decisions |
| `CLAUDE.md` | Working notes for AI coding sessions |

## Run it

```bash
# 1. Data (first run downloads ~1.5 GB; afterwards a rebuild takes ~2 minutes)
uv sync
uv run python -m pipeline              # fetch -> build -> summarize -> check -> export
uv run python -m pipeline --refresh    # same, re-downloading every source

# 2. Site
cd site
npm install
npm run dev                            # http://127.0.0.1:5173, live reload
npm run build && npm run preview       # production build at http://127.0.0.1:4173

# Or everything at once: refresh, check, build, smoke-test (does not publish)
scripts/refresh.sh [--no-fetch]

# 3. Checks
uv run python -m pipeline.check        # data tests
cd site && npm run check               # types
python3 tests/smoke.py                 # browser walk-through; needs the preview server running
```

## Layout

| Path | What |
|---|---|
| `pipeline/fetch.py`, `fetch_sab.py` | Download sources into `data/raw/`; keep dated copies in `data/snapshots/` |
| `pipeline/sql/build/` + `build_db.py` | Raw files -> `data/water.duckdb` (rebuilt from scratch each run) |
| `pipeline/sql/summarize/` + `summarize.py` | Metrics, peer groups, change records. **Definitions live in these SQL files** |
| `pipeline/check.py` | Data tests; a failure stops the pipeline before export |
| `pipeline/export.py`, `quality.py` | Database -> `site/static/v1/` (the published data files); the per-contaminant panel |
| `site/` | SvelteKit site, statically generated; MapLibre map |
| `pipeline/intl/<cc>.py` + `pipeline/sql/intl/<cc>/` | Other countries (`fr`, `ie`, `dk`, `in_`): each its own fetch → build → check → export into `site/static/v1/intl/<cc>/`. Rules in `docs/INTERNATIONAL.md`, per-country notes in `docs/intl/` |
| `tests/smoke.py` | Playwright walk-through of the built site |

`data/`, `site/static/v1/`, `site/build/` are generated and git-ignored.

## Sources

| Source | Used for | Refresh |
|---|---|---|
| EPA SDWIS national extract (ECHO `SDWA_latest_downloads.zip`) | Water systems, counties served, facilities, violations, lead/copper samples | Quarterly |
| EPA Community Water System Service Area Boundaries (ArcGIS feature service) | Service-area polygons; which counties a utility really reaches | Irregular |
| EPA UCMR 5 occurrence data | PFAS and lithium sampling, 2023–2026 | Until the round closes |
| EPA Six-Year Review 4 compliance monitoring data | Measured levels of arsenic, nitrate, fluoride, TTHM, HAA5, radium, uranium, alpha particles, 2012–2019 | Static (next review not yet published) |
| USGS Estimated Use of Water, county data 2015 | Private-well share | Static |
| Census cartographic boundaries 2023, population estimates 2024, CT county subdivisions | County shapes, population, Connecticut town -> planning region | Annual |
| Census Gazetteer ZIP Code Tabulation Areas 2024 | ZIP search: one interior point per ZIP area (`index/zips.json`) | Annual |
| Census geocoder (called from the browser) | Address lookup | Live |

## Database (`data/water.duckdb`)

| Table | Rows | One row per |
|---|---|---|
| `county` | 3,222 | County or equivalent (50 states, DC, PR), with geometry and 2024 population |
| `water_system` | 434,757 | Public water system, active or not (`is_active`) |
| `system_county` | 405,510 | System x county served; `source` (sdwis / boundary / both), `pop_share` |
| `service_area` | 44,615 | Mapped service-area polygon |
| `system_area`, `system_zip` | 166,730 / 38,555 | Cities, ZIPs, tribal areas a system reports serving |
| `facility` | 1,562,433 | Well, intake, plant, or purchase connection (`seller_pwsid`) |
| `violation` | 5,548,512 | Violation, full history, with enforcement counts |
| `lead_copper_sample` | 939,373 | 90th-percentile lead/copper result |
| `ucmr5_result` | 1,991,977 | PFAS/lithium analytical result |
| `measured_level` | 1,587,265 | System x analyte x year: average and highest measured level, 2012–2019 |
| `analyte` | 8 | Analytes loaded into `measured_level`, with unit and legal limit |
| `usgs_water_use_2015` | 3,223 | County water-use estimate |
| `system_summary` | 143,024 | Active system: recent violations, lead, PFAS flags, and the three-level `status` |
| `county_summary` | 3,222 | County: everything the map colours by |
| `peer_group` | 261 | State (or US) x size class: how similar systems do |
| `change` | 36,828 | Something new for a system in this extract |
| `ref_code`, `state`, `meta` | | Code lookups, build info and thresholds |

## Published data (`site/static/v1/`)

The site, and anything built later (an app, an alerts service), reads these.
Keys are stable: EPA system id (PWSID) and county FIPS. Empty values are
omitted, so a missing key means null / false.

| File | Contents |
|---|---|
| `meta.json` | Build info, thresholds, national totals |
| `counties.geojson`, `states.geojson` | Shapes; counties carry every `county_summary` column |
| `tiles/areas.pmtiles` | Service areas as vector tiles (zoom 4–11) |
| `county/<fips>.json`, `county/<fips>.other.json` | County summary + community systems; other public systems |
| `system/<pwsid>.json` | Full record of a community system: status, per-contaminant quality panel, history, lead series, PFAS, peers, changes |
| `state/<ST>.json` | Counties of a state |
| `index/*.json` | Search indexes; `prerender.json` lists pages to pre-render |
| `changes/latest.json` | New health-based violations in this extract |
| `download/*.csv`, `*.parquet` | Bulk tables |

## Things that are not obvious

- **County assignment.** SDWIS gives a county code with no state, and usually one
  county even for multi-county utilities. `03_sdwis_county.sql` takes the state from
  the PWSID and repairs Connecticut, Virginia independent cities and renamed
  counties; `04_service_area.sql` adds counties from the service-area polygons.
- **`pop_share` is an estimate.** A utility's population is split across its
  counties by (county population x share of county covered). Utility-reported
  populations include wholesale and seasonal customers, so about 100 counties show
  more people served than residents.
- **"Health-based" excludes violation code 2E** (the October 2024 lead-service-line
  inventory deadline) — a paperwork requirement ~6,800 systems missed.
- **PFAS flag = any single PFOA/PFOS sample above 4 ng/L.** Compliance uses a
  running annual average, so this is a finding, not a violation. "Not tested" is
  kept separate from "none detected".
- **The bottom line (`status`).** `act` = an open health-based violation or lead above
  the action level; `watch` = a health-based violation in five years or PFOA/PFOS above
  4 ppt; `ok` = neither. Defined in `system_summary.sql`; about 3% / 15% / 82% of
  community systems. It is a reading of records, not a score.
- **Measured levels are old.** The only national release of routine test results ends
  in 2019. They are shown with their year and never change `status` on their own.
- **Change records.** "New this quarter" comes from each violation's first-reported
  date. Other change kinds (lead or PFAS newly over, violations resolved) compare
  with the previous quarter's saved state in `data/history/`, so they only appear
  from the second quarterly build onward.
- **Territories** other than Puerto Rico are in `water_system` but have no county
  shapes, so they are not on the map. Puerto Rico has no population figures.

## Licence

Code: MIT (`LICENSE`). Published data: CC BY 4.0 (`DATA-LICENSE.md`); the federal
source records themselves are public domain.

## What is on the site

- `/` — address search (US); leads straight to the utility report. Buttons open the map on any country.
- `/utility/<pwsid>`, `/county/<fips>`, `/state/<ST>`, `/states` — US reports and roll-ups, beside a persistent map.
- `/map` — one map for every country: a country switch (`/map#fr`, `/map#in`, …), US county layers, each country's own layer.
- `/<cc>/…` — country sections (`/fr`, `/ie`, `/dk`, `/in`, and the second wave), each with its own local search.
- `/international` — how countries compare, from the research reports.
- `/contaminants`, `/wells`, `/changes`, `/data`, `/about`, `/corrections` — explainers, private wells, what changed, downloads and licences, method, corrections.

Header: Map, a Countries menu grouped by continent, Contaminants, Private wells, About
(a Menu button below 1100 px). Look: calm public-service style; tokens in `site/src/app.css`.

## Other countries

Each country is a separate pipeline (`pipeline/intl/<cc>.py`) with its own database and
`site/static/v1/intl/<cc>/` files; `scripts/refresh.sh` runs every module in
`pipeline/intl/` after the US pipeline. Outside the US the bottom line rests on test
results (or a regulator's compliance records), not violations, and adds a "no recent
tests" state; India has district figures only. Each source keeps its own licence (listed
on `/data`). `site/src/lib/intl/countries.ts` is the one list of countries the site shows
(`on: true` switches one on). Rules: `docs/INTERNATIONAL.md`; per country:
`docs/intl/<cc>.md`; why these countries: `reports/`.

## Build-time settings (site)

All optional, read by Vite at build time.

| Variable | Effect |
|---|---|
| `PRERENDER` | `all` (default), `counties`, or `none` — fewer pre-rendered pages for quicker local builds |
| `VITE_SITE_URL` | Site address, for absolute URLs in `sitemap.xml` |
| `VITE_DATA_BASE` | Serve `/v1/` from another origin (for example an R2 bucket) |
| `VITE_CF_BEACON_TOKEN` | Turns on Cloudflare Web Analytics |
| `VITE_CONTACT_EMAIL` | Shown on the corrections page |

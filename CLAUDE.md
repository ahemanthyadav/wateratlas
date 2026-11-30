# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Water Atlas: a pipeline that pulls public federal drinking-water data into one DuckDB database and exports versioned data files, plus a statically generated SvelteKit site that reads them. `README.md` has the source list, table list, published-file list and caveats — keep it current when sources, tables or definitions change.

`docs/ARCHITECTURE.md` has the diagrams and design reasons, `docs/DATA.md` the column-level data dictionary, `docs/OPERATIONS.md` the refresh runbook. Update them with the code: a new table or published key goes in `DATA.md`, a new pipeline step or route type in `ARCHITECTURE.md`.

`PLAN.md` is the roadmap, with phase status and the open owner decisions. Read it before structural work, and update it when a decision is made or a phase lands.

The parent workspace's `CLAUDE.md` and `PLACEMENT.md` apply here. The site is **not published**; hosting is an open decision for the owner — do not deploy it anywhere without asking.

## Commands

```bash
# Pipeline (from the repo root)
uv run python -m pipeline              # fetch -> build -> summarize -> check -> export, reusing raw downloads
uv run python -m pipeline --refresh    # same, re-downloading every source (~1 GB)
uv run python -m pipeline.build_db     # one step; also fetch, fetch_sab, summarize, check, export

# Site (from site/)
npm run dev                            # dev server, http://127.0.0.1:5173
npm run check                          # svelte-check (types)
npm run build                          # full static build: ~12,900 pages in ~25 s
PRERENDER=none npm run build           # quick build without county/utility pages
npm run preview                        # serve the build at http://127.0.0.1:4173

# Everything: pipeline -> type check -> build -> smoke test (never publishes)
scripts/refresh.sh --no-fetch          # drop the flag to re-download sources

# Tests
uv run python -m pipeline.check        # data tests (exit 1 on failure)
python3 tests/smoke.py                 # browser walk-through; start `npm run preview` first
```

There is no unit-test suite. `pipeline.check` guards the data; `tests/smoke.py` guards the site (optional second argument: a directory for screenshots). To run one data check, copy its SQL from the `CHECKS` list in `pipeline/check.py`.

Order matters: `build_db` deletes and rebuilds the database, so `summarize` must follow it, and `export` must follow `summarize`. The site build reads `site/static/v1/`, so re-run it after `export`.

For ad-hoc queries, open the database read-only. A read-only connection cannot create views; to join against raw CSVs, `duckdb.connect()` then `ATTACH 'data/water.duckdb' AS w (READ_ONLY)`.

## Architecture

One-way flow; each stage only reads the previous stage's output:

```
sources -> data/raw/ (+ data/snapshots/) -> data/water.duckdb -> site/static/v1/ -> site (static pages + browser)
```

**Pipeline.** SQL lives in `pipeline/sql/`, one file per step, run by `db.run()` with `${name}` placeholders for paths, dates and thresholds. `build_db.py` and `summarize.py` are thin orchestration; the ordered file list is in `build_db.py`. The comment block at the top of each `sql/summarize/*.sql` file is the specification of that metric. Thresholds are in `pipeline/config.py`.

**History.** `fetch` keeps every download under `data/snapshots/<source>/<date>/` (hard links). `summarize` saves a compact state per SDWIS quarter in `data/history/<quarter>/`; the next quarter's build diffs against it for change records, and `check` compares headline totals with it (15% drift fails).

**Published files are the API.** `export.py` writes `site/static/v1/`. The site never touches the database. The exporter's `clean()` drops `None`, `False` and empty values, so every reader must treat a missing key as null/false (zero is kept); `site/src/lib/types.ts` mirrors the shapes. A breaking change to a file's shape means a new `/v2/`, not an edit.

**Site.** SvelteKit with `adapter-static`, Svelte 5 runes, TypeScript.
- `/` is the address-first landing page. Routes under `(map)/` (`/map`, `/county/[fips]`, `/utility/[pwsid]`) share a layout with one persistent `Map.svelte`; pages render in the side panel. Routes under `(content)/` are plain article pages. The search box lives in the root header on every US page except the landing page, which has the large one; country pages hide it (they have their own local search). The header has Map, a Countries menu (all five countries) and three content links; below 1100 px they collapse into a Menu button. Design tokens (colours, radius, focus ring, `.btn`) are in `app.css`.
- The utility page is a report, in this order: location banner, bottom line (`StatusBanner`), "What's in the water" (`QualityCard` grid), what you can do, then collapsible detail. Keep the conclusion above the evidence.
- Pages and the map talk only through `src/lib/ui.svelte.ts` (`ui.showCounty`, `ui.showUtility`, `ui.spot`). Pages say what to show; the map reacts.
- `src/lib/lookup.ts` answers "which county and utilities cover this point" without the map: point-in-polygon on `counties.geojson`, and one z11 vector tile read straight from the PMTiles file. Address search uses it to send a visitor directly to the utility report when exactly one utility matches, otherwise to the county page.
- Data loads in universal `+page.ts` files via `getJson(fetch, …)`, so the same code runs at pre-render time and in the browser.
- Pre-rendering is driven by `static/v1/index/prerender.json` (written by the exporter) and read in `svelte.config.js`. Crawling is off on purpose: county pages link to all 49k utilities. Counties, states and utilities serving ≥3,300 people are pre-rendered; smaller utilities render client-side through the `404.html` fallback.
- Service areas are vector tiles (`tiles/areas.pmtiles`, needs HTTP range requests).
- `src/service-worker.ts` caches the app shell and visited pages/data. `svelte.config.js` excludes `v1/` from the pre-cache list; do not remove that filter.

### The bottom line and the quality panel

- `system_summary.status` (`act` / `watch` / `ok`) is defined once, in `system_summary.sql`. The site only words it (`site/src/lib/status.ts` → `verdict()`); it never recomputes the level.
- `pipeline/quality.py` builds one row per contaminant group for `system/<pwsid>.json`, using the same rule per group plus measured levels. Its group keys are the explainer slugs in `site/src/lib/contaminants.ts`; the SDWIS code lists in the two files must stay in step.
- Measured levels (`measured_level`, 2012–2019) are context only: they never set a status, and every place they appear shows the year.
- Status is always shown with a shape as well as a colour (`StatusIcon`): tick, triangle, octagon, question mark.

### Adding or changing a metric touches four places

1. `pipeline/sql/summarize/`: the column in `system_summary` and/or `county_summary`, with its definition in the header comment.
2. `pipeline/export.py`: `county_summary` columns reach `counties.geojson` and county files automatically; per-system fields must be added to the relevant SELECT.
3. `site/src/lib/types.ts`, then `layers.ts` (a map layer), `status.ts` (a badge), or the page that shows it.
4. `site/src/routes/(content)/about/+page.svelte` if a definition changed, and a check in `pipeline/check.py`.

## Non-obvious rules in the data

- **County assignment** (`03_sdwis_county.sql`, `04_service_area.sql`). SDWIS gives a 3-digit county code with no state. State comes from the PWSID: a 2-letter state prefix, otherwise digits 3–4 hold the state FIPS (tribal / EPA-region IDs, `NN…` Navajo Nation). Connecticut is mapped through towns to the nine planning regions; Virginia independent cities come from PWSID digits 4–6; three renamed/split counties are remapped. Service-area polygons then add counties where ≥5% of the system's area falls, or ≥25% of the county is covered.
- **`system_county.pop_share` is an estimate** (county population × share of county covered when a polygon exists, county population otherwise). All county "share of people" figures depend on it. Some counties exceed their resident population because utilities report wholesale and seasonal customers — expected, not a bug.
- **Violations.** The raw file is violation × enforcement action; `violation` is one row per `(pwsid, violation_id)`. `hb5_n` excludes code `2E` (the October 2024 lead-service-line inventory deadline); `mcl5_n` is the stricter "measured over a limit" count (category MCL or MRDL). "Open" means status `Unaddressed` or `Addressed`.
- **PFAS.** `pfas_over` is any single PFOA or PFOS sample above 4 ng/L — a finding, not a legal violation. `pfas_tested = false` must stay distinct from "tested, none detected" everywhere it is shown.
- **Lead.** Latest PB90 in the recent window; samples carry bad future dates, so they are bounded by the extract date. Ties resolve to the highest value so runs are deterministic.
- **County figures count community systems (`type = 'CWS'`) only**, and only those get utility pages.
- **"Recent"** is the five years ending at the SDWIS extract quarter, derived from the data, not from today's date.

## Gotchas

- DuckDB's `ST_Read` does not glob — service-area pages are loaded one file at a time in `build_db.py`.
- `ST_MakeValid` fails on some service-area polygons ("mixed-dimension"); `ST_Buffer(geom, 0)` repairs them instead.
- Writing PMTiles through DuckDB's GDAL needs `SET geometry_always_xy = true`.
- Areas are in square degrees: only valid for same-place ratios, which is all the code uses.
- In Svelte pages, wrap `ui.show…()` calls in `untrack` inside the `$effect`, or the effect re-runs whenever the map writes back to `ui`.
- `pbf` v5 exports `PbfReader` (no default export); `@mapbox/vector-tile` v3 is ESM with named exports.
- The repo is public on GitHub (`git@github.com:ahemanthyadav/wateratlas.git`, branch `main`, first pushed 2026-11-29). `data/`, `site/static/v1/`, `site/build/` and `*.duckdb` are git-ignored; never commit data, keys or tokens.
- `vite preview` with `PRERENDER=none` returns an error page for `/county/…` links; that is an artefact of the quick build, not a bug.
- Headless Chromium needs the SwiftShader flags in `tests/smoke.py` to get a WebGL context.
- `vite preview` renders non-pre-rendered pages on the server, so it can disagree with a static host (it returns "Not found" for India districts past the pre-render cap). To test like Cloudflare, serve `site/build` with a static server that falls back to `404.html`.
- Each country pre-renders only the first `INTL_PRERENDER_MAX` (default 450) paths of its `prerender.json`, which must therefore be ordered most important first; the sitemap uses the same cap.

## Content rules

- Plain language, and every flag is paired with what it does and does not mean. A violation on record is not "unsafe water"; no record is not "safe".
- No numeric score or letter grade for a utility. The three-level bottom line is allowed because each level maps to a specific kind of record and the report shows which; do not add levels or blend inputs into it. Comparisons are against peer groups, never rankings.
- Health statements on contaminant pages follow EPA's regulation table and EPA/CDC consumer guidance (`site/src/lib/contaminants.ts`) and were checked against the live pages on 2026-11-19. Do not add or change a claim without reading the source page. Two things are scheduled to change: the lead action level drops to 10 ppb on 2027-11-01, and EPA's May 2026 PFAS proposals (2031 deadline, withdrawing the PFHxS/PFNA/HFPO-DA limits) were not final — re-check both at each refresh.
- Never log or transmit what users type into the address box, other than to the Census geocoder. ZIP codes never leave the browser: they are resolved from `index/zips.json` (ZCTA interior point + systems that report serving the ZIP). A ZIP goes straight to a utility report only when the reported systems and the service areas at its centre add up to exactly one; otherwise the county page lists the candidates. Utilities' own ZIP lists are incomplete (Flint lists none of its ZIPs), which is why both are combined. Other countries' postcodes typed in the same box are resolved the same way, in the browser, from `intl/<cc>/postcodes.json` (see `docs/INTERNATIONAL.md`, "Postcode search").
- Countries outside the US (`/fr`, `/ie`, `/dk`, `/in` and the second wave; the list is `site/src/lib/intl/countries.ts`) follow `docs/INTERNATIONAL.md`: separate pipelines and `/v1/intl/<cc>/` files, a bottom line built on test results with a fourth "no recent tests" state, local-only search, each source under its own licence (when a licence is unclear, follow the source's own documentation and national reuse law, reproduce with attribution, and record the evidence in `docs/intl/<cc>.md`; no letters), and no health claims beyond linking the national authority.

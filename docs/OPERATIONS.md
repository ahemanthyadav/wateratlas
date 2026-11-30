# Operations

Command reference for refreshing data, building the site, verifying output, and troubleshooting. Nothing in this repo deploys anywhere; hosting is an open decision.

All commands run from the repo root unless noted. Use `uv` for Python (it manages the venv and pinned dependencies via `pyproject.toml` / `uv.lock`). Site commands run from `site/`.

---

## 0. First-time setup

```bash
# From repo root
uv sync                                 # create .venv and install pinned Python deps
cd site && npm install                  # install Node deps (SvelteKit, MapLibre, etc.)
cd ..
```

Generated directories are git-ignored: `data/`, `site/static/v1/`, `site/build/`, `.svelte-kit/`, `node_modules/`, `.venv/`.

---

## 1. The full refresh (quarterly or on demand)

```bash
# From repo root
scripts/refresh.sh              # re-download every source (~1 GB), rebuild, check, build site, smoke test
scripts/refresh.sh --no-fetch   # reuse downloads already in data/raw/ (faster)
```

`scripts/refresh.sh` is the canonical operations command. It runs, in order, and **stops at the first failure**:

| Step | Command | Stops the run when |
|------|---------|--------------------|
| 1 | `python -m pipeline [--refresh]` | download fails, SQL errors, or a data check fails |
| 2 | `cd site && npm run check` | a TypeScript/Svelte type error |
| 3 | `cd site && npm run build` | a page fails to pre-render |
| 4 | `cd site && npm run preview` + `python3 tests/smoke.py` | a browser journey fails or the console logs an error |

If any step fails, nothing is published and `site/build/` is left from the previous good run (or absent).

### Scheduling example (not installed; add when hosting exists)

```cron
# 06:00 on the 20th of Feb, May, Aug, Nov
0 6 20 2,5,8,11 *  cd /path/to/water && scripts/refresh.sh >> data/refresh.log 2>&1
```

---

## 2. Pipeline commands (Python / DuckDB)

Run from the repo root. Each step below can be run alone if you need to redo just that stage.

### 2.1 Whole pipeline

```bash
uv run python -m pipeline              # fetch -> build -> summarize -> check -> export (reuse raw downloads)
uv run python -m pipeline --refresh    # same, but re-download every source (~1 GB)
```

Implementation: `pipeline/__main__.py`. It runs fetch, fetch_sab, build_db, summarize, check, export sequentially and exits non-zero if any step returns `False`.

### 2.2 Individual steps

| Goal | Command | Notes |
|------|---------|-------|
| Download sources only | `uv run python -m pipeline.fetch` | Writes `data/raw/` and dated copies to `data/snapshots/` |
| Download service-area pages | `uv run python -m pipeline.fetch_sab` | ArcGIS feature service pages into `data/raw/sab/page_*.geojson` |
| Build the database only | `uv run python -m pipeline.build_db` | Deletes and rebuilds `data/water.duckdb` from `data/raw/` (~15 s) |
| Summarize metrics only | `uv run python -m pipeline.summarize` | Requires a fresh `build_db` first; writes `data/history/<quarter>/` |
| Run data checks only | `uv run python -m pipeline.check` | ~28 tests; exit 1 on failure |
| Export published files only | `uv run python -m pipeline.export` | Writes `site/static/v1/` from `data/water.duckdb` (read-only) |

**Order matters:** `build_db` deletes and rebuilds the database, so `summarize` must follow it, and `export` must follow `summarize`. The site build reads `site/static/v1/`, so re-run `npm run build` after `export`.

### 2.3 What each pipeline step produces

| Step | Output | Size |
|------|--------|------|
| fetch | `data/raw/` + `data/snapshots/<source>/<date>/` | ~5.9 GB raw; ~0.6 GB per quarter of snapshots |
| build_db | `data/water.duckdb` (~0.7 GB) | Rebuilt from scratch every run |
| summarize | `data/history/<quarter>/` (<10 MB per quarter) | Needed for change records and drift checks |
| check | pass/fail (no files) | Compares headline totals vs previous quarter (15% drift fails) |
| export | `site/static/v1/` (~0.3 GB, ~56k files) | The published "API"; site never touches DuckDB |

### 2.4 Ad-hoc database queries

Open the database read-only. A read-only connection cannot create views.

```bash
# Quick interactive query
uv run python -c "import duckdb; con = duckdb.connect('data/water.duckdb', read_only=True); print(con.execute(\"SELECT count(*) FROM water_system WHERE type = 'CWS'\").fetchone())"

# Or join against raw CSVs
uv run python -c "
import duckdb
con = duckdb.connect()
con.execute(\"ATTACH 'data/water.duckdb' AS w (READ_ONLY)\")
print(con.execute(\"SELECT * FROM w.water_system LIMIT 5\").fetchall())
"
```

---

## 3. Site commands (SvelteKit / Vite)

Run from `site/`.

```bash
npm install                         # first time only
npm run dev                         # dev server at http://127.0.0.1:5173 (live reload)
npm run check                       # svelte-check (TypeScript types)
npm run build                       # full static build (~12,900 pages in ~25 s)
PRERENDER=none npm run build        # quick build without county/utility pages
npm run preview                     # serve the build at http://127.0.0.1:4173
```

### Build-time environment variables (read by Vite at build time)

| Variable | Effect |
|----------|--------|
| `PRERENDER` | `all` (default), `counties`, or `none` — fewer pre-rendered pages for quicker local builds |
| `VITE_SITE_URL` | Site address, for absolute URLs in `sitemap.xml` |
| `VITE_DATA_BASE` | Serve `/v1/` from another origin (e.g. an R2 bucket) |
| `VITE_CF_BEACON_TOKEN` | Turns on Cloudflare Web Analytics |
| `VITE_CONTACT_EMAIL` | Shown on the corrections page |

Example:
```bash
VITE_DATA_BASE=https://data.example.com npm run build
```

### Pre-rendering

`svelte.config.js` reads `site/static/v1/index/prerender.json` (written by the exporter) and decides which pages to pre-render:

| Route | Mode | Count |
|-------|------|-------|
| `/`, `/map`, content pages | Pre-rendered | ~21 |
| `/state/[st]` | Pre-rendered | 52 |
| `/county/[fips]` | Pre-rendered | 3,222 |
| `/utility/[pwsid]`, serving ≥3,300 people | Pre-rendered | ~9,626 |
| `/utility/[pwsid]`, smaller | Browser via `404.html` fallback | ~39,716 |

Crawling is off because county pages link to every utility (~49k). Small utilities render client-side through the `404.html` fallback.

**Note:** `vite preview` with `PRERENDER=none` returns an error page for `/county/…` links — that is an artefact of the quick build, not a bug.

---

## 4. Test commands

```bash
# Data tests (from repo root)
uv run python -m pipeline.check   # exit 1 on failure; no unit-test suite exists

# Browser walk-through (from repo root)
python3 tests/smoke.py            # needs `npm run preview` running first
# python3 tests/smoke.py /tmp/screenshots   # optional screenshot directory
```

`tests/smoke.py` walks the built site in headless Chromium. It needs SwiftShader flags for a WebGL context (see the script). It takes an optional second argument for a screenshot directory.

---

## 5. International (non-US) pipelines

Each country (`fr`, `ie`, `dk`, `in_`, plus second-wave countries) has its own pipeline and writes to `site/static/v1/intl/<cc>/`.

```bash
# Run one country alone
uv run python -m pipeline.intl.fr          # France
uv run python -m pipeline.intl.fr --refresh

uv run python -m pipeline.intl.ie          # Ireland
uv run python -m pipeline.intl.dk          # Denmark
uv run python -m pipeline.intl.in_         # India
```

`scripts/refresh.sh` runs every module in `pipeline/intl/` after the US pipeline.

Per-country notes and quirks are in `docs/intl/<cc>.md`:

- **Ireland:** EPA results sit behind a CAPTCHA. Download the latest yearly workbooks by hand into `data/raw/intl/ie/epa/` (see `docs/intl/ie.md`). Without them only Remedial Action List zones get a bottom line.
- **India:** needs `poppler`'s `pdftotext`; cgwb.gov.in is often unreachable and the fetch falls back to Internet Archive copies of CGWB's files.
- **France:** ~1.1 GB of ZIPs; the ministry re-issues past months, so expect small revisions.
- **Denmark:** GEUS's PFAS sums stopped in July 2024; check whether they have resumed.

A new country appears on the site when its entry in `site/src/lib/intl/countries.ts` has `on: true`. Each country's `prerender.json` is read by `svelte.config.js`.

---

## 6. Disk usage and cleanup

| Path | Size | Safe to delete? | How to recreate |
|------|------|-----------------|-----------------|
| `data/raw/` | ~5.9 GB | Yes | `fetch` re-downloads from snapshots or network |
| `data/snapshots/` | ~0.6 GB per quarter | **No** — the only record of past source versions | — |
| `data/history/` | <10 MB per quarter | **No** — needed for change records and drift checks | — |
| `data/water.duckdb` | ~0.7 GB | Yes | `uv run python -m pipeline.build_db` (~15 s) |
| `site/static/v1/` | ~0.3 GB (~56k files) | Yes | `uv run python -m pipeline.export` |
| `site/build/` | ~0.8 GB | Yes | `npm run build` |

The exporter's `clean()` starts `site/static/v1/` clean each run but preserves `intl/` (each country's own pipeline writes it).

---

## 7. Failure handling

`scripts/refresh.sh` stops at the first failure. The site keeps the last good build.

### Pipeline failures

| Failure | Likely cause | Where to look |
|---------|--------------|---------------|
| A key "is unique" check | Source file changed grain | `sql/build/` for that table |
| "matched to a county" drops | PWSID or county-code convention changed | `03_sdwis_county.sql` |
| A known-place check | Census changed a county, or a special case broke | `03_sdwis_county.sql`, `04_service_area.sql` |
| "pop_share sums to 1" | Weighting bug | end of `04_service_area.sql` |
| A total "vs \<quarter\>" | Real change, or a partial download | Re-fetch with `--force`; compare row counts in `build_db` output |

A check range that is simply out of date (the country gained systems) is edited in `pipeline/check.py`, with the reason in the commit message.

### Gotchas

- DuckDB's `ST_Read` does not glob — service-area pages are loaded one file at a time in `build_db.py`.
- `ST_MakeValid` fails on some service-area polygons ("mixed-dimension"); `ST_Buffer(geom, 0)` repairs them instead.
- Writing PMTiles through DuckDB's GDAL needs `SET geometry_always_xy = true`.
- Areas are in square degrees: only valid for same-place ratios, which is all the code uses.
- In Svelte pages, wrap `ui.show…()` calls in `untrack` inside `$effect`, or the effect re-runs whenever the map writes back to `ui`.
- `pbf` v5 exports `PbfReader` (no default export); `@mapbox/vector-tile` v3 is ESM with named exports.
- `git mv -k` on an untracked file exits 0 without moving it; nothing here is committed yet, so use plain `mv`.

---

## 8. Publishing (pending the hosting decision)

Sizes as of 2026-11-28 (US + 14 countries): 18,927 site files without `/v1/` (Cloudflare
Pages, limit believed ~20,000), and `/v1/` 1.3 GB (R2, via `VITE_DATA_BASE`). If the site
file count creeps up, lower `INTL_PRERENDER_MAX`.

Nothing is deployed and no credentials exist in this repo. The build is laid out so that either arrangement works:

### Option A: One origin
Upload all of `site/build/`. Simple, ~69,000 files.

### Option B: Split (sized for Cloudflare Pages + R2)
- Upload `site/build/v1/` to a bucket (the data + tiles, ~56k files, ~0.3 GB).
- Upload the rest (~13,000 files, the app shell) to the page host, building with `VITE_DATA_BASE=https://<bucket-host>`.
- The bucket must allow cross-origin GET and HTTP range requests (the map tiles need ranges).

Build-time settings are listed in `README.md`. Before the first public build set `VITE_SITE_URL` (sitemap, link previews) and `VITE_CONTACT_EMAIL` (corrections page).

Host behaviour to confirm when one is chosen: small utilities (under 3,300 people) are not pre-rendered and load through `404.html`. If the host returns that file with a 404 status, those pages work for people but will not be indexed by search engines.

---

## 9. Corrections

Reports arrive at the address on `/corrections`.

- **If the error is ours:** fix the SQL or wording, add a check that would have caught it, and add a dated line to the corrections log on that page.
- **If the error is in the federal record:** it will come back at the next refresh. Note it on the page and point the reporter to the state agency.

---

## 10. Quick command cheat sheet

| Task | Command |
|------|---------|
| Install everything | `uv sync && cd site && npm install && cd ..` |
| Full refresh (re-download) | `scripts/refresh.sh` |
| Full refresh (reuse downloads) | `scripts/refresh.sh --no-fetch` |
| Rebuild DB only | `uv run python -m pipeline.build_db` |
| Re-export data files only | `uv run python -m pipeline.export` |
| Run data checks only | `uv run python -m pipeline.check` |
| Start dev site | `cd site && npm run dev` |
| Type check site | `cd site && npm run check` |
| Build static site | `cd site && npm run build` |
| Preview static site | `cd site && npm run preview` |
| Smoke test | `python3 tests/smoke.py` (preview must be running) |
| Run one country pipeline | `uv run python -m pipeline.intl.<cc> [--refresh]` |
| Ad-hoc DuckDB query | `uv run python -c "import duckdb; con = duckdb.connect('data/water.duckdb', read_only=True); ..."` |

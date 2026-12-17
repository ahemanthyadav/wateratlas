# Deploying Water Atlas to Cloudflare

The site is statically generated (SvelteKit + `@sveltejs/adapter-static`). The
data files (`site/static/v1/`, ~224k files / 1.3 GB) exceed Cloudflare Pages'
~20,000-file deployment limit, so they live on **Cloudflare R2** and the site
reads them via `VITE_DATA_BASE`.

This matches the architecture decided in `PLAN.md`:
> Cloudflare Pages (site) + R2 (tiles, data)

## Overview

```
pipeline (local or CI) -> data files -> R2 bucket
                                      ^
                                      | VITE_DATA_BASE
site (SvelteKit) -> npm run build -> Cloudflare Pages
```

## One-time setup

### 1. Create the R2 bucket

In the Cloudflare dashboard, create an R2 bucket (e.g. `wateratlas-data`).

For public HTTPS access, add a **custom domain** to the bucket (e.g.
`data.wateratlas.org`) and point its DNS at the R2 bucket (proxied through
Cloudflare). Without a custom domain, R2 objects are not publicly readable.

### 2. Upload the data files

Run the pipeline locally first (it downloads ~1.5 GB and exports `site/static/v1/`):

```bash
uv sync
uv run python -m pipeline          # fetch -> build -> summarize -> check -> export
```

Then upload `site/static/v1/` to the R2 bucket so objects appear at
`v1/<path>`:

```bash
# Using rclone (configure an R2 remote named "R2" first)
rclone sync site/static/v1/ "R2:${R2_BUCKET}/v1" \
  --header-upload "Cache-Control: public, max-age=31536000, immutable"
```

The `_headers` file in `site/static/` already sets `Cache-Control` for pages and
assets served by Pages itself; R2 object headers are set at upload time.

### 3. Create the Cloudflare Pages project

In the Cloudflare dashboard, connect the `ahemanthyadav/wateratlas` GitHub repo
to a new Pages project:

| Setting | Value |
|---|---|
| Production branch | `main` |
| Build command | `cd site && npm ci && npm run build` |
| Build output directory | `site/build` |
| Root directory | `/` (repo root) |

**Important:** the build reads `site/static/v1/index/prerender.json` to decide
which pages to pre-render. Before the first build, either:

- upload `site/static/v1/` to R2 and add a pre-build step that downloads it, or
- build locally (`cd site && npm run build`) and deploy `site/build/` directly
  with `wrangler pages deploy site/build/` (see `scripts/deploy.sh`).

### 4. Set environment variables on Pages

In the Pages dashboard → Settings → Environment variables, add (production):

| Variable | Value | Required |
|---|---|---|
| `VITE_DATA_BASE` | `https://data.wateratlas.org/v1` (your R2 public URL) | Yes |
| `VITE_SITE_URL` | `https://wateratlas.org` (your site domain) | Yes (for sitemap) |
| `VITE_CF_BEACON_TOKEN` | Cloudflare Web Analytics token | Optional |
| `VITE_CONTACT_EMAIL` | Address shown on corrections page | Optional |
| `PRERENDER` | `all` | Optional (default) |
| `INTL_PRERENDER_MAX` | `450` | Optional (default) |

`VITE_DATA_BASE` must not end with a slash — the code appends `/v1`. Example:
`https://data.wateratlas.org` → data at `https://data.wateratlas.org/v1/...`.

## Deploying

### Manual (quickest)

```bash
# 1. Build the site (data must already be in site/static/v1/)
cd site && npm ci && npm run build && cd ..

# 2. Deploy
./scripts/deploy.sh
```

`scripts/deploy.sh` uses Wrangler (`npx wrangler pages deploy`) to push
`site/build/` to the `water-atlas` Pages project.

### Scheduled refresh (GitHub Actions)

`.github/workflows/refresh.yml` runs the pipeline and uploads data to R2 on a
schedule. It needs these repository secrets:

- `CF_ACCOUNT_ID`, `CF_API_TOKEN` — for triggering a Pages rebuild
- `R2_BUCKET`, `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` — for uploading data

The workflow runs `scripts/refresh-ci.sh`, which runs the pipeline, builds the
site, uploads `site/static/v1/` to R2 (via rclone), and triggers a Pages
redeploy.

## How routing works

- Pre-rendered pages (counties, states, larger utilities) are static HTML.
- Smaller utilities (~39,700) are not pre-rendered. `site/static/_redirects`
  sends any unmatched route to `404.html` with a 404 status; the SvelteKit
  client router then loads the utility's JSON from R2 (`VITE_DATA_BASE`) and
  renders the page.
- Service-area vector tiles (`tiles/areas.pmtiles`) live on R2 and are read by
  the browser via HTTP range requests (R2 supports this natively).

## CORS

If your R2 custom domain is different from your site domain, configure CORS on
the R2 bucket to allow `https://<your-site-domain>` so the browser can fetch
`/v1/` JSON files. If both are on the same domain (e.g. site at
`wateratlas.org`, data at `data.wateratlas.org` proxied through the same
Cloudflare account), CORS is typically not an issue.

## Not included

The pipeline (Python + DuckDB) does not run on Cloudflare Pages. It runs
locally or on GitHub Actions / another host, then exports data to R2. Pages
only serves the static site; it never touches DuckDB.

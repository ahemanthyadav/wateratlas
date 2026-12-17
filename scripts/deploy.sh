#!/usr/bin/env bash
# Manual deploy to Cloudflare Pages.
#
# Prerequisites:
#   1. The pipeline has been run and site/static/v1/ exists (data export).
#   2. site/static/v1/ has been uploaded to your R2 bucket.
#   3. wrangler is installed: npm install -g wrangler  (or use npx wrangler)
#   4. You are logged in: wrangler login
#
# Usage:
#   scripts/deploy.sh              deploy site/build/ to Cloudflare Pages
#   scripts/deploy.sh --build      also run npm run build first
#
set -euo pipefail
cd "$(dirname "$0")/.."

build_only=0
[[ "${1:-}" == "--build" ]] && build_only=1

if [[ "$build_only" == "1" ]]; then
  echo "== building site"
  cd site
  [[ -d node_modules ]] || npm ci
  npm run build
  cd ..
fi

if [[ ! -d site/build ]]; then
  echo "site/build/ not found; run with --build or build the site first" >&2
  exit 1
fi

# /v1/ data files (~224k) live on R2, not on Pages. Remove from the build
# output so the Pages deployment stays under the file limit. site/.cloudflare/
# pagesignore also excludes v1/ as a safety net.
echo "== excluding build/v1/ (data served from R2 via VITE_DATA_BASE)"
rm -rf site/build/v1

echo "== deploying site/build/ to Cloudflare Pages"
if command -v wrangler >/dev/null 2>&1; then
  wrangler pages deploy site/build/ --project-name water-atlas
else
  npx wrangler pages deploy site/build/ --project-name water-atlas
fi

echo
echo "Done. Set these env vars on your Cloudflare Pages project (dashboard):"
echo "  VITE_DATA_BASE   = https://<r2-public-url>/v1   (where /v1/ data lives on R2)"
echo "  VITE_SITE_URL    = https://<your-domain>        (for sitemap + canonical URLs)"
echo "  VITE_CF_BEACON_TOKEN = <optional>               (Cloudflare Web Analytics)"
echo "  VITE_CONTACT_EMAIL = <optional>                 (shown on corrections page)"
echo "  PRERENDER        = all                          (default; trim for faster builds)"
echo
echo "After deploying, upload site/static/v1/ to your R2 bucket so the site can"
echo "fetch data. Then test: https://<your-domain>/utility/<pwsid>"

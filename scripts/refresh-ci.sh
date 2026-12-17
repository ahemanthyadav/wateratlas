#!/usr/bin/env bash
# CI refresh: run the pipeline, export data, upload to R2, then trigger a
# Cloudflare Pages rebuild. Intended for GitHub Actions on a schedule.
#
# Required secrets/vars:
#   CF_ACCOUNT_ID      Cloudflare account ID
#   CF_API_TOKEN       API token with Pages:Edit and R2:Write
#   R2_BUCKET          R2 bucket name for /v1/ data
#   R2_ACCOUNT_ID      Cloudflare account ID (for rclone endpoint)
#   R2_ACCESS_KEY_ID   R2 S3 access key
#   R2_SECRET_ACCESS_KEY R2 S3 secret key
#   VITE_SITE_URL      Public site URL (set as Pages env var separately)
#
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== pipeline: US"
uv run python -m pipeline

echo "== pipeline: international"
for f in pipeline/intl/*.py; do
  cc=$(basename "$f" .py)
  [[ "$cc" == "__init__" ]] && continue
  echo "== pipeline: $cc"
  uv run python -m "pipeline.intl.$cc"
done

echo "== site: type check"
cd site
[[ -d node_modules ]] || npm ci
npm run --silent check

echo "== site: build"
npm run --silent build

echo "== upload data to R2"
cd ..
R2_ENDPOINT="https://${R2_ACCOUNT_ID}.r2.cloudflarestorage.com"
# Upload site/static/v1/ to the R2 bucket root (objects at v1/...).
# rclone preserves cache-control headers set by the exporter? No: set them
# explicitly below so browsers cache the immutable data files for a year.
if command -v rclone >/dev/null 2>&1; then
  rclone sync site/static/v1/ "R2:${R2_BUCKET}/v1" \
    --header-upload "Cache-Control: public, max-age=31536000, immutable" \
    --header-upload "Accept-Ranges: bytes" \
    --progress
else
  echo "rclone not found; install it or upload site/static/v1/ to R2 manually" >&2
  exit 1
fi

echo "== trigger Cloudflare Pages rebuild"
curl -X POST "https://api.cloudflare.com/client/v4/accounts/${CF_ACCOUNT_ID}/pages/projects/water-atlas/deployments" \
  -H "Authorization: Bearer ${CF_API_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"source": "github"}' >/dev/null

echo "Refresh complete. Data uploaded to R2; Pages will rebuild and deploy."

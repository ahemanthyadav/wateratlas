#!/usr/bin/env bash
# Full refresh: download, rebuild, check, build the site, smoke-test it.
# Stops at the first failure. Does not publish anything.
#
#   scripts/refresh.sh             re-download every source
#   scripts/refresh.sh --no-fetch  reuse what is already in data/raw/
set -euo pipefail
cd "$(dirname "$0")/.."

fetch_flag="--refresh"
[[ "${1:-}" == "--no-fetch" ]] && fetch_flag=""

echo "== pipeline"
uv run python -m pipeline $fetch_flag

# Countries outside the US (docs/INTERNATIONAL.md). Each writes site/static/v1/intl/<cc>/.
# Every module in pipeline/intl/ is one country.
for f in pipeline/intl/*.py; do
  cc=$(basename "$f" .py)
  [[ "$cc" == "__init__" ]] && continue
  echo "== pipeline: $cc"
  uv run python -m "pipeline.intl.$cc" $fetch_flag
done

echo "== site: type check"
cd site
[[ -d node_modules ]] || npm ci
npm run --silent check

echo "== site: build"
npm run --silent build

echo "== site: smoke test"
port=4174
if curl -fs -o /dev/null "http://127.0.0.1:$port/"; then
  echo "port $port is already in use; stop whatever is serving there and re-run" >&2
  exit 1
fi
# Run vite directly (not through npx) so the PID we kill is the server itself.
node node_modules/vite/bin/vite.js preview --port "$port" --strictPort >/dev/null 2>&1 &
preview=$!
trap 'kill "$preview" 2>/dev/null || true' EXIT
for _ in $(seq 1 30); do
  curl -fs -o /dev/null "http://127.0.0.1:$port/" && break
  sleep 1
done
python3 ../tests/smoke.py "http://127.0.0.1:$port"

echo
echo "Refresh complete. site/build/ is verified and ready to publish (nothing was uploaded)."

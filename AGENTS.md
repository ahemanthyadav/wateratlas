# Water Atlas — agent guide

Water Atlas: a pipeline that pulls public federal drinking-water data into one
DuckDB database and exports versioned data files, plus a statically generated
SvelteKit site that reads them. `README.md` has the source list, table list and
published-file list — keep it current when sources, tables or definitions change.
`docs/ARCHITECTURE.md` has diagrams and design reasons, `docs/DATA.md` the
column-level data dictionary, `docs/OPERATIONS.md` the refresh runbook.
`PLAN.md` is the roadmap with phase status and open owner decisions.

> **Installing or deploying a new application/service?** First follow the
> workspace placement rules in `../../PLACEMENT.md`, which lives outside this
> repo. It says which machine it goes on: pve2 Coolify, the N100's Coolify, or
> the k3s workers. If the file isn't there, ask the owner.

## Rules (never break)

1. **No secrets or real IPs in tracked files.** The site is public on GitHub
   (`git@github.com:ahemanthyadav/wateratlas.git`, branch `main`). `data/`,
   `site/static/v1/`, `site/build/` and `*.duckdb` are git-ignored — never
   commit data, keys or tokens.
2. **The site is not published.** Hosting is an open decision for the owner —
   do not deploy it anywhere without asking. See `PLAN.md` §10.
3. **One topic, one document.** Don't copy content between docs — link to it.
   A new table or published key goes in `docs/DATA.md`; a new pipeline step or
   route type goes in `docs/ARCHITECTURE.md`.
4. **Never print a secret, even indirectly.** When running `psql` against the
   read-only role, never echo/cat the password; read it from the cluster Secret
   at run time.
5. **Published files are the API.** `export.py` writes `site/static/v1/`. The
   site never touches the database. A breaking change to a file's shape means a
   new `/v2/`, not an edit.

## Commands

```bash
# From the repo root
uv sync                                        # install Python deps
uv run python -m pipeline              # fetch -> build -> summarize -> check -> export
uv run python -m pipeline --refresh    # re-downloading every source (~1 GB)
uv run python -m pipeline.check        # data tests (exit 1 on failure)

cd site
npm install
npm run dev                            # dev server, http://127.0.0.1:5173
npm run check                          # svelte-check (types)
npm run build && npm run preview       # static build (~12,900 pages) + serve

# Everything at once: pipeline -> type check -> build -> smoke test (never publishes)
scripts/refresh.sh --no-fetch          # drop --no-fetch to re-download sources
```

## Data refresh from cluster DB

`scripts/psql_cluster.sh` runs `psql` inside the marketdata TimescaleDB pod as
the read-only role and reads credentials from the cluster Secret at run time —
nothing secret is stored here. `scripts/refresh_data.sh` syncs the last stored
month and later ones; the month in progress is never written.

## Topology

This project runs on the workstation, not in the k3s cluster. It does not
deploy images, build CronJobs, or touch the cluster control plane
(minipc/N100) or any worker (pi1/pi2/pi3/tx2/orin1/orin2).

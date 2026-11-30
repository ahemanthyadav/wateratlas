# Water Atlas — plan

Status: written 2026-11-19 from the architecture discussion. **Phases 1 and 2 are
built, and phase 3 is built up to the point of publishing** (same day); see the status
line under each phase. Items marked *(open)* are waiting on an owner decision
(section 10).

## 1. Goal

Track the public water supply of every US county, collect the public data about it
into one database, and publish it as a map that helps people understand their own
water: who supplies it, where it comes from, and what regulators have found.

The owner's direction on growth: launch the site first; add accounts, alerts, an API
and a mobile app **only if people find the site useful**.

## 2. Where it stands

Built and working locally (see `README.md` and `CLAUDE.md`):

- Pipeline: Python + DuckDB, SQL in files, five federal sources, dated snapshots,
  28 data checks, change records. Full rebuild in about 1.5 minutes.
- Database: 434,757 water systems (143,024 active), 5.5M violations, 2M PFAS results,
  44,615 service-area polygons, 3,222 counties.
- Published data: versioned `/v1/` files, service areas as PMTiles, bulk downloads.
- Site: SvelteKit, 12,920 pre-rendered pages (every county and state, 9,626 larger
  utilities); map, search by address / county / utility, utility history, peer
  comparison, contaminant explainers, state tables, installable.
- Not done: hosting, scheduled refresh, analytics accounts, state sources, Spanish.

## 3. Principles

1. **Static first.** The data changes quarterly at most, so pages are pre-built and
   served from a CDN. Visitors never touch a server we run. Traffic will spike when a
   water story is in the news — exactly when a per-request database would fail.
2. **The water system is the primary entity; the county is a roll-up.** People
   experience water through their utility, and county averages hide the difference
   between a city system and a small well system next door.
3. **The exported data files are the API.** Website, future app and future backend all
   read the same versioned files.
4. **Every flag says what it does and does not mean.** A violation on record is not
   "unsafe water"; no record is not "safe". No single safety score or letter grade.
5. **Build for expansion, don't build the expansion.** Make the cheap choices now
   (stable IDs, change records, versioned files) that let alerts and an app slot in.

## 4. Target architecture

```
sources ──fetch──> dated raw snapshots ──normalise──> DuckDB ──summarise──> marts
                                                                  │
                         ┌────────────────────────────────────────┤
                         v                    v                   v
                  /v1/ data files        PMTiles           change records
                  (JSON, Parquet)    (counties, areas)    (per utility, per refresh)
                         │                    │                   │
                         └──────> static site (CDN) <─────────────┘
                                         │
                          later: alerts backend + mobile app
```

### Tech stack

| Layer | Today | Target | Why |
|---|---|---|---|
| Pipeline language | Python (`uv`) | Same | Glue only; DuckDB (C++) does the heavy work |
| Raw data | Latest download, overwritten | Dated, immutable snapshots per source | EPA overwrites its extract each quarter; history needs snapshots |
| Source adapters | Two fetch scripts | One module per source, normalising into a shared schema (system, sample result, violation) | State sources are a long tail of formats |
| Database | DuckDB + spatial | Same, plus published Parquet | Fits batch analytics; the database is itself an open-data product |
| Transformations | SQL in Python strings | SQL files with data tests; dbt-duckdb once there are ~8+ sources | No tests today; silent data errors are the biggest risk |
| Map geometry | 3,222 per-county GeoJSON files | PMTiles built with tippecanoe | National service-area layer at every zoom; removes most small files |
| Front end | Plain JS, no build | SvelteKit, statically generated, TypeScript | Pre-rendered county and utility pages for search traffic; wraps cleanly as an app later |
| Map library | MapLibre GL JS | Same | Runs in browsers and web views |
| Hosting | None | Cloudflare Pages (site) + R2 (tiles, data) (decided 2026-11-26) | Free at this scale, no bandwidth fees on R2 |
| Refresh | Manual | Scheduled rebuild and publish on GitHub Actions (decided 2026-11-26) | SDWIS updates quarterly; the repo will be public |
| Backend | None | None until alerts are wanted | See section 8 |

Rust, Go and Kotlin were considered and set aside for now: there is no long-running
service, and the logic lives in SQL. Rust becomes a good fit for the alerts backend;
Kotlin only for a fully native Android app.

### Choices to make now so later work is cheap

- Publish data under a versioned path (`/v1/`) with a documented shape, keyed by
  stable IDs (PWSID for utilities, FIPS for counties).
- Give every utility and county a permanent URL; these become deep links.
- At each refresh, write a **change record** per utility (new violations, new results,
  resolved issues). Alerts are this list matched against subscribers, and it powers a
  "what changed" view before alerts exist.

## 5. Phases

### Phase 1 — Foundations
*Status: done.* Change records currently contain only "new violation" (taken from
first-reported dates); the other kinds need a second quarterly build to compare with.
- Dated raw snapshots; keep every quarter.
- Data tests: row counts, key uniqueness, known-county spot checks, national totals
  within a tolerance of the previous build.
- Move SQL out of Python strings into files.
- Change records between consecutive snapshots.

### Phase 2 — Utility-first site
*Status: done.* Counties stay GeoJSON (2.8 MB, needed whole for colouring); service
areas are PMTiles. Licence chosen 2026-11-26 (MIT code, CC BY 4.0 data). Not done from
the launch content: a contact address for corrections.
- SvelteKit rebuild; pre-rendered page per county and per utility.
- PMTiles for counties and service areas.
- `/v1/` data files and permanent URLs.
- Launch content (section 6, "before launch").

### Phase 3 — Publish
*Status: built but not deployed.* Installable site, sitemap and an analytics hook
(`VITE_CF_BEACON_TOKEN`) exist. Remaining, all needing the owner: hosting and domain,
scheduled refresh, Search Console and error-tracking accounts, social preview images.
On a host that serves `404.html` with a 404 status, the ~39,700 small utilities that
are not pre-rendered will load for people but be invisible to search engines; decide
between pre-rendering all of them and an SPA-style fallback when hosting is chosen.
- Hosting on Cloudflare Pages + R2 (decided); domain and account still needed.
- Scheduled refresh on GitHub Actions.
- Analytics, error tracking, uptime check (section 7).
- Installable site (progressive web app): home-screen icon, offline for a saved utility.
- Sitemap and social preview images.

### Phase 3b — Make it worth visiting (added 2026-11-19, done)
The first build republished records without a conclusion, and most utility pages had
little to show. Changes:
- Address-first landing page; an address leads straight to that utility's report.
- A three-level bottom line per utility (`act` / `watch` / `ok`), with reasons and gaps.
  This replaces the earlier "no score" stance: three levels tied to specific records
  are explainable; a blended score still is not.
- "What's in the water": a card per contaminant with measured levels against the legal
  limit. Measured levels come from EPA's Six-Year Review 4 (2012–2019) — the only
  national release, and old. Newer levels need state data or annual reports (Phase 4).
- Visual redesign: type, colour tokens, status shown by shape as well as colour.

### Phase 4 — More sources
Scope decided 2026-11-26: all sources — federal, state databases and utility annual
reports.
- State drinking-water databases, one at a time; many states run the same
  "Drinking Water Watch" software.
- Utility annual reports (Consumer Confidence Reports, PDFs): extracted values must be
  labelled as coming from the utility's own report, with the report year, and checked
  against state or federal records where both exist.
- Then the "later" data in section 6.

### Phase 4b — Other countries (started 2026-11-26)
Owner asked for France, Ireland, Denmark and an India district map, after the research in
`reports/India and Europe water data.md`. Rules in `docs/INTERNATIONAL.md`: each country
has its own pipeline, database and `/v1/intl/<cc>/` files; the bottom line rests on test
results (no country has a violations register), with a fourth "no recent tests" state;
India gets context only (groundwater), no bottom line. A summary of the research is at
`/international`.
*Status (2026-11-26): built, checked, in the full build (18,621 pages; 18,745 site files
without `/v1/`, close to the believed 20,000-file Pages limit — trim the French
prerender list first if needed).*
- France: 23,241 supply zones and 34,842 communes, samples 2023 → Sept 2026. Done.
- Ireland: 692 zones, EPA results 2023–2025 loaded (saved by hand: the EPA download has a
  CAPTCHA, so each yearly refresh needs the owner to save the new workbook). Done.
- Denmark: 2,195 waterworks, 98 municipalities. Done.
- India: 731 districts; fluoride, nitrate, uranium, salinity. Arsenic and iron missing
  (cgwb.gov.in unreachable). Done otherwise.

Licences for Ireland and Denmark settled 2026-11-28 (EPA data policy: CC BY 4.0;
Miljøportal: Jupiter CC BY 4.0).
- France: zone outlines are not openly licensed, so there is no French map.

- Later candidates: Spain, Norway, Wallonia, Northern Ireland; re-check Italy and the
  EEA's EU-wide exceedance data in 2027.
- World survey (2026-11-27, `reports/Global drinking water open data.md`): next wave in
  order Taiwan, Ontario, Brazil (licence letter), Spain, Estonia (share-alike decision),
  Slovenia (licence letter), South Korea, Chile, New Zealand, Uruguay; context maps
  possible for Bangladesh and Africa.

### Phase 4c — Second wave of countries (started 2026-11-27, built 2026-11-28)
*Status: all ten built, switched on and in the full build: 14 countries plus the US,
18,733 pages, 18,927 site files without `/v1/` (under the ~20,000 Pages limit because
each country pre-renders only its first 450 pages, `INTL_PRERENDER_MAX`; the rest render
in the browser), `/v1/` is 1.3 GB and goes to R2. Smoke test and a per-country browser
check (home, pre-rendered page, browser-rendered page, map layer) pass.*
After the world survey (`reports/Global drinking water open data.md`) the owner asked for
every country with usable data: Taiwan, Canada (Ontario), Spain, Brazil, Estonia,
Slovenia, South Korea, Chile, New Zealand, Uruguay. Decisions recorded in
`docs/INTERNATIONAL.md` (share-alike allowed per country, regulator verdicts allowed as a
bottom line, no blended scores so Colombia stays out). Shared wiring done: one country
list (`countries.ts`), a standard map file, automatic pre-render/sitemap/refresh pick-up.
Licence questions settled 2026-11-28 from the sources' own documentation, no letters
(owner policy: follow the source's docs and national reuse law, reproduce with
attribution): Brazil CC BY, Slovenia ZDIJZ reuse, Chile CC BY, Ireland EPA CC BY 4.0,
Denmark CC BY 4.0. Evidence in each `docs/intl/<cc>.md`. Rule decisions made 2026-11-28 (owner accepted the recommendations): Ontario orders =
needs attention; Taiwan total bacterial count = indicator; Brazil results >100× the
limit = worth knowing (possible unit error); NZ thresholds as built; Uruguay
bacteria-only bottom line accepted. Recorded in each `docs/intl/<cc>.md`.

### Phase 3d — ZIP and postcode search (2026-11-28, done)
US ZIP codes (Census ZCTA points + utilities' own ZIP lists, combined) and postcodes for
France, Denmark, Spain, Estonia, Slovenia, Taiwan, South Korea, India (PIN) and Ontario
(first 3 characters), in each country's search box and in the main search box. All
looked up in the browser. Not possible with open data: Ireland (Eircode), New Zealand,
Brazil (CEP), Chile. Upgrades waiting on access: India's PIN boundaries (data.gov.in was
down), Denmark's live postnummer data (needs a free Datafordeler key).

### Phase 3c — Redesign (2026-11-27, done)
Calm public-service visual refresh (white pages, one blue, flatter cards, visible focus
ring), a Countries menu grouped by continent, a Menu button on phones, grouped footer,
"Outside the United States" on the home page, map reachable in one click from every page
(`/map#<cc>`).

### Phase 5 — Only if the site is used
- Alerts backend, then the wrapped mobile app (section 8).

## 6. Features

### Before launch
- **Contaminant explainers**: what it is, where it comes from, health effects, what a
  household can do; sourced from EPA and CDC. Written and fact-checked against the
  live EPA/CDC pages on 2026-11-19. Regulatory status to re-check each refresh: the
  lead action level falls to 10 ppb on 2027-11-01, and EPA's May 2026 PFAS proposals
  (2031 deadline; withdrawing three limits) were not final.
- **"What can I do" block** on every utility page: getting the annual report, testing
  a tap for lead, which certified filter types address which contaminant.
- **Utility history**: the full violation timeline (the database has decades; the site
  shows five years).
- **Comparison context**: against similar-sized systems in the state and nationally.
- **"Report an error" link and a corrections policy.**
- **Accessibility**: table alternative to the map, colour-blind-safe palettes,
  keyboard navigation.
- **"Not health advice" notice; open licence** for code (MIT) and data (CC BY 4.0).

### Soon after
- **Private-well guidance**: about 41 million people supply their own water; start
  with a guidance page and state testing programmes.
- **Spanish.**
- **Downloads and embeds**: CSV per county, embeddable map or card.
- **Lead service line counts** from the 2024 inventories — checked 2026-11-19: the
  SDWIS extract has the code table but no table of counts. Needs another source
  (state inventories, or EPA if it publishes them).

### Later, as new sources
- Upstream threats: Superfund sites, industrial dischargers, known PFAS sites.
- Supply as well as quality: US Drought Monitor.
- Demographics: Census income data.

### Deliberately left out
- **Boil-water notices and water rates**: no national public source; poor coverage.
- **A single safety score or grade**: compresses testing gaps, paperwork violations and
  real contamination into one number that reads as a verdict.

## 7. Measurement

"If users find it useful" needs numbers from day one.

| Question | Tool |
|---|---|
| Visitors, page views, referrers | Cloudflare Web Analytics (cookieless) |
| Search impressions, clicks, queries | Google Search Console, Bing Webmaster Tools |
| Real-user page speed | Cloudflare Web Analytics; for exact p95, send `web-vitals` measurements as custom events |
| Feature use: searches, layers, failed lookups | Umami or Plausible, self-hosted (add after launch) |
| Browser errors | Sentry free tier or GlitchTip |
| Uptime | An external checker, not one running at home |

Launch set: Cloudflare Web Analytics, Search Console, Sentry.

**Privacy rule:** never log what is typed into the address box. Record only the
outcome (succeeded and landed in county X, or failed).

## 8. Expansion path

### Scale
Static files on a CDN make visitor count a non-issue. Dependencies to watch:
- **Basemap**: OpenFreeMap is free and donation-funded with no uptime guarantee; at
  scale, host a basemap file on R2.
- **Address lookup**: the Census geocoder has no guarantee either; county search must
  keep working without it.
- **Cloudflare Pages file limit** — *unverified*: believed to be 20,000 files per
  deployment on the free tier. The build is sized for it: about 13,000 files without
  the data. The 55,850 data files (262 MB) are meant for R2 via `VITE_DATA_BASE`.

### Alerts backend
Small by nature: store subscriptions (email or push token + utility ID); after each
refresh, send the matching change records. Load follows subscribers and quarterly
updates, not visitors. Delivery is done by an email provider and the Google/Apple
push services; email volume is the real cost. If it is down, sign-ups pause but the
site keeps working. Options *(deferred until alerts work starts)*: Rust on the pve2 Coolify server behind a
Cloudflare Tunnel (the home connection is CGNAT), or Cloudflare Workers + D1 for
less upkeep.

### Mobile app
| Stage | What | When |
|---|---|---|
| 1 | Installable site (progressive web app) | At launch |
| 2 | Same web code wrapped with Capacitor, with native push | When alerts exist |
| 3 | Fully native (Kotlin, or Kotlin Multiplatform) | Only if the wrapped app feels limiting |

Alerts, backend and app are one piece of work: push notifications are the main reason
for an app, and they need a server. On iPhone, web push only works once the site is
installed to the home screen, which is why stage 2 matters.

## 9. Risks

- **Wrong or misleading data about a named utility.** Mitigation: data tests, source
  links on every figure, corrections policy, careful wording.
- **Federal sources change or disappear.** Mitigation: snapshots of everything fetched.
- **State sources multiply maintenance.** Mitigation: shared schema, one adapter per
  source, add states one at a time.
- **Population estimates are approximate** (see `CLAUDE.md`). Mitigation: label them as
  estimates; prefer utility-level facts over county shares.

## 10. Open decisions

Decided 2026-11-26:
- **Source scope: all.** Federal, state databases and utility annual reports (Phase 4).
- **Public repo; refresh on GitHub Actions.** Repo live at https://github.com/ahemanthyadav/wateratlas (2026-11-29).
- **Alerts backend home: deferred** until alerts work starts (Rust on Coolify, or Workers).

- **Hosting: Cloudflare Pages (site) + R2 (tiles, data).** Recorded in `PLACEMENT.md`.
  Still needed from the owner: the Cloudflare account, a domain, and the go-ahead to
  publish.
- **First audience: residents.**
- **Licence: MIT for code, CC BY 4.0 for data** (owner left the choice to us). See
  `LICENSE` and `DATA-LICENSE.md`.

Nothing is open at the moment except the launch-time items in Phase 3.

# Countries outside the US

Water Atlas started as a US site. These sections add other countries, each from its own
official open data. Research behind the choice of countries:
`reports/India and Europe water data.md` (2026-11-26) and
`reports/Global drinking water open data.md` (world survey, 2026-11-27).

| Code | Country | What the section is | State | Notes |
|---|---|---|---|---|
| `fr` | France | Report per supply zone (UDI) and per commune, from every official tap-water sample | built | `docs/intl/fr.md` |
| `ie` | Ireland | Report per public supply zone, from EPA results and the Remedial Action List | built; licence CC BY 4.0 (EPA policy) | `docs/intl/ie.md` |
| `dk` | Denmark | Report per waterworks, from GEUS Jupiter analyses | built; licence CC BY 4.0 (Miljøportal) | `docs/intl/dk.md` |
| `in` | India | District map of groundwater quality. No per-utility reports | built; arsenic/iron pending | `docs/intl/in.md` |
| `tw` | Taiwan | Report per township (368; plants listed) from the Ministry of Environment's tap samples | built 2026-11-28; data ends Feb 2026; history grows by snapshot | `docs/intl/tw.md` |
| `ca` | Canada (Ontario) | Report per drinking-water system (2,508) and municipality (414) from Ontario's results, incidents, orders and convictions, 2022-25 | built 2026-11-28; orders = needs attention (decided) | `docs/intl/ca.md` |
| `es` | Spain | Report per distribution network (17,285) and municipality (8,212) from SINAC 2023–2024 | built 2026-11-28; 2025 file due ~Jan 2027 | `docs/intl/es.md` |
| `br` | Brazil | Report per water system (18,835 SAA + tested SAC) and município (5,571) from SISAGUA, 2025–Nov 2026 | built 2026-11-28; licence CC BY (dataset records); unit errors → worth knowing | `docs/intl/br.md` |
| `ee` | Estonia | Report per water system (970 in the register) from the Health Board's results | built 2026-11-28; CC BY-SA; 2026 data thin | `docs/intl/ee.md` |
| `si` | Slovenia | Report per supply zone (1,041) from national monitoring (NIJZ/NLZOH) | built 2026-11-28; reuse under ZDIJZ with attribution | `docs/intl/si.md` |
| `kr` | South Korea | Report per treatment plant (437, plant outlet not tap) and per city/county, K-water 2025 file | built 2026-11-28; optional data.go.kr key for more years | `docs/intl/kr.md` |
| `cl` | Chile | Report per urban service area (400) from SISS monthly compliance; comuna map | built 2026-11-28; CC BY as SISS's portal datasets; service→comuna placement partly inferred | `docs/intl/cl.md` |
| `nz` | New Zealand | Report per registered supply (1,595) from Taumata Arowai's 2025 compliance records; 'unknown' shown as 'No compliance reports' | built 2026-11-28; thresholds accepted; yearly hand download | `docs/intl/nz.md` |
| `uy` | Uruguay | Report per town (41 towns ≥10,000 people) from OSE samples; bacteria and appearance only | built 2026-11-28 | `docs/intl/uy.md` |

"Built" sections are in the site build but not published (nothing is). Licence questions are
settled from the sources' own documentation (see "Licences" below); the evidence is in
each country's notes.

### Decisions on the second wave (2026-11-27)

- **Share-alike sources** (Estonia CC BY-SA 3.0): allowed for that country's own files,
  which then carry the share-alike licence; they are never merged into a CC BY download.
- **Regulator verdicts as the bottom line** (New Zealand, Ontario orders): allowed where a
  regulator records non-compliance per supply; it is a record, like the US violations.
- **Blended scores** (Colombia's IRCA index): not used as a bottom line; Colombia stays out.
- **Subnational coverage** (Ontario): the section is "Canada" with its scope stated; other
  provinces can join later under the same code.

## Rules every country section follows

### Separate from the US data

- Each country has its own pipeline module, its own database and its own published
  folder. Nothing in the US pipeline, the US tables or the US `/v1/` files changes.
- Pipeline: `pipeline/intl/<cc>.py` (fetch → build → check → export, one module), SQL in
  `pipeline/sql/intl/<cc>/NN_name.sql` run with `db.run(con, "intl/<cc>/NN_name", …)`.
  Run with `uv run python -m pipeline.intl.<cc>` (`--refresh` re-downloads).
- Data on disk: raw downloads `data/raw/intl/<cc>/`, dated copies
  `data/snapshots/intl-<cc>/<date>/` (reuse `pipeline.fetch.snapshot`), database
  `data/intl/<cc>.duckdb`.
- Published files: `site/static/v1/intl/<cc>/`. New files under `/v1/` are additive; the
  US files' shapes are untouched. Same `clean()` convention as `export.py`: missing key
  means null/false.
- Checks: each module has its own `CHECKS` list (row counts, key uniqueness, a few known
  spot values, status counts within sane bounds). A failed check stops the export.

### Every country publishes these files

- `meta.json`:
  ```json
  {
    "country": "fr", "name": "France", "built": "2026-11-26", "data_through": "2026-09",
    "unit": "supply zone", "units": "supply zones",
    "status_rule": "One paragraph, plain language: how the bottom line is decided.",
    "sources": [{"name": "…", "publisher": "…", "url": "…", "licence": "Licence Ouverte 2.0",
                 "licence_url": "…", "attribution": "…", "retrieved": "2026-11-26"}],
    "counts": {"…": 0}
  }
  ```
- `search.json`: `[{"id": "…", "name": "…", "kind": "zone|commune|waterworks|district", "sub": "region or county"}]`,
  searched in the browser only.
- `prerender.json`: list of site paths to pre-render, **most important first** (the
  country home, then regions/municipalities, then the largest units). Only the first
  `INTL_PRERENDER_MAX` (default 450) are pre-rendered and listed in the sitemap, to keep
  the whole build under Cloudflare Pages' ~20,000-file limit.
  Other pages render in the browser through the `404.html` fallback, like small US
  utilities.
- One JSON file per unit page.

### On the main map

`/map` has a country switch; `Map.svelte` adds a country's layer the first time the view
reaches it (`site/src/lib/intl/regions.ts` holds the colours and expressions). Each
country exports one map file:

| Country | File | Drawn as | Colour |
|---|---|---|---|
| `fr` | `communes.pmtiles` (layer `communes`; Etalab commune outlines, Licence Ouverte) | commune fills | most serious status among the zones serving the commune; light red when only some need attention |
| `ie` | `map.geojson` (Tailte Éireann local authorities, CC BY 4.0) | local authority fills | share of people in zones that need attention |
| `dk` | `map.geojson` (GEUS plant locations) | waterworks points | status |
| `in` | `districts.geojson` (Survey of India via NWIC) | district fills | share of monitoring wells above IS 10500, per substance |

Supply-zone outlines are used nowhere: none is openly licensed. While India's layer is
loaded, the basemap's national and disputed boundary lines are hidden, so India's borders
are drawn only from Survey of India outlines. Clicking a feature opens that country's page.

### Map file for the second wave

Every new country exports `site/static/v1/intl/<cc>/map.geojson` (or `map.pmtiles`,
layer `map`, when the GeoJSON would exceed ~3 MB) so the main map can draw it without
country-specific code:

- Geometry: points (supplies, plants) or polygons (municipalities, districts) in WGS84.
- Properties: `id`, `name`, `status` (`act` / `watch` / `ok` / `unknown`), `href` (the
  site path of the page to open, e.g. `/tw/plant/123`), optional `sub` (one short line for
  the tooltip, e.g. the municipality) and, for polygons that aggregate several supplies,
  `zones` and `zones_act` (the map then draws "some need attention" in light red, as for
  France).
- Boundaries must be openly licensed and credited in `meta.json.sources` ("(map only)").

`site/src/lib/intl/countries.ts` is the one list of countries the site knows (name,
continent, map file, kind); the header menu, footer, `/international`, `/data`, the
map switch, `svelte.config.js` and the sitemap read it.

### Postcode search

Where a country's postcode-to-area data is openly licensed, its pipeline exports
`site/static/v1/intl/<cc>/postcodes.json` and its search box shows
`<PostcodeHits cc="<cc>" {q} bind:matched />` (`site/src/lib/intl/PostcodeHits.svelte`,
helper `postcode.ts`). The lookup runs in the browser; nothing typed is sent anywhere.

```json
{ "name": "code postal", "pattern": "^\\d{5}$", "example": "75011",
  "prefix": 3, "note": "optional sentence shown with results",
  "codes": { "75011": [["/fr/commune/75056", "Paris", "commune"]] } }
```

The main search box (home page and header) also takes these postcodes: each country's
format is copied into `countries.ts` (`postcode`), so `candidates()` in `postcode.ts` can
tell which countries a typed code fits before downloading anything. A 5-digit code is a
US ZIP first; France, Spain, Estonia and South Korea are offered as "Look up … in …" and
load only when picked. Other formats load the matching files at once. A country matching
the whole code (India's 6-digit PIN) outranks one that reads only a prefix (Taiwan);
one place → straight to its page, several → the suggestion list. Nothing is sent to the
address service. Keep `countries.ts` in step when a country's `pattern` changes.

`codes` maps the normalised postcode (uppercase, no spaces or dashes, then `prefix`
characters if set) to the pages it leads to, best first. The source is credited in
`meta.sources` with "(postcode search only)". Countries whose postcodes are proprietary
(Ireland's Eircode, New Zealand, Brazil's CEP, Chile) keep place-name search only.

### Site

- Routes live under `site/src/routes/(content)/<cc>/`: the country home at `/<cc>` and
  unit pages below it, e.g. `/fr/zone/[id]`, `/fr/commune/[code]`. Data loads in
  `+page.ts` with `getJson(fetch, 'intl/<cc>/…')`.
- Per-country code goes in `site/src/lib/intl/<cc>.ts` (types, verdict wording) and
  `site/src/lib/intl/<cc>/` for components. Shared components (`StatusBanner`,
  `StatusIcon`, `StatusChip`) may be reused; shared files are changed only deliberately.
- Search is local: it filters `search.json` in the browser. Nothing a visitor types is
  sent anywhere. No new geocoder.
- Each country home says, in this order: what the section covers, what it does not, how
  the bottom line is decided, the sources and their licences, then the search and the
  headline figures.

### The bottom line outside the US

No country here has a US-style register of legal violations, so the bottom line rests on
**test results**, and every report says so ("a test result, not a legal violation").
Levels are the same shapes and colours as in the US:

- **act** — a recent sample of a health-based parameter failed its legal limit and has
  not been followed by a passing sample, or the regulator lists the supply as needing
  corrective action (Ireland's Remedial Action List).
- **watch** — an older failure inside the window, or a failure of an indicator
  (non-health) parameter only.
- **ok** — tested in the window, and every health-based result met its limit.
- **unknown** — no tests in the window. Never shown as "ok".

The exact rule, window and parameter list are defined once per country, in the header
comment of that country's summary SQL file, and repeated in plain words in
`meta.json.status_rule`. India has no unit-level bottom line.

### Wording and health claims

- The project's content rules apply unchanged: plain language; every flag says what it
  does and does not mean; no scores, grades or rankings; "not tested" is never the same
  as "below the limit"; every measured value shows its date and unit, and the limit it is
  compared with.
- Limits are the country's own legal limits (EU Drinking Water Directive 2020/2184 as
  transposed nationally; IS 10500 for India), quoted from the source.
- No new health-effect statements. Link to the national authority's own page instead.
  The US contaminant explainers (`/contaminants`) describe EPA rules and must not be
  linked as if they applied elsewhere.

### Licences

**When a licence is unclear** (owner decision, 2026-11-28): do not wait for a letter.
Search the source's own documentation, its national open-data portal and the national
reuse law (most countries implement the EU Open Data Directive or an equivalent); follow
what they say, reproduce the data with attribution and a link to the original, and record
the evidence in `docs/intl/<cc>.md` under "Licence resolved". Personal data (addresses,
named private individuals) is still left out.


Each source keeps its own licence, shown on the country home and on `/data`. The site's
own derived tables are CC BY 4.0 only where the source licence allows it. Where the terms
are unclear, publish derived summaries only, with attribution, and record the open
question in that country's `docs/intl/<cc>.md`.

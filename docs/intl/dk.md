# Denmark (`/dk`)

A report for each active public waterworks (almene vandværker, V01 public and V02 private /
consumer-owned) that has drinking-water test results in GEUS's national Jupiter database, and a
page per municipality (kommune) listing the waterworks that stand in it. Rules shared by every
country are in `docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.dk` (steps `fetch build check export`; `--refresh`
re-downloads). The fetch takes about 20 minutes: the WFS answers a 10,000-feature page in ~70 s.

Build of 2026-11-26 (GEUS extract dated 2026-11-27): 2,195 waterworks, 98 municipalities,
89,246 per-substance results, 17,956 group results, 23,762 lead results fetched.

## Sources and licences

| Source | What we use | How it is fetched |
|---|---|---|
| GEUS WFS `https://data.geus.dk/geusmap/ows/25832.jsp`, layer `jupiter_anlaeg_ws` | Plant register: name, municipality, company type (V01/V02), water type, abstraction (m³, year), permit, control programme | GeoJSON, filter `hovedtype = VV`, one request |
| same, `jupiter_anlaegsanalyser` | Latest drinking-water result per plant × substance (~50 substances), last 25 years, with GEUS's status against the limit, peak date and a time-series link | GeoJSON, filter `virktyp_over = VV`, sorted by `id`, `COUNT=10000` pages, one at a time |
| same, `jupiter_grp_anlaegsanalyser` | Same per substance group: pesticides (50), chlorinated solvents (100), PFAS (110, sums 1104, 11012, 11022), trace elements (30), organics (40), microbiology (60), toxins (120) | as above |
| same, `kommunegraenser` | Municipality numbers, names, region numbers (geometry discarded) | one request |
| Jupiter REST `https://data.geus.dk/gw-jupiter/` (PostgREST; documented at `data.geus.dk/tabellerkoder`) | `drwplant.www` (waterworks web site); `pltchemanalysis` + `pltchemsample` for lead (compound 274) | `plantid=in.(…)` / `sampleid=in.(…)` batches of 200, sequential |
| BEK nr 1272 af 31/10/2025, Bilag 1 ([Retsinformation](https://www.retsinformation.dk/eli/lta/2025/1272)) | The legal limits, typed into `02_prepare.sql` | by hand, read 2026-11-26 |

Raw files: `data/raw/intl/dk/*.json` (WFS properties or REST rows, ~120 MB), snapshots in
`data/snapshots/intl-dk/<date>/`. The bulk PCJupiterXL / Dataverse dump is **not** used (custom
terms).

### Licence findings (checked 2026-11-26)

- GEUS metadata records state **CC BY 4.0** for "Analyse af dansk grundvand og drikkevand"
  (`87e83b25-…` and the HVD/INSPIRE record `eb3e268c-de8f-4b94-ab7e-5d1f915c3dbb`) and for "Den
  nationale boringsdatabase (Jupiter)" (`40ee08f7-4ea3-4692-8eb6-ccc05049f068`), whose abstract
  explicitly covers "grund- og drikkevandskemiske analyser, samt information om
  vandindvindingsanlæg".
- **But** the HVD record's distribution links name only the WFS layer `mc_grp_analyse` (groundwater
  intakes, not waterworks), and the WFS GetCapabilities still lists `AccessConstraints:
  http://data.geus.dk/geusmap/terms_20140620.pdf`, GEUS's 2014 terms, which allow own use but
  forbid republishing copies without written consent.
- Reading: the dataset-level licence (CC BY 4.0) is newer and covers this content; the service
  header looks out of date. To be safe the site publishes **derived per-waterworks summaries**
  (latest value per substance, our status), with GEUS attribution and the extract date, as the
  2014 terms also ask. No bulk re-publication of the raw layers.
- **Open question for the owner**: ask jupiter@geus.dk to confirm that the plant-analysis WFS
  layers and the REST tables are covered by the CC BY 4.0 records (and to update the WFS
  AccessConstraints).
- Municipality names come from GEUS's own `kommunegraenser` layer, so no second licence is needed.
  DAWA was not used (being shut down by Klimadatastyrelsen).

## Map

`map.geojson`: one point per waterworks with a page, at the location GEUS gives the plant
(`jupiter_anlaeg_ws` geometry, fetched in EPSG:4326 and kept as `_lon`/`_lat` in
`plants.json`). Properties: `id`, `name`, `status`, `muni`. A point is where the plant is, not
where its water goes.

## Tables (`data/intl/dk.duckdb`)

| Table | One row per | Built by |
|---|---|---|
| `meta_window` | build: built, extract_date, window_start (−5 y), recent_start (−12 mo) | `02_prepare.sql` |
| `param`, `grp` | substance / substance group: English and Danish names, class, limit | `02_prepare.sql` |
| `municipality` | municipality (98; Christiansø, code 411, dropped) | `02_prepare.sql` |
| `result`, `gresult` | waterworks × substance / group: latest value, date, peak date, GEUS status | `02_prepare.sql` |
| `plant` | active V01/V02 plant, with `has_samples` | `02_prepare.sql` |
| `waterworks` | plant with at least one drinking-water result | `02_prepare.sql` |
| `lead_result` | approved drinking-water lead result of a waterworks, with sample-site class | `02_prepare.sql` |
| `finding` | waterworks × substance or group, with level and reason | `03_waterworks_summary.sql` |
| `lead_latest` | waterworks: latest lead result in the window, counts | `03_waterworks_summary.sql` |
| `waterworks_summary` | waterworks: status and the parameters behind it | `03_waterworks_summary.sql` |
| `muni_summary` | municipality: counts per status | `03_waterworks_summary.sql` |
| `postnummer` | postnummer (1,089): number, name | `04_postcodes.sql` |
| `postcode_target` | postnummer × municipality it touches: `at_centre`, `box_share`, `rank` | `04_postcodes.sql` |

## Published files (`site/static/v1/intl/dk/`)

- `meta.json`: shared shape, plus `extract_date`, `window_start`, `recent_start`,
  `pfas_sum_through`, `municipalities[]` (code, name, region, n, act, watch, ok, unknown).
  `counts`: waterworks, municipalities, plants_without_samples, results, group_results, status_*.
- `search.json`: 98 municipalities (`kind: "municipality"`, sub = region) and 2,195 waterworks
  (`kind: "waterworks"`, sub = municipality), largest first.
- `prerender.json`: `/dk`, 98 municipalities, all 2,195 waterworks (2,294 paths; cap
  `PRERENDER_MAX_WATERWORKS = 2300`, largest by abstraction first if it ever grows).
- `waterworks/<plant id>.json`: see `DkWaterworks` in `site/src/lib/intl/dk.ts`. Cards in a fixed
  order (E. coli, nitrate, PFAS, pesticides, arsenic, nickel, fluoride, solvents, TFA, coliforms),
  `lead`, `others` (every other substance on record).
- `municipality/<code>.json`: counts and the waterworks list (`DkMunicipality`).
- `postcodes.json`: postnummer → municipality pages, shared format (see "Postcode search").

34.8 MB in 2,297 files.

## The bottom line

Defined in the header of `pipeline/sql/intl/dk/03_waterworks_summary.sql`, worded in
`meta.json.status_rule` and `dkVerdict()`. In short, with GEUS's own status per waterworks ×
substance ("Aktuelt over kravværdi" = the latest sample is over the limit), a 5-year window and
classes from Bilag 1 of BEK 1272/2025:

- **act**: a health-based substance or group (Bilag 1 a/b: E. coli, nitrate, arsenic, nickel,
  fluoride, boron, chromium, copper, uranium, zinc, benzene, chlorinated solvents, vinyl chloride,
  atrazine, chloridazon; group results pesticides, chlorinated solvents, PFAS sum of 4 and of 22)
  has its latest sample over the limit, taken in the window.
- **watch**: a health-based limit exceeded earlier in the window (peak date) and later samples
  below it; a health-based latest result over the limit but older than the window; a Bilag 1 d
  precautionary parameter (BAM, desphenyl-chloridazon, methyl-desphenyl-chloridazon, TFA) currently
  over; an indicator (Bilag 1 c: coliforms, iron, manganese, ammonium, NVOC, sodium, pH, …) currently
  over and sampled in the last 12 months.
- **ok**: at least one health-based result in the window, none of the above.
- **unknown**: no health-based result in the window.
- Lead never sets the status (no GEUS status for it; mostly tap samples; BEK § 15 stk. 2 puts
  building-plumbing failures on the building owner).

Distribution (build of 2026-11-26): act 41 (1.9 %), watch 313, ok 1,784, unknown 57.
Act reasons: pesticide group 19, uranium 4, arsenic 4, chloroform 4, solvents group 4, fluoride 3,
nickel 2, nitrate 2, PFAS sum of 4 2, boron 1, E. coli 1.

Checks (`CHECKS` in `pipeline/intl/dk.py`) include agreement between GEUS's status and the typed
legal limit for health-based substances: 0 % disagreement both ways in this build.

## Lead, PFAS and tap samples

- **Lead** is not in the WFS layers (the per-substance layer has a fixed list of ~50 compounds).
  It is in the Jupiter tables: 23,762 lead results for these waterworks; after GEUS's own quality
  filters and a drinking-water-control purpose, 10,936 fall in the window, at 1,951 waterworks, 39
  of which had at least one result over 5 µg/l.
- **Tap vs waterworks samples**: the WFS layers do not say where a sample was taken ("ledningsnet
  eller hos forbruger"). The sample table does, through the purpose code (`purpose_desc`): "udtaget
  ved forbrugers taphane uden/med gennemskyl" (tap, unflushed/flushed), "afgang fra vandværket"
  (outlet), "ledningsnet" (network). The lead card uses that code, never the free-text
  `samplesite`, which often contains a street address. Of lead results: 12,557 unflushed tap,
  5,216 flushed tap, 2,630 network, 2,509 outlet, 252 unspecified.
- **PFAS**: present. Group 110 (any single PFAS) and the sums 1104 (PFOA+PFOS+PFNA+PFHxS, limit
  0.002 µg/l), 11012 (old list of 12) and 11022 (22 PFAS, limit 0.10 µg/l). 1,905 waterworks have
  a sum-of-4 result in the window.

## Data quality issues

- **PFAS sums stop in July 2024.** GEUS's group sums 1104/11022 have no result after 2024-07-05,
  while single-substance PFAS (group 110) runs to 2026. Probably the 2024 switch to new compound
  codes ("sum forgrenet og lineær", ScKode 2908–2929) is not mapped into the sums. Over time PFAS
  cards will drift to "not tested in five years" for waterworks that are in fact tested. The page
  says so (`pfas_sum_through`). Fix: compute the sum of 4 ourselves from the REST tables, or ask
  GEUS.
- **Pesticide group results don't name the substance.** A current pesticide-group exceedance is
  treated as act unless a precautionary breakdown product (BAM, DPC, MDPC) at the same waterworks
  has the same value and date (13 explained this way). Most of the 19 remaining are probably other
  non-relevant metabolites (e.g. chlorothalonil-amidsulfonsyre, DMS) that the law classes as
  precautionary; we cannot tell from the group layer. Fix: fetch the pesticide analyses from REST.
- **Chloroform**: GEUS flags at 1 µg/l; the order allows up to 10 µg/l where the chloroform is
  natural (note 11). 4 waterworks are act on chloroform alone at 1.3–3.7 µg/l.
- **GEUS flags "no legal limit" substances** (strontium, barium, methane) against MST's guideline
  values (drikkevandskvalitetskriterier). Shown with "no legal limit", never counted.
- **Conductivity / pH** "over" includes values under a minimum; indicator only.
- **Municipality = where the plant stands**, not where its water goes. København has no
  waterworks with drinking-water samples in its own area (one well field); HOFOR's waterworks
  stand in neighbouring municipalities. 187 registered plants without drinking-water samples are
  mostly well fields (kildepladser), counted but not given pages.
- **No population per waterworks**; abstraction (m³/year) is the only size signal.
- **"Active" status** is GEUS's `aktivstatus`, which GEUS itself says should be taken with caution.
- The extract date (udtraeksdato) can be a day ahead of the build date.
- Some names carry a sub-plant suffix ("…: Vandværket", "- (distribution)") as registered.

## Postcode search

Typing a four-digit postnummer in the `/dk` search box lists the municipality pages it leads
to (`postcodes.json`, `<PostcodeHits>` in `DkSearch.svelte`). The lookup runs in the browser.

**Source.** Klimadatastyrelsen's postnumre as served by DAWA (`/postnumre`): for each
postnummer its name, bounding box, visual centre and every municipality its area touches
(derived by KDS from DAGI Postnummerinddeling and the address register). DAWA closed on
1 October 2026 (`api.dataforsyningen.dk` now answers 403 "RBAC: access denied"), and its
successor, DAGI on Datafordeler (Fildownload / WFS "Postnummerinddeling"), requires a
Datafordeler user and API key. The pipeline therefore uses the last full `/postnumre`
response captured by the Internet Archive on 2026-09-16
(`https://web.archive.org/web/20260916062034id_/https://api.dataforsyningen.dk/postnumre`;
1,089 postnumre, latest change 2026-04-20). Business-only (stormodtager) numbers are not in
it. Municipality outlines for ordering come from GEUS's `kommunegraenser` WFS layer
(fetched with geometry into `municipality_shapes.geojson`, ~60 MB, ~5 min).

**Licence evidence.** Datafordeler, "Vilkår for KDS – Geografiske data", which lists
Danmarks Administrative Geografiske Inddelinger (DAGI)
(https://datafordeler.dk/vejledning/brugervilkaar/kds-geografiske-data/, read 2026-11-28):
"Klimadatastyrelsen – vilkår for brug af frie geografiske data (16.05.2024) — CC BY 4.0
licens gælder for frie geografiske data … Som bruger kan du i henhold til licensen frit
hente, dele og tilpasse frie geografiske data. Du skal kreditere Klimadatastyrelsen på et
passende sted." The archived file is the publisher's own API output, so CC BY 4.0 applies
to it unchanged; it is credited in `meta.sources` ("(postcode search only)").

**Matching.** `04_postcodes.sql` takes DAWA's municipality list per postnummer as the set of
targets (Christiansø, 411, has no page and is dropped). Order: first the municipality whose
outline holds the postnummer's visual centre; then the others by the share of the
postnummer's bounding box their land covers. GEUS serves each municipality as a single
Polygon whose rings mix islands and holes (e.g. Frederiksberg inside København); the SQL
rebuilds it by treating a ring covered by an odd number of larger rings as a hole.

**Match rate.** 1,089 of 1,089 postnumre (100%) lead to at least one page; 1,413 targets;
245 postnumre touch more than one municipality. File: 85 KB (11 KB gzipped).

**Caveats.**
- Postnummer areas include the sea, so for 15% of postnumre (coastal ones) the visual
  centre is offshore and the order falls back to bounding-box land share.
- Bounding-box share is a rough proxy for area and says nothing about where people live:
  2930 Klampenborg lists Lyngby-Taarbæk (Dyrehaven) before Gentofte, where most homes are.
- Leads to municipalities, not waterworks: no open supply-area data maps an address to a
  waterworks, so no waterworks are listed.
- The postnummer list is frozen at the 2026-09-16 capture. To refresh, create a Datafordeler
  API key and switch `_fetch_postcodes` to DAGI Postnummerinddeling (polygons would also
  allow true area shares).

## Refresh

1. `uv run python -m pipeline.intl.dk --refresh` (≈20 min; be polite: one request at a time).
2. Check the printed status counts and that `pfas_sum_through` has moved (or not).
3. Re-read Bilag 1 of the current drinking-water order on Retsinformation; a new BEK number means
   updating `param`/`grp` in `02_prepare.sql`, the `law` link in `site/src/lib/intl/dk.ts`, and the
   source entry in `export()`.
4. `cd site && npm run check`; then the usual site build.

## Open questions

- Written confirmation from GEUS that the plant-analysis WFS layers and REST tables are CC BY 4.0
  (see above).
- Påbud (municipal orders under Vandforsyningsloven § 62) exist in the WFS layer
  `jupiter_paabud_ws` (2,719 rows, mostly small private plants; GEUS warns the code "opdateres
  sjældent, så der kan forekomme datafejl"). Not used. Could become an Ireland-style "act" input
  once checked against waterworks ids and with GEUS's caveat resolved.
- A supply-area or address → waterworks source (municipal vandforsyningsplaner, utilities' own
  maps) does not exist openly; until then lookup stops at the municipality.
- Whether to show municipal web sites (no open list with URLs found).


## Licence resolved (2026-11-28)

Danmarks Miljøportal's Arealdata catalogue lists Jupiter (publisher GEUS) with "Licens: Creative Common - CC BY 4.0" (https://arealdata.miljoeportal.dk/datasets/urn:dmp:ds:boringer-jupiter), matching GEUS's own metadata records. The restrictive "leveringsbetingelser" apply only to PCJupiter extracts, which this pipeline does not use. Open question closed; no letter needed.

Owner policy (2026-11-28): where a source states no clear licence, follow what the source's own documentation, portal and national reuse law say, reproduce the data with attribution, and record the evidence here.

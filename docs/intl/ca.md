# Canada (Ontario) (`/ca`)

A report for each regulated drinking-water system in Ontario (O. Reg. 170/03), built from the
Ministry of the Environment, Conservation and Parks' yearly "Drinking Water Quality and
Enforcement" files: every test result with the provincial standard and the ministry's own
exceedance flag, adverse water quality incidents, orders, convictions and inspections. Systems are
grouped by the municipality they are in. The section is titled "Canada (Ontario)" and says on every
page that other provinces and territories are not covered yet (second-wave decision,
`docs/INTERNATIONAL.md`). Rules shared by every country are in `docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.ca [--refresh] [fetch build check export]` (about 25 s
after the downloads; the downloads are ~135 MB).

## Sources and licences

| Source | Publisher | What we use | Licence | How it is fetched |
|---|---|---|---|---|
| [Drinking Water Quality and Enforcement](https://data.ontario.ca/dataset/drinking-water-quality-and-enforcement) | Ontario Ministry of the Environment, Conservation and Parks (MECP), Ontario Data Catalogue | One English ZIP per fiscal year (April–March); the latest three: test results, AWQI data, DWS orders, convictions, DWS inspections, MRS inspection ratings, lead control strategies | Open Government Licence – Ontario | Automatic. Resource list from the CKAN API (`package_show?id=drinking-water-quality-and-enforcement`), English ZIPs only, saved as `data/raw/intl/ca/fyYYYY-YY-EN.zip` |
| [Municipal Boundary – Lower and Single Tier](https://geohub.lio.gov.on.ca/datasets/municipal-boundary-lower-and-single-tier) (map only) | Ontario Ministry of Natural Resources, Land Information Ontario (LIO) | 414 lower- and single-tier municipalities: MUNID, names, upper tier, outline | Open Government Licence – Ontario (the service's `copyrightText` and the catalogue entry [lower-and-single-tier-municipal-boundaries](https://data.ontario.ca/dataset/lower-and-single-tier-municipal-boundaries)) | Automatic. One query to the LIO ArcGIS MapServer (layer `LIO_Open03/MapServer/14`), GeoJSON in WGS84, simplified by the server (`maxAllowableOffset=0.003`, 4 decimals); 'Water' extents dropped at build |
| [2021 Census Forward Sortation Area Boundary File](https://open.canada.ca/data/en/dataset/ef70dc3b-1069-4037-9bce-61f47e628a1d), cartographic (postcode search only) | Statistics Canada | 520 Ontario forward sortation areas (FSAs): code, outline | Open Government Licence – Canada (catalogue record); Statistics Canada Open Licence on statcan.gc.ca (see Postcode search) | Automatic. One query to Statistics Canada's ArcGIS MapServer (`2021/Cartographic_boundary_files/MapServer/14`, `PRUID = '35'`), GeoJSON in WGS84, simplified like the municipalities; saved as `data/raw/intl/ca/fsa.geojson` |

Snapshots: `data/snapshots/intl-ca/<Last-Modified date>/`. The 2024-25 ZIP was dated
2025-12-18, 2023-24 2025-10-27, 2022-23 2025-10-28 (the ministry re-issues earlier years).

Statistics Canada census-subdivision boundaries were the alternative for the map; their download
server answered 403 (Cloudflare) on 2026-11-28, and the Ontario boundaries carry the same licence
as the main data, so they were used instead.

### Open Government Licence – Ontario (checked 2026-11-28)

<https://www.ontario.ca/page/open-government-licence-ontario>. The dataset's catalogue entry and
its metadata PDF ("Legal Constraints: Shared under the Open Government Licence") both name it.
Key terms, quoted:

> The Information Provider grants you a worldwide, royalty-free, perpetual, non-exclusive licence to
> use the Information, including for commercial purposes, subject to the terms below. You are free
> to: Copy, modify, publish, translate, adapt, distribute or otherwise use the Information in any
> medium, mode or format for any lawful purpose.

> You must, where you do any of the above: Acknowledge the source of the Information by including
> any attribution statement specified by the Information Provider(s) and, where possible, provide a
> link to this licence. If the Information Provider does not provide a specific attribution
> statement, […] you must use the following attribution statement: Contains information licensed
> under the Open Government Licence – Ontario.

> This licence does not grant you any right to use: Personal Information; […] the names, crests,
> logos, or other official symbols of the Information Provider […]

> Non-endorsement: This licence does not grant you any right to use the Information in a way that
> suggests any official status or that the Information Provider endorses you or your use of the
> Information.

What follows for Water Atlas:

- Attribution: `meta.json.sources[].attribution` starts with the required statement and names the
  source; `/ca` links the licence and says the summaries are not endorsed by the Government of
  Ontario. Derived files may be republished (OGL–Ontario is compatible with CC BY 4.0 for the
  site's own derived tables, with this attribution).
- Personal information: the files name the owners of private systems, some of them individuals.
  The owner's name is published only for municipal systems or when it reads as an organisation
  (a list of words such as Inc, Ltd, Association, Church, Board, Township, or a numbered company);
  253 of 2,508 owners are withheld. Operating-authority names, order addressees and lab names
  are not published at all. The heuristic errs on the side of hiding (some organisations are
  hidden too). System names are published as registered, even when they contain a street address.

## Files and window

Window: the three latest fiscal years in the catalogue, **2022-23 to 2024-25** (1 April 2022 to
31 March 2025). "Recent" = the latest fiscal year (from 1 April 2024). The ministry releases a
year about eight months after it ends, so the data is always at least that old; `meta.json`
carries `data_through`.

Workbooks used from each ZIP (matched by file name, columns by header text, because names,
folders and column order change between years): `Test Results YYYY-YY EN.xlsx` (~660,000 rows a
year), `AWQI Data`, `DWS Orders`, `Convictions`, `DWS Inspections`, `MRS Inspection Rating Water
Quality`, and `LeadControlStrategy` (latest year only). Not used: the microcystin results (a
separate, small programme), certification, laboratory files and summary tables.

## Tables (`data/intl/ca.duckdb`)

| Table | Grain | Notes |
|---|---|---|
| `meta_window` | 1 row | built, first/last fiscal year, window_start, recent_start, data_through |
| `category` | 8 rows | O. Reg. 170/03 categories, names, residential flag |
| `result` | one Reg 170/03 test result in the window (1.9 M) | value in the standard's unit (`value_std`), `over` = ministry flag, `health`, `plumbing`, `grp`. Rows with an `ND…` qualifier (no usable result; 2,807) are dropped |
| `awqi`, `orders`, `inspection`, `mrs`, `conviction_raw` | as in the files, typed | school and child-care facilities removed from `awqi` (older files label them SMNRS) |
| `municipality` | 414 | MUNID, title-cased names, tier, upper tier, unioned outline |
| `muni_key`, `place_alias` | name keys | matching keys; ambiguous keys dropped; aliases for renamed/merged places |
| `system` | 2,508 | every Reg 170/03 system in any file in the window |
| `system_muni` | system × municipality | `how` = located / owner |
| `place_unmatched` | place names with no boundary match | must stay near 0 (check) |
| `convictions` | conviction | `dws` when the system name matches exactly one system |
| `lead_strategy` | municipality | latest lead control strategy row, matched by name |
| `failure` | result over the standard | `open`, `param_open` |
| `plumbing_lead` | system | household/building-tap lead: latest fiscal year with any, share over |
| `system_card` | system × group | card values; no row = not tested |
| `system_summary` | system | the bottom line and its inputs (`status`) |
| `municipality_summary` | municipality | counts per status, map colour |
| `meta_counts` | 1 row | headline counts |
| `fsa` | 520 | Ontario forward sortation areas, repaired outline |
| `fsa_muni` | FSA × municipality (1,010) | `share` of the FSA's area, `muni_share`, `rank` (postcode search) |

## Placing systems in municipalities

The test results have no place. `02_place.sql` uses, in order: the "municipal location" column of
the MRS inspection-rating file (municipal residential systems); otherwise the municipality named
most often on the system's AWQIs and orders in the window; plus the owner when the owner is a
lower/single-tier municipal corporation ("VAUGHAN, THE CORPORATION OF THE CITY OF"). Names are
matched on a key that drops "Township of", ", The Corporation of …", punctuation and "and"; nine
aliases cover renamed or merged municipalities (Smith-Ennismore-Lakefield → Selwyn, New Liskeard →
Temiskaming Shores, Michipicoten → Wawa, …) and "Hamilton City" (the bare key "Hamilton" is also
a township and is ambiguous).

**Match rate (build of 2026-11-28, systems with a result in 2024-25):** 651 of 652 municipal
residential systems (99.8 %); 990 of 1,116 residential systems of any kind; 1,634 of 2,362
systems in all (69 %). The unplaced ones are mostly small non-municipal systems (camps, churches,
restaurants) that had no incident or order in three years. All place names in the files match a
boundary (`place_unmatched` = 0). Unplaced systems have pages and are searchable (with the public
health unit as the sub-line) but are not on the map.

Caveat stated on the pages: this is where a system **is**, not the area it serves. A system
located in one municipality may supply its neighbours (regional systems, upper-tier owners), so a
municipality can show no system although its homes are supplied, and a municipality's colour does
not describe every home in it.

## Map

`site/static/v1/intl/ca/map.geojson`: 414 municipality polygons, 2.3 MB, per "Map file for the
second wave": `id` (MUNID), `name`, `status`, `href` (`/ca/municipality/<MUNID>`), `sub` (upper
tier and number of residential systems), `zones` and `zones_act`. Colour = the most serious
status among the **current residential** systems placed there (municipal residential and
non-municipal year-round or seasonal residential); `zones` = their number, `zones_act` = those at
'act'. Municipalities with none are `unknown` (66). Systems serving designated facilities and
other non-residential systems are listed on the municipality page but do not colour the map.
Distribution: act 45, watch 188, ok 115, unknown 66.

## The bottom line (`04_system_summary.sql` is the definition)

Health-based = every parameter printed with a standard except total coliform. Ontario's
O. Reg. 169/03 sets total coliforms at "not detectable" (checked on e-Laws 2026-11-28), but the
site treats them as an indicator, as the EU directive does for the European sections; this is a
deliberate choice and is said on the pages.

- **act**
  - a health-based parameter's latest result in the system (household-tap lead excluded) is
    flagged over the standard: nothing has passed since; or
  - in the latest fiscal year in which the system took lead samples from household/building
    plumbing, more than 1 in 10 were over 10 µg/L (each tap sample describes one building, so
    the set is judged); or
  - the ministry issued an order (Provincial Officer's or Director's) to the system in the
    latest fiscal year — even with no test results, because orders are often about sampling not
    done. This uses the second-wave decision that a regulator's record of non-compliance may
    set the bottom line. The Chief Drinking Water Inspector's 2024-25 report says orders are
    issued "for more serious instances of non-compliance".
- **watch** — an earlier health-based exceedance later passed; any household-tap lead sample
  over 10 µg/L; total coliform found in the latest fiscal year; a boil-water advisory reported as
  an AWQI in the window; an order earlier in the window; a conviction over the system (matched by
  exact name).
- **ok** — tested in the window and none of the above.
- **unknown** — no test result in the window (and no recent order).

Not in the level: other AWQIs (mostly operating events — low chlorine, pressure loss, main
breaks — or sodium above the 20 mg/L reporting level, which is not a standard), inspection
ratings and deficiencies, school and child-care results. All AWQIs, inspections, orders and
convictions are listed on the system page.

THMs and HAAs: their standards are running annual averages of quarterly results (O. Reg. 169/03,
Schedule 2). The status uses only the ministry's flag, which follows that rule (571 single THM
results above 0.1 mg/L, 5 flagged); the card says so.

### Distribution (build of 2026-11-28)

Current systems (a result in 2024-25): act 98, watch 473, ok 1,791 (2,362). All 2,508: act 102,
watch 474, ok 1,873, unknown 59. Reasons for act among current systems: fluoride 65 (natural
fluoride in groundwater, often tested once in several years, so an old result stays "latest"),
an order in 2024-25 11, household-tap lead 8 (e.g. Brantford: 95 of 644 in 2024-25), nitrate 7,
arsenic 3, lead in the system's own water 3. Municipal residential (LMRS + SMRS): act 34,
watch 235, ok 383. Watch is driven mostly by total coliform in 2024-25 (240), past exceedances
(169) and reported boil-water advisories (144).

## Published files (`site/static/v1/intl/ca/`)

- `meta.json` — window, fiscal years, `scope`, `status_rule`, sources, counts, `match` (placement
  rate), `categories`, `act_drivers`, `map`.
- `search.json` — 414 municipalities and 2,508 systems (`kind` municipality | system).
- `prerender.json` — 1,215 paths: `/ca`, all 414 municipalities, all 656 municipal residential
  systems and the 144 other systems with the most results. The rest render in the browser.
- `system/<DWS #>.json` — summary, municipalities, cards, open exceedances, plumbing lead,
  up to 60 exceedances (newest first), AWQIs, orders (with the ministry's summary), convictions
  (with synopsis and fine), inspections.
- `municipality/<MUNID>.json` — counts, systems (brief), lead control strategy.
- `map.geojson` — above.
- `postcodes.json` — postcode search: FSA → municipality pages (see Postcode search), 61 kB.

About 6 MB in 2,925 files.

## Postcode search

The search box on `/ca` accepts an Ontario postal code (`K1A 0B1`, `k1a0b1`, or just `K1A`) and
lists the municipality pages it leads to, from `postcodes.json` (format: `docs/INTERNATIONAL.md`,
"Postcode search"). The lookup runs in the browser; nothing typed is sent anywhere.

**Only the first three characters are used.** Full six-character postal codes and their locations
are Canada Post's proprietary data (sold under licence) and are not used. The first three
characters, the forward sortation area (FSA), are published by Statistics Canada as census
boundaries.

- **Source**: Statistics Canada, 2021 Census Forward Sortation Area Boundary File, cartographic
  version (the lighter one: shoreline-clipped, fewer vertices), read from the ArcGIS REST service
  that the open.canada.ca record lists
  (`https://geo.statcan.gc.ca/geo_wa/rest/services/2021/Cartographic_boundary_files/MapServer/14`,
  layer `FSA - lfsa000b21s_e`), Ontario only (`PRUID = '35'`, 520 FSAs, all starting K, L, M, N
  or P), simplified by the server to ~300 m. The www12.statcan.gc.ca download page answers 403 (a
  JavaScript security check) to scripts; the REST service does not.
- **Licence evidence (checked 2026-11-28)**:
  - The Open Government Portal record "2021 Census - Boundary files"
    (<https://open.canada.ca/data/en/dataset/ef70dc3b-1069-4037-9bce-61f47e628a1d>, publisher
    Statistics Canada) has `license_id: ca-ogl-lgo`, "Open Government Licence - Canada"
    (<https://open.canada.ca/en/open-government-licence-canada>), and lists the REST service above
    as one of its resources.
  - Statistics Canada's own terms for data on its site, the Statistics Canada Open Licence
    (<https://www.statcan.gc.ca/en/terms-conditions/open-licence>): "Statistics Canada grants you a
    worldwide, royalty-free, non-exclusive licence to: use, reproduce, publish, freely distribute,
    or sell the Information; use, reproduce, publish, freely distribute, or sell Value-added
    Products". Its attribution clause for value-added products: "Adapted from Statistics Canada,
    name of product, reference date. This does not constitute an endorsement by Statistics Canada
    of this product."
  - The layer's own metadata: "The 2021 Census Forward Sortation Area Boundary File depicts the
    boundaries of 1,643 census forward sortation areas (CFSAs) (identified by the first three
    characters of the postal code) derived from postal codes captured from the 2021 Census of
    Population questionnaires."; `copyrightText`: "Government of Canada; Statistics Canada;
    Statistical Geomatics Centre".
  - What follows: the FSA → municipality table is a value-added product; `meta.json.sources` carries
    the Statistics Canada wording above ("Adapted from Statistics Canada, 2021 Census Forward
    Sortation Area Boundary File, 2021. This does not constitute an endorsement …") and links the
    OGL–Canada. No outlines are republished, only codes and links. No Statistics Canada or
    Government of Canada logo is used.
- **Matching** (`06_postcode.sql`): each FSA is intersected with the 414 municipal outlines.
  A municipality is listed when it holds at least 2 % of the FSA's area, or the FSA covers at
  least 25 % of the municipality, and the largest overlap is always listed; at most 8 per FSA,
  largest share of the FSA's land first. The note on each link gives that share ("most of this
  area" from 90 %). Some simplified FSA outlines come back from the server with a reversed ring;
  `ST_MakeValid` repairs them (`ST_Buffer(geom, 0)` empties them).
- **Match rate** (build of 2026-11-28): 519 of 520 FSAs lead to at least one municipality
  (1,010 rows in `fsa_muni`; 373 FSAs lead to one municipality only, 40 to five or more, and 18
  northern or rural FSAs overlap more than 8, of which only the 8 largest are listed). The one without is
  `P0Y` (unorganized territory near the Manitoba border, outside every municipality), which shows
  "No area is known".
- **Caveats**: the order is by land area, not people. Rural FSAs (second character `0`, e.g.
  `K0A`, `P0V`) are large and list several municipalities, and in the north the share inside any
  municipality is small (unorganized territory and First Nations reserves are not municipalities
  here). Some urban FSAs include a large rural fringe: `N4K` is Owen Sound, but Meaford and
  Georgian Bluffs hold more of its land and come first. FSAs are the 2021 census version; Canada
  Post creates and retires FSAs over time, so a new one shows "No area is known". A municipality
  page lists the systems located there, not necessarily the one serving a given address.

## Known data-quality issues

- No place on test results (above). Convictions name the system but give no number: 9 of 13 match
  exactly; the others are kept off system pages.
- Older AWQI files label school and child-care facilities as SMNRS; those (DWS numbers with
  Reg 243/07 results) are removed.
- The AWQI "date resolved" is often blank; blank is shown as "not recorded", never as "open".
- Orders carry a status of "Served" or "Escalated" only; the file does not say when an order was
  complied with, so a recent order counts as 'act' for the following fiscal year regardless.
- Fluoride is tested rarely at small groundwater systems, so an exceedance from 2022 can remain the
  latest result for the whole window.
- System names come in two forms (upper case in results, mixed case in inspections); the mixed
  form is shown when available, sometimes with odd capitals ("City Of Toronto …").
- No population per system or municipality; counts on `/ca` are of systems, not people.
- No PFAS parameter in the results.

## Refresh

1. `uv run python -m pipeline.intl.ca --refresh` when a new fiscal year appears in the catalogue
   (usually November/December). The window moves to the newest three years and the oldest ZIP is
   deleted. A changed resource URL re-downloads that year automatically.
2. Check the `place_unmatched` table (the check allows up to 25): add aliases to
   `02_place.sql` for renamed municipalities.
3. Re-read the licence page and the column headers if a load step fails ("no column for …").

## Open questions / owner actions

- **Menu and map registration**: `countries.ts` already has a `ca` entry with
  `map: intl/ca/map.geojson`, `kind: 'fill'`, `on: false`. Turning it on (and checking that the
  generic fill layer reads `zones`/`zones_act` for "some need attention") is a shared-file change.
- **Orders as 'act' for a whole year** is a judgement; the owner may prefer orders to set
  'watch' only, or to count only Director's orders. One line in `04_system_summary.sql`.
- **Total coliform as an indicator** departs from Ontario's own standard; confirm.
- **Owner-name filter** (personal information): confirm the approach, or drop owner names for all
  non-municipal systems.
- **Schools and child-care lead** (70,445 results at 7,789 facilities, 818 with a result over
  10 µg/L) is left out; it could become a separate layer.
- Other provinces: Nova Scotia and Manitoba have open boil-water-advisory data that could become
  an advisory layer later (see `reports/Global drinking water open data.md`).


## Owner decision (2026-11-28)

Ministry orders issued in the latest year set **Needs attention**; total coliform found sets **Worth knowing** (accepted as built).

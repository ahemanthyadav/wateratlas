# Ireland (`/ie`)

A report for each of Uisce Éireann's 692 public water supply zones (about 4.3 million people),
built from the EPA's Remedial Action List and, when loaded, the EPA's yearly regulatory
monitoring results. Rules shared by every country are in `docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.ie` (`--refresh` re-downloads the open sources).

## Sources and licences

| Source | Publisher | What we use | Licence | How it is fetched |
|---|---|---|---|---|
| [Water Supply Zones](https://www.water.ie/open-data) (`Q1-2026-Public-Water-Supply-Zone-Information.xlsx`) | Uisce Éireann | Zone code (EDEN), name, local authority, water resource zone, population (as of 27 March 2026) | CC BY 4.0 with five attribution statements | Automatic. The open-data page links a Widen viewer URL; the file is under `/content/<id>/original/` |
| [Remedial Action List](https://www.epa.ie/our-services/compliance--enforcement/drinking-water/remedial-action-list/) | EPA | Listed supplies, reasons, action programme, due date | CC BY 4.0 ([data.gov.ie listing](https://data.gov.ie/dataset/environmental-protection-agency-remedial-action-list): "license_title: Creative Commons Attribution 4.0") | Automatic. WFS layer `EPA:DW_RAL` on gis.epa.ie; the list date ("Q4 2025") is read from the EPA page's download link |
| [Drinking Water Monitoring Results and Water Supply Details for Ireland – Year NNNN](https://eparesearch.epa.ie/safer/resourcelisting.jsp?oID=10206&username=EPA%20Drinking%20Water) | EPA, SAFER-Data | Every regulatory result and the exceedance list | Not an open licence (below) | **By hand**: behind a CAPTCHA. Save the yearly `.xlsx` files into `data/raw/intl/ie/epa/` |

Attribution text for each source is in `meta.json.sources` and shown on `/ie`.

### The EPA results: what the terms say (checked 2026-11-26)

On the dataset page ([2025](https://eparesearch.epa.ie/safer/iso19115/display?isoID=20267)),
"Limitations on the use of this Resource":

> Any attached datasets, data files, or information objects can be downloaded for further use in
> scientific applications under the condition that the source is properly quoted and cited in
> published papers, journals, websites, presentations, books, etc. Before downloading, users must
> agree to the "Conditions of Download and Access" from SAFER-Data.

The "Conditions of Download and Access" (download page) are acceptance of the
[data download disclaimer](https://eparesearch.epa.ie/safer/information/dataDisclaimer.jsp) (no
warranty; "use proper citation … on any materials (digital or printed) in which this information
appears"), and: "In the event of the download datasets, data, or information resources being used
in a journal article or other means of publication the original authors should be informed of this
usage and an appropriate acknowledgement or citation is included".

The download step then shows a CAPTCHA, explained as: "To prevent web-crawlers and web-bots from
downloading publicly available datasets and storing these datasets on other servers on the
Internet we are implementing a simple verification procedure."

The EPA website [terms of use](https://www.epa.ie/footer/termsofuse/) say "you will not copy,
reproduce, alter, modify, or create derivative works from the Website"; SAFER-Data is not in their
schedule of covered sites, but the intent is similar. The datasets are **not** listed on
data.gov.ie (where other EPA datasets, including the Remedial Action List, are CC BY 4.0).

Reading: citation-based use "in scientific applications" that mentions websites, but no grant to
republish the data, and an explicit wish that the files are not stored on other servers. That is
not clear permission, so Water Atlas follows the fallback in `docs/INTERNATIONAL.md`:

- **Published**: per zone and parameter, derived summaries only: sampling dates in the window,
  number that failed, first/last test date, latest failure, latest pass, the highest failing value
  with its date, unit and limit, and the state. No sample-level rows, no bulk download.
- `PUBLISH_VALUES` in `pipeline/intl/ie.py` turns off the highest failing value in one place if
  the EPA objects to it.
- The pipeline does not automate the download (CAPTCHA); the owner saves the files by hand.

## Map

`map.geojson`: the 31 local authorities (Tailte Éireann, National Statutory Boundaries 2026,
CC BY 4.0), fetched from its ArcGIS service generalised to ~200 m and merged per council
(islands come as separate parts). Properties: `id` (the county slug), `name`, `pop`, `zones`,
`zones_act`, `act_pct` = share of people on public supplies in zones that need attention.

## Tables (`data/intl/ie.duckdb`)

| Table | One row per | Built by |
|---|---|---|
| `ie_zone` | public supply zone | `01_zone.sql` |
| `ie_ral` | Remedial Action List entry | `02_ral.sql` |
| `ie_sample` | result line in the EPA workbooks (public zones only) | `03_sample.sql` + `ie.py` (`load_results`) |
| `ie_param_class` | parameter name → group | `04_param.sql` |
| `ie_result` | zone × parameter × sampling date in the window | `04_param.sql` |
| `ie_zone_param` | zone × parameter: counts, dates, worst value, state | `04_param.sql` |
| `ie_zone_summary` | zone: RAL entry, counts, status | `05_zone_summary.sql` |
| `meta` | key → value (results loaded, window, population date, RAL list) | `ie.py` |

## Published files (`site/static/v1/intl/ie/`)

- `meta.json`: the shared shape, plus `results_loaded`, `window_start`, `recent_start`,
  `results_through`, `pop_asof`, `ral_list`, `groups` (card order). `counts`: `zones`, `people`,
  `ral`, zones and people per status (`act`, `people_act`, …), `zones_tested`, `result_days`.
- `search.json`: zones (`kind: "zone"`, `sub`: local authority) and the 31 local authority areas
  (`kind: "county"`, id = slug).
- `prerender.json`: `/ie`, 31 `/ie/county/<slug>`, 692 `/ie/zone/<code>` (724 paths).
- `zone/<code>.json`: zone, local authority, population, `status`, `ral` (name, reasons, action,
  due, pop), `params[]` (see `IeParam` in `site/src/lib/intl/ie.ts`).
- `county/<slug>.json`: a local authority area with its zones and counts per status.
- `overview.json`: the local authority table and the Remedial Action List, for the home page.

## The bottom line

Defined in the header of `pipeline/sql/intl/ie/05_zone_summary.sql` (parameter groups in
`04_param.sql`) and worded in `meta.json.status_rule`:

- **act**: on the current Remedial Action List, or a health-based parameter failed in the last
  12 months of results and no later result for that parameter in the zone passed.
- **watch**: a health-based failure earlier in the three-year window or one followed by a pass,
  or an indicator-only failure.
- **ok**: tested in the window, nothing above.
- **unknown**: no result in the window, or the results are not loaded.

"Recent" is the 12 months before the latest sample date in the loaded files (not today's date);
the window is the three calendar years ending with the latest file. Health-based = microbiological
and chemical parameters with a legal limit (S.I. 99/2023 Schedule 1 Tables A and B); indicator =
Table C, whose values are "solely for monitoring purposes" (Regulation 6(3)). The classification is by parameter name (regex in `04_param.sql`), plus "any parameter with
a 0.1 µg/l limit is a pesticide".

### Distribution in this build (2026-11-27)

EPA results 2023–2025 loaded (499,654 public-zone result lines, 2023-01-02 → 2025-12-23):
act 81 zones (558,459 people: 35 from the Remedial Action List, 48 from an unresolved
health-parameter failure — mostly trihalomethanes 21 and lead 20), watch 399 (3,514,677),
ok 209 (262,314), unknown 3 (1,258). Lead failures in 2025: 27 zones, matching the EPA's
2025 report.

## Quality issues and caveats

- **EPA results parser** was written before the real files were available and then run on
  them (2023, 2024, 2025 workbooks, saved by hand on 2026-11-27). The 2025 file lists private
  supplies first, so the zone-code column is detected from both `PUB` and `PRI` codes; only
  public zones are loaded. `ie.py` finds the header row, the zone-code
  column (by its values, `NNNNPUBNNNN`), parameter, date, result, unit, limit and any pass/fail
  column by header text, and treats any sheet with "exceed" in its name as the exceedance list. It
  was checked against a synthetic workbook only. If a real file is not recognised it stops with
  the headers it found; adjust `_load_sheet`. Check the per-sheet log line it prints.
- Results below a detection limit ("<0.5") are kept as text; they never count as failures unless
  the workbook flags them.
- Several samples on one day are one "sampling date"; a date fails if any sample that day failed.
- Lead failures often reflect one building's plumbing. The page says so, but the rule still makes
  an unresolved lead failure "act".
- The RAL WFS layer has no "as of" field; the list date is read from the EPA page's link. The
  data.gov.ie metadata says "updated 2020-07-24", but the layer had the 35 supplies of the Q4 2025
  list (matches the EPA 2025 report, Appendix A).
- Population: Uisce Éireann's (27 March 2026) differs slightly from the RAL's own figures; the
  page shows the Uisce Éireann figure and the RAL figure in the RAL detail.
- Zone names are Uisce Éireann's internal ones ("DCC ZONE 1 BALLYMORE", "SD_ZONE2"), so search by
  place name works only where the zone is named after the town.
- No zone boundaries, so no map and no address lookup. Group water schemes and private supplies
  are not covered.
- One zone code can sit under a different local authority's prefix (e.g. `1500PUB1008` in
  Carlow); the local authority comes from Uisce Éireann's file, not the code.

## Refresh

1. Download the latest three EPA yearly workbooks by hand from SAFER-Data (link above) into
   `data/raw/intl/ie/epa/`; remove older years. A new year appears around July.
2. `uv run python -m pipeline.intl.ie --refresh` (re-downloads zones and the RAL; snapshots under
   `data/snapshots/intl-ie/<date>/`).
3. Read the check output. With results loaded, the spot check compares zones with a lead failure
   in the latest year with the EPA's annual report (27 in 2025).
4. The RAL changes twice a year; zones change rarely (the file is dated per quarter).

## Open questions

1. **EPA results licence.** Ask the EPA (info@epa.ie, the dataset contact "EPA Drinking Water
   Team") whether Water Atlas may publish (a) the derived per-zone summaries now published, (b)
   individual results. The download conditions also ask users to inform the EPA when the data is
   used in a publication: that should be done before the site goes public. Until there is an
   answer, keep derived summaries only.
2. Ask whether the EPA can publish the results on data.gov.ie (as it does the RAL), which would
   remove the CAPTCHA and the licence question together.
3. Boil water notices: Uisce Éireann's live notices are not open data; the EPA's annual report
   (Appendix E) lists notices in force during the year, but only as a PDF.
4. Zone boundaries: not found as open data. Without them there is no map or address search.
5. PFAS monitoring is required from 12 January 2026 (S.I. 99/2023, transitional provisions), so PFAS results will first appear in the 2026 file
   (published around July 2027).


## Licence resolved (2026-11-28)

EPA data usage policy (https://gis.epa.ie/ContactUs/Policy): "Data that is produced directly by the EPA is free for use under the conditions of Creative Commons Attribution license 4.0." Irish government open-data policy and SI 376/2021 (Open Data Directive) make CC BY 4.0 the default for public data. The SAFER download page's "scientific applications" wording is superseded by this general policy for our purposes. Results are still shown as per-zone summaries; sample-level data stays on SAFER-Data.

Owner policy (2026-11-28): where a source states no clear licence, follow what the source's own documentation, portal and national reuse law say, reproduce the data with attribution, and record the evidence here.

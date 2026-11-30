# India (`/in`): groundwater quality by district

A **context atlas**, not a "check your water" tool. For each Survey of India district it shows how many
Central Ground Water Board (CGWB) monitoring wells were tested for fluoride, nitrate, uranium and
salinity (TDS), and how many were above the IS 10500 limits. There are no per-utility reports and no
act / watch / ok bottom line (see "Why no bottom line" below). Rules shared with the other countries
are in `docs/INTERNATIONAL.md`.

Pipeline: `uv run python -m pipeline.intl.in_ [--refresh] [fetch|build|check|export ...]`
(the module is called `in_` because `in` is a Python keyword). SQL: `pipeline/sql/intl/in/`.
Site: `site/src/routes/(content)/in/`, `site/src/lib/intl/in.ts`, `site/src/lib/intl/in/`.
Needs poppler's `pdftotext` (with `-tsv`, poppler ≥ 21) on the build machine.

## Sources and licences

| Source | Used for | Licence / terms |
|---|---|---|
| CGWB, *Ground Water Quality Data – 2022* (`final_nhs-wq_pre_2022_compressed.pdf`, "Ground Water Quality of Unconfined Aquifers, CGWB, 2022") and *– 2019* (`WQ-2019-WebSiteUP.pdf`), listed on <https://cgwb.gov.in/en/ground-water-quality> | One row per monitoring well (pre-monsoon), with coordinates and lab results | CGWB website copyright policy, below |
| NWIC, *District Boundary* ("District NWIC", SHP), <https://nwdp.nwic.gov.in/en/dataset/district-boundary>; `src_agency` = Survey of India (SOI), keyed by LGD district code | District polygons, names, LGD codes; state outlines (dissolved) | NWDP copyright policy, below; CKAN licence field "Other (Open)" |
| BIS, IS 10500:2012 *Drinking Water — Specification* (Second Revision) with Amendments 1 (June 2015), 2 (Sept 2018), 3 (Feb 2021), 4 (2021) | Limit values (facts) | The standard is copyright BIS and is not redistributed; only limit values are quoted |
| Department of Posts, *All India Pincode Directory* on data.gov.in (`pincode.csv`) | PIN code search only (see "PIN code search") | Government Open Data License – India (GODL-India) |

**CGWB copyright policy** (<https://cgwb.gov.in/en/website-policies>, read via the Internet Archive
capture of 2026-09-18 because cgwb.gov.in was unreachable):

> Material featured on this site belongs to Central Ground Water Board, DoWR, RD & GR, Ministry of Jal
> shakti, Govt of India and the same may be reproduced free of charge in any format or media without
> requiring specific permission subject to the facts that the materials are being reproduced accurately
> and not being used in a derogatory manner or in a misleading context. Wherever the materials are being
> published/issued to others, the source must be prominently acknowledged/declared. However, the
> permission to reproduce the materials does not extend to those materials on this site which are
> explicitly identified as being the copyright of a third party. Authorization to reproduce such
> materials shall be obtained from the copyright holders concerned.

**NWDP copyright policy** (<https://nwdp.nwic.gov.in/footer/copyrightPolicy>, read live 2026-11-26):

> Material featured on this site may be reproduced free of charge in any format or media without
> requiring specific permission. This is subject to the material being reproduced accurately and not
> being used in a derogatory manner or in a misleading context. Where the material is being published or
> issued to others, the source must be prominently acknowledged. However, the permission to reproduce
> this material does not extend to any material on this site, which is explicitly identified as being
> the copyright of a third party. Authorization to reproduce such material must be obtained from the
> copyright holders concerned.

Neither is a named open licence, and neither is GODL-India. The published files are derived district
summaries with attribution ("Source: Central Ground Water Board, Ministry of Jal Shakti, Government of
India"; "District boundaries: Survey of India, via the National Water Data Portal (NWIC)"). They should
**not** be relabelled CC BY 4.0. Well-level rows are not published.

**Boundaries and India's borders.** The polygons are Survey of India's, so the outline follows SoI's
depiction (it includes Mirpur and Muzaffarabad, `dtcode` 999, kept on the map without a page). The map
deliberately has **no street basemap**: OpenStreetMap-based tiles draw India's borders differently.

### IS 10500 limits used (mg/L)

| Parameter | Acceptable | Permissible (no alternate source) | Where in IS 10500 |
|---|---|---|---|
| Fluoride (as F) | 1.0 | 1.5 | Table 2 (x) |
| Nitrate (as NO3) | 45 | No relaxation | Table 2 (xvi) |
| Total arsenic (as As) | 0.01 | No relaxation | Table 3 (x); 2012 text said 0.05, Amendment 1 (2015) substituted "No relaxation" |
| Iron (as Fe) | 1.0 | No relaxation | Table 2 (xii); 2012 text said 0.3, Amendment 1 (2015) substituted 1.0 |
| Uranium | 0.03 | No relaxation | Table 3 (xiii), added by Amendment 3 (Feb 2021) |
| Total dissolved solids | 500 | 2 000 | Table 1 (vi) |

Read from: the 2012 text (public.resource.org copy, <https://law.resource.org/pub/in/bis/S06/is.10500.2012.pdf>),
the Amendment 1 and Amendment 3 sheets (copies found by web search), and the Ministry of Jal Shakti's
extract of the current limits (PIB, 21 Jul 2022, <https://www.pib.gov.in/PressReleasePage.aspx?PRID=1843385>).
bis.gov.in returned 403 / empty replies; its `DrinWatIS10500.pdf` (Wayback 2026-08-29) holds only the
foreword. EC has no IS 10500 limit, so salinity uses TDS.

## Not used, and why

- **NWDP "Ground Water Quality (Manual – Chemical Parameters), CGWB"** per-state CSVs (1961–2025, licence
  "Other (Open)"). Evaluated in full (174,635 rows) and rejected: *Fluoride*, *Nitrate N* and *Potassium*
  are empty in every row of every state; every 2018 arsenic value (7,484 rows, incl. West Bengal) is
  exactly `0`; uranium mixes mg/L and µg/L under a "mg/L" heading; after 2021 only a fraction of wells
  is present (2,522 rows for 2023 against 15,259 wells in CGWB's report). Worth reporting to NWIC.
- **CGWB Ground Water Quality Data 2024 and 2023** (`CGWB_GWQ_2024.pdf`, `final_nhs-wq_pre_2023_compressed.pdf`).
  They are the latest years and the only ones with **arsenic and iron**. cgwb.gov.in timed out on every
  attempt from this machine (about 30 minutes of retries over HTTP and HTTPS on 2026-11-26), and the
  Internet Archive has no copy. Both are listed in `CGWB_FILES`; `fetch` tries them on every run and the
  build picks them up automatically (the column parser reads the headings, including unit hints such as
  "ppb"). Until then the map shows arsenic and iron as "no data".
- **Rural tap coverage (JJM).** District-level figures exist only on the JJM dashboard / IMIS, which has no
  reuse licence. data.gov.in (GODL-India) has only a few state-specific district tables copied from
  parliamentary answers (e.g. Uttar Pradesh and Karnataka, July 2024) and per-block "as on date" resources;
  there is no national district table, and data.gov.in returned HTTP 503 / timeouts during the build. Left out.
- **JJM Functionality Assessment 2024**: district figures are in PDF state reports only; no machine-readable,
  licensed copy found. Left out.
- **JJM WQMIS** village test results: dashboards without a licence; not scraped. The site links to the JJM
  village page instead.

## On the main map

`/map` reuses `districts.geojson` and `states.geojson`. While the India layer is loaded the
basemap's national and disputed boundary lines are hidden, so India's borders come only from
the Survey of India outlines.

## Tables (`data/intl/in.duckdb`)

| Table | Grain | Notes |
|---|---|---|
| `district` | SoI polygon | `code` = LGD district code without leading zeros (`x-<name>` for the two 999 polygons), `state_code` (LGD), `has_page`, `geom` (EPSG:4326) |
| `raw_row` | parsed PDF row | as printed, all text (`data/intl/in/cgwb_<year>.csv`) |
| `sample` | well × year | pre-monsoon only; `lat`/`lon` cleaned; `point_code`, `name_code`, `district_code`, `match` |
| `result` | sample × parameter | `kind` = value / below_dl / placeholder / unreadable; `value` and `dl` in mg/L |
| `district_param`, `state_param`, `national_param` | area × parameter × year | `n_tested`, `n_over`, `n_over_acc`, `n_below_dl`, `pct`, `max_value` |
| `param` | parameter | limits and `map_year` |
| `source_file`, `unit_factor`, `meta` | build info | which URL each year came from, unit conversions; `pin_*` keys: where the PIN directory came from |
| `post_office` | DoP post office | `pin`, printed `district`/`state`, cleaned `lat`/`lon`, `swapped`, `shared_point` |
| `office_district` | post office | `point_code`, `name_code`, `district_code`, `match` (`name` / `point`) |
| `pin_district` | PIN × district | `offices`, `share`, `rank`; only the targets published in `postcodes.json` |

## Metric definitions (the spec is the header of each SQL file)

- **Tested**: the published table has a laboratory result for that well: a number, or a below-detection
  entry (`BDL`, `ND`, `Nil`, `<x` with x at or under the acceptable limit). Blank or `-` cells are *not
  tested* and never count as below the limit.
- **Over (`n_over`)**: above the permissible limit where IS 10500 has one (fluoride, TDS), otherwise above
  the acceptable limit (no relaxation). This is the level above which "the sources will have to be
  rejected". `n_over_acc` (above the acceptable limit) is also published for fluoride and TDS.
- **Share** = `n_over / n_tested`. Shown with the counts everywhere; many districts have under 20 wells.
- **Map year** per parameter = latest loaded year with at least 5,000 wells tested nationally (so the map
  compares districts within one sampling round): fluoride, nitrate, uranium 2022; TDS 2019 (the 2022 file
  has TDS for few states). District pages also show the earlier loaded year.
- **Placeholder zeros**: a year × printed state × parameter group with ≥ 5 entries of which ≥ 95 % are
  exactly 0 is treated as *not analysed*. In 2022 this hits uranium in 11 states (Punjab, Rajasthan,
  Haryana, Uttar Pradesh, Odisha, Kerala, Uttarakhand, Tripura, Meghalaya, Arunachal Pradesh, Nagaland:
  4,403 wells), states where CGWB's own reports find uranium above 30 ppb. District pages say so.
- **Units**: as printed, mg/L, except uranium headed `U_ppb_` (converted ×0.001). Nitrate is as NO3.

## District matching and match rate

27,159 well-samples (2019: 13,559; 2022: 13,600). Coordinates usable for 99.7 % (Odisha 2019 prints DMS
text in the location column; it is parsed; swapped lat/lon are swapped back).

| Method | Well-samples |
|---|---|
| Point in SoI polygon, polygon state = printed state (`point`; incl. nearest district within 0.05° for coastal/border points) | 26,814 (98.7 %) |
| Printed district name within printed state (`name`) | 225 (0.8 %) |
| Point in a polygon of a different state, name unresolved (`point_other_state`) | 92 (0.3 %) |
| Unmatched | 28 (0.1 %) |

**Match rate 99.9 %.** Where both are known, polygon and printed name agree for 90.1 %; almost all
disagreements are CGWB printing the parent district of a newer one (Medak → Siddipet / Sangareddy,
Villupuram → Kallakurichi, Thane → Palghar), so the coordinates win.

## PIN code search

The search box on `/in` also takes a 6-digit PIN code and lists the district page(s) it leads to
(`postcodes.json`, format in `docs/INTERNATIONAL.md`, "Postcode search"; the lookup runs in the browser).
Every result carries the note that district figures come from groundwater monitoring wells: context for
the area, not a test of anyone's tap water.

**Source.** Department of Posts (Ministry of Communications), *All India Pincode Directory*, catalog
<https://www.data.gov.in/catalog/all-india-pincode-directory>; file
`https://www.data.gov.in/files/ogdpv2dms/s3fs-public/dataurl03122020/pincode.csv` (157,126 post offices,
19,300 PIN codes, 157,123 / 19,297 after dropping the Army Postal Service range; columns CircleName … OfficeName, Pincode, OfficeType, Delivery, District, StateName,
Latitude, Longitude). The path says it was uploaded on 3 Dec 2020; the file carries no date of its own.

**Licence evidence.**
- The catalog page (Internet Archive capture 2019-12-13 of the URL above) reads: "All india Pincode
  Directory contains all the pin-code list across India with geocodes … Released Under: National Data
  Sharing and Accessibility Policy (NDSAP) Contributor: Ministry of Communications Department of Posts".
  Every data.gov.in page (capture 2024-09-21) says: "The content published on data.gov.in is owned by the
  respective Ministry/State/Department/Organization and licensed under the Government Open Data License -
  India" (<https://www.data.gov.in/Godl>).
- GODL-India (MeitY Gazette notification F.No. 8(2)/2013-EG-I, 10 Feb 2017,
  <https://www.data.gov.in/sites/default/files/Gazette_Notification_OGDL.pdf>), section 3: "all users are
  provided a worldwide, royalty-free, non-exclusive license to use, adapt, publish (either in original, or
  in adapted and/or derivative forms), translate, display, add value, and create derivative works
  (including products and services), for all lawful commercial and non-commercial purposes". Section 4(a):
  "The user must acknowledge the provider, source, and license of data by explicitly publishing the
  attribution statement, including the DOI …, or the URL … of the data concerned." `meta.json` carries the
  section-5 attribution statement and the file URL.

**Where the file came from.** data.gov.in answered every request from this machine with HTTP 503 (Akamai)
or 403 "Access Denied" on 2026-11-28 (half an hour of retries; api.data.gov.in refused connections). The
build therefore used the Internet Archive's capture of the **same official file URL** (2025-02-21,
`…/web/20250221041734id_/…`), recorded in `meta.json` (`file_url`, `vintage`; no `official_url` flag).
`fetch` tries the official URL first on every run. AIKosh (IndiaAI) lists the boundary dataset but only
links back to data.gov.in.

**Not used: the PIN code boundary GeoJSON** (*All India Pincode Boundary Geo JSON*, 19,312 polygons,
`dataurl02052025/All_India_pincode_Boundary-19312.geojson`, same publisher and licence). It is the better
source (area shares instead of post office counts) but data.gov.in was unreachable and the Internet
Archive holds only the redirect, not the file. Unofficial copies (GitHub, bharatlas, Esri India) were not
used. Swap it in when data.gov.in answers: place each PIN polygon's area in the SoI districts.

**How PIN codes are matched** (`05_pincode.sql`, spec in its header):
1. Each post office takes the district its directory row prints (DoP's own record), matched by name
   within the printed state to a Survey of India district (same normalisation and state aliases as the
   wells, plus district aliases in the SQL: renamed districts — Warangal Rural/Urban → Warangal /
   Hanumakonda, Hoshangabad → Narmadapuram, Firozepur, Sikkim's East/North/South/West District — and
   districts created after the SoI map from a single parent, which lead to the parent's page —
   Hnahthial → Lunglei, Khawzawl → Champhai, Noklak → Tuensang, Mayiladuthurai → Nagapattinam,
   Malerkotla → Sangrur).
2. If the name still does not resolve, the office's point is used — only if it lies in the printed
   state. Points outside India's bounding box are swapped or dropped; a point shared by offices of 3+ PIN
   codes (16,432 offices: division headquarters used as stand-ins) is dropped. With the aliases above no
   office in the current file needs its point; the step is there for names a refresh brings in.
3. A PIN code leads to every district with ≥ 10 % of its delivery post offices (all offices if it has no
   delivery office), largest first, at most 4.

**Match rate.** Offices placed: 99.98 % (all by printed name; the 30 not placed are Saitual, Mizoram,
carved from two districts, with no usable points). PIN codes with at least one district: 19,297 of
19,297 (100 %); 95.5 % lead to one district, 840 to two, 30 to three. Where an office has both a usable
point and a resolved name, they agree for 87.3 % — the rest are mostly rough points near district lines
(e.g. Murshidabad offices plotted in Birbhum), which is why the name is preferred.
`postcodes.json`: 1.17 MB (about 90 KB gzipped).

**Caveats.**
- Share of post offices is a proxy for share of people or area; a PIN with one town office and several
  village branch offices in another district lists the village district first.
- The DoP list sometimes prints the parent of a district created later that the SoI map already has
  (e.g. Villupuram for Kallakurichi): those PINs lead to the parent district's page.
- The directory is a 2020-era list; PINs created since are "No area is known".
- Army Postal Service PINs (9xxxxx) are left out (the directory's three such rows include a
  "TEST OFFICE" at 999999); they show "No area is known".

## Published files (`site/static/v1/intl/in/`)

`meta.json` (status_rule, sources, limits, national figures, counts), `search.json` (731 districts + 36
states), `prerender.json` (`/in` + 731 district pages), `districts.geojson` (1.8 MB; simplified 0.006°,
3 decimals; properties `code`, `name`, `st`, `page`, and per parameter `<key>_pct`, `<key>_n`,
`<key>_over` for the map year; missing keys = not tested), `states.geojson` (0.3 MB), `district/<code>.json`,
`postcodes.json` (PIN code → district pages, 1.2 MB).

## Data quality issues

- The source is a PDF export of a spreadsheet. The parser assigns words to columns by header position;
  non-numeric words go only to text columns. Checks: 0 unreadable values, plausible medians, national
  shares close to CGWB's published ones (nitrate 22.5 % in 2022 vs CGWB 19.8 % for 2023; fluoride 6.8 % vs 9.0 %).
- The 2022 file lacks arsenic and iron and has TDS only for some states; the 2019 file lacks arsenic,
  iron and uranium. Delhi, Himachal Pradesh, Manipur, most of Arunachal Pradesh, Nagaland and Mizoram have
  no 2022 wells (17 % of districts have no 2022 fluoride result).
- The SoI district file predates some reorganisations (e.g. Andhra Pradesh has 13 districts, not 26).
  New districts' wells fall inside the older polygon.
- Monitoring wells tap shallow aquifers and are sampled once a year; they are not drinking-water sources.

## Refresh

1. `uv run python -m pipeline.intl.in_ --refresh` (re-downloads; existing raw files are otherwise reused).
2. When a new CGWB yearly file appears on <https://cgwb.gov.in/en/ground-water-quality>, add it to
   `CGWB_FILES` (official URL first). Check the parse report ("not in this file: …") and the checks.
3. Re-check the IS 10500 amendment list on BIS's standard page.

## Open questions (for the owner)

- Neither CGWB's nor NWDP's terms are a named open licence. Confirm with CGWB / NWIC whether derived
  district tables may be offered as a bulk download, and under what label.
- Ask NWIC to fix the NWDP CSVs (empty fluoride/nitrate, zero arsenic, mixed uranium units) — they would
  be a much better source than PDFs.
- Get the 2023 and 2024 CGWB files from a network that can reach cgwb.gov.in (arsenic for West Bengal,
  Bihar and Uttar Pradesh depends on them).
- PIN code search uses the DoP post office directory (via an Internet Archive capture of the official
  file). Re-fetch from data.gov.in from a network it answers, and consider the PIN boundary GeoJSON.

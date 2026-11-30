# Data dictionary

Every table in `data/water.duckdb` and every file under `site/static/v1/`.
Definitions of the derived metrics live in the header comments of
`pipeline/sql/summarize/*.sql`; this document mirrors them. If the two ever
disagree, the SQL is right and this file needs fixing.

## Identifiers

| Id | Example | Meaning |
|---|---|---|
| `pwsid` | `MI0002310` | EPA public water system id, 9 characters. Stable for the life of a system. Two letters = primacy state; ids starting with digits or `NN` are tribal or EPA-run systems with the state FIPS in characters 3–4. |
| `fips` | `26049` | Census county code, 5 digits = 2-digit state + 3-digit county. Connecticut uses the nine planning regions (`091xx`), not the eight former counties. |
| `sdwis_quarter` | `2026Q3` | The EPA extract a build came from. |

## Vocabulary

| Term | Definition |
|---|---|
| Community water system (CWS) | Serves the same homes year-round. The only type counted in county figures and the only type with its own page. |
| NTNCWS / TNCWS | Non-transient non-community (schools, workplaces) / transient (campgrounds, restaurants). Listed per county only. |
| Recent | The five years ending at the extract quarter (`meta.recent_since` to `meta.sdwis_asof`). |
| Limit exceedance | Violation with category `MCL` or `MRDL`: something measured over a legal maximum. |
| Health-based violation | SDWIS `IS_HEALTH_BASED_IND`, **excluding** violation code `2E` (the October 2024 lead-service-line inventory deadline). Limit exceedances plus treatment-technique failures. |
| Open | Violation status `Unaddressed` or `Addressed`: not yet returned to compliance. |
| PB90 | 90th-percentile lead result of a utility's tap sampling round. Action level 0.015 mg/L (15 ppb). |
| Status | The bottom line per system: `act` (open health-based violation, or lead above the action level), `watch` (health-based violation in the recent window, or PFAS over), `ok` (neither). |
| Measured level | Average and highest result of routine tests for one analyte in one year, from EPA's Six-Year Review 4 (2012–2019). Non-detects count as zero. Context only; never sets a status. |
| PFAS over | Any single PFOA or PFOS result above 0.004 µg/L (4 ppt). A finding, not a legal violation. PFHxS, PFNA and HFPO-DA (10 ppt each) are shown per chemical but not flagged. |
| Surface water | Primary source code `SW`, `SWP`, `GU` or `GUP`. |
| Size class (`pop_cat`) | 1 ≤500 people · 2 501–3,300 · 3 3,301–10,000 · 4 10,001–100,000 · 5 >100,000. |

## Base tables (loaded by `sql/build/`)

### `county` — 3,222 rows
| Column | Type | Notes |
|---|---|---|
| `fips` | text | Key |
| `state_fips`, `state`, `state_name` | text | `06`, `CA`, `California` |
| `name`, `full_name` | text | `Genesee`, `Genesee County` |
| `population` | int | Census 2024 estimate. NULL for Puerto Rico. |
| `land_m2` | int | Land area |
| `geom` | geometry | 1:20m cartographic boundary, NAD83 lon/lat |

### `water_system` — 434,757 rows (143,024 active)
| Column | Type | Notes |
|---|---|---|
| `pwsid` | text | Key |
| `name` | text | Upper case as reported |
| `type` | text | `CWS`, `NTNCWS`, `TNCWS` |
| `activity`, `is_active` | text, bool | `A` = active. Most queries want `is_active`. |
| `state` | text | Derived from the PWSID (see Identifiers). NULL for territories without county shapes. |
| `primacy_agency`, `epa_region` | text | Regulator |
| `primary_source` | text | `GW`, `GWP`, `SW`, `SWP`, `GU`, `GUP` (P = purchased) |
| `owner_type` | text | `L` local, `P` private, `F` federal, `S` state, `N` tribal, `M` public/private |
| `population_served` | int | Self-reported; includes wholesale and seasonal customers |
| `pop_cat` | text | Size class 1–5 |
| `service_connections` | int | |
| `is_wholesaler`, `is_school_or_daycare` | bool | |
| `org_name`, `phone`, `email`, `mail_city`, `mail_state`, `mail_zip` | text | Administrative contact. `mail_state` is a mailing address, **not** where the system is. |
| `deactivation_date`, `first_reported`, `last_reported` | date | |
| `sdwis_quarter` | text | |

### `system_county` — 405,510 rows
Which counties each system serves. See `ARCHITECTURE.md` §3 for how it is built.

| Column | Type | Notes |
|---|---|---|
| `pwsid`, `fips` | text | Key |
| `source` | text | `sdwis` (EPA lists it), `boundary` (found from the polygon), `both` |
| `area_share` | double | Share of the system's mapped area inside this county. NULL without a polygon. |
| `county_cover` | double | Share of the county covered by the system's area. NULL without a polygon. |
| `pop_share` | double | Estimated share of the system's population in this county. Sums to 1 per system. |

### `service_area` — 44,615 rows
| Column | Type | Notes |
|---|---|---|
| `pwsid` | text | A handful of systems have more than one row |
| `name` | text | |
| `provider_type`, `method`, `verification` | text | Whether the shape came from the utility or state, or was modelled by EPA |
| `geom` | geometry | Generalised to ~50 m, repaired with a zero buffer |

### `violation` — 5,548,512 rows
One row per violation (the raw file is violation × enforcement action).

| Column | Type | Notes |
|---|---|---|
| `pwsid`, `violation_id` | text | Key |
| `violation_code` | text | Kind of violation; names in `ref_code` (`VIOLATION_CODE`). `2E` = lead-line inventory. |
| `category` | text | `MCL`, `MRDL`, `TT`, `MR`, `MON`, `RPT`, `Other` |
| `is_health_based` | bool | EPA's flag, **including** `2E` — filter it out as the summaries do |
| `contaminant_code` | text | Contaminant or rule; names in `ref_code` (`CONTAMINANT_CODE`) |
| `rule_code`, `rule_family_code` | text | |
| `status` | text | `Resolved`, `Archived`, `Addressed`, `Unaddressed` |
| `is_major`, `public_notification_tier` | bool, text | |
| `measure`, `unit`, `federal_mcl` | double, text, text | The exceeding value and the limit, when reported |
| `begin_date`, `end_date` | date | Period of non-compliance. Old records contain placeholder dates. |
| `returned_to_compliance_date` | date | |
| `first_reported` | date | When EPA first received it; drives "new this quarter" |
| `enforcement_actions`, `formal_enforcement_actions`, `last_enforcement_date` | int, int, date | |

### `facility` — 1,562,433 rows
Wells, intakes, plants, tanks and purchase connections.

| Column | Notes |
|---|---|
| `pwsid`, `facility_id`, `name` | |
| `type` | `WL` well, `IN` intake, `SP` spring, `TP` treatment plant, `CC` consecutive connection, … (`ref_code` `FACILITY_TYPE_CODE`) |
| `is_active`, `is_source`, `is_source_treated` | |
| `water_type`, `availability` | `GW`/`SW`/`GU`; permanent, seasonal, emergency |
| `seller_pwsid`, `seller_name` | The utility this connection buys from |

### `lead_copper_sample` — 939,373 rows
| Column | Notes |
|---|---|
| `pwsid`, `sample_id` | |
| `contaminant` | `PB90` or `CU90` |
| `start_date`, `end_date` | Sampling period. Some `end_date` values are years in the future (source errors). |
| `sign`, `measure`, `unit` | mg/L |

### `ucmr5_result` — 1,991,977 rows
| Column | Notes |
|---|---|
| `pwsid`, `facility_id`, `facility_name`, `sample_point_id`, `sample_point_type`, `sample_id` | |
| `collection_date` | 2023 onward |
| `contaminant` | 29 PFAS plus `lithium` |
| `mrl`, `unit` | Minimum reporting level, µg/L |
| `sign`, `value`, `detected` | `value` is NULL below the reporting level; `detected` = sign is `=` |

### `measured_level` — 1,587,265 rows
| Column | Notes |
|---|---|
| `pwsid`, `analyte`, `year` | Key. `analyte` is a key in the `analyte` table; `year` is 2012–2019. |
| `n`, `n_detect` | Samples that year; samples with a detection above zero |
| `avg_value` | Mean of all samples, non-detects as zero, in the analyte's display unit |
| `max_value` | Highest detected sample; NULL when nothing was detected |

### `analyte` — 8 rows
`code` (SDWIS), `key`, `slug` (explainer and quality-panel group), `name`, `unit`
(display), `divisor` (source unit ÷ divisor = display unit), `limit_value` (legal
limit in the display unit). Arsenic, nitrate, fluoride, TTHM, HAA5, radium,
uranium, alpha particles.

### `zcta` — 33,791 rows

Census Gazetteer 2024 ZIP Code Tabulation Areas: `zip`, `lat`, `lon` (interior point), `aland`. Used only for ZIP search. PO-box-only ZIPs have no ZCTA.

### Smaller tables
| Table | Rows | Columns |
|---|---|---|
| `system_area` | 166,730 | `pwsid`, `area_type` (`CT` city, `ZC` ZIP, `TR` tribal, `IR`), `city`, `zip`, `state`, `tribal_code` |
| `system_zip` | 38,555 | `pwsid`, `zip`, `source` (`ucmr5` or `sdwis`) |
| `usgs_water_use_2015` | 3,223 | `fips`, `total_pop`, `public_supply_pop`, `public_supply_gw_pop`, `public_supply_sw_pop`, `self_supplied_pop`, `public_supply_*_mgd`, `domestic_gal_per_person_day` |
| `ref_code` | 2,376 | `value_type`, `code`, `description` — every SDWIS code list |
| `state` | 52 | `state_fips`, `state` |

## Derived tables (`sql/summarize/`)

### `system_summary` — one row per active system (143,024)
| Column | Definition |
|---|---|
| `n_counties`, `main_fips` | Counties served; the one with the largest `pop_share` |
| `viol5_n` | All violations beginning in the recent window |
| `hb5_n` | Health-based violations in the recent window |
| `mcl5_n` | Limit exceedances in the recent window (always ≤ `hb5_n`) |
| `hb_all_n`, `hb_last_date` | Health-based violations ever; the latest one's start date |
| `open_n`, `open_hb_n` | Open violations, all and health-based |
| `pb90_latest`, `pb90_date` | Latest lead result in the recent window (mg/L) and its date |
| `pb90_max5` | Highest lead result in the recent window |
| `lead_over` | `pb90_latest` > 0.015 mg/L |
| `pfas_tested` | Has any UCMR 5 PFAS result. False = not in the testing round. |
| `pfas_detected` | Any PFAS found at or above its reporting level |
| `pfoa_max`, `pfos_max`, `pfas_last_date` | µg/L; latest collection date |
| `pfas_over` | PFOA or PFOS maximum > 0.004 µg/L |
| `status` | `act` / `watch` / `ok` — see Vocabulary |

### `county_summary` — one row per county (3,222)
Community systems only. Columns ending `_pop_pct` weight each system by
`population_served × pop_share` and are estimates.

| Column | Definition |
|---|---|
| `fips`, `state`, `state_name`, `name`, `full_name`, `population` | From `county` |
| `n_cws`, `n_noncommunity` | Active systems serving the county, by type |
| `cws_pop` | Estimated people on community water (can exceed `population`) |
| `surface_pct` | Share of `cws_pop` on surface-water systems |
| `act_systems`, `act_pop_pct`, `watch_systems` | Systems by status; share of people on `act` systems |
| `mcl5_systems`, `mcl5_pop_pct` | Systems with a recent limit exceedance; share of people on them |
| `hb5_systems`, `hb5_violations`, `hb5_pop_pct` | Same for health-based violations, plus the violation count |
| `open_hb_systems`, `open_hb_pop_pct` | Systems with an open health-based violation |
| `lead_tested_systems`, `lead_over_systems`, `lead_over_pop_pct`, `pb90_max` | Lead |
| `pfas_tested_systems`, `pfas_detected_systems`, `pfas_over_systems` | PFAS counts |
| `pfas_over_pop_pct` | Share of people **on tested systems** who are on a `pfas_over` one. NULL when none tested. |
| `private_well_pct` | USGS 2015 self-supplied population ÷ total population |
| `gal_per_person_day` | USGS 2015 domestic use per person on public supply |

### `peer_group` — 261 rows
Community systems grouped by `state` × `pop_cat`; `state = 'US'` is the national
row for each size class.

| Column | Definition |
|---|---|
| `n` | Systems in the group |
| `mcl5_pct`, `hb5_pct` | Share of the group's systems with a recent exceedance / health-based violation |
| `lead_tested`, `lead_over_pct`, `pb90_median_ppb` | Among systems with a recent lead result |
| `pfas_tested`, `pfas_over_pct` | Among tested systems |

### `change` — 36,828 rows this quarter
| Column | Definition |
|---|---|
| `pwsid` | |
| `kind` | `new_violation` (first reported after the previous quarter ended); `lead_over`, `pfas_over`, `resolved` (differences from the previous build; empty until a second quarterly build exists) |
| `date` | First-reported date, sample date, or the extract date |
| `health_based` | For `new_violation`: health-based and not `2E` |
| `ref`, `what`, `detail` | Violation id; contaminant or rule name; kind of violation |

### `meta`
`built`, `sdwis_quarter`, `sdwis_asof`, `recent_since`, `changes_since`,
`compared_with`, `ucmr5_through`, `lead_action_level_mg_l`, `pfoa_pfos_limit_ug_l`.

## Published files (`site/static/v1/`)

- `index/zips.json` — `{ "48502": [lon, lat, [pwsid, …]] }`: the ZCTA interior point (null when the ZIP has no ZCTA) and the community systems that report serving the ZIP (`system_zip`, SDWIS + UCMR 5), largest first. Read only in the browser.


Written by `pipeline/export.py`; TypeScript shapes in `site/src/lib/types.ts`.

**Contract:** keys with `null`, `false`, empty-string or empty-list values are
omitted. Readers treat a missing key as null/false. Zero is kept. A change that
would break a reader goes in a new `/v2/`.

| File | Shape |
|---|---|
| `meta.json` | The `meta` table plus `national` totals |
| `counties.geojson` | FeatureCollection; `id` = numeric FIPS; `properties` = every `county_summary` column |
| `states.geojson` | State outlines; `properties.state` |
| `tiles/areas.pmtiles` | Layer `areas`, zoom 4–11, properties `pwsid`, `name`. Needs HTTP range requests. |
| `county/<fips>.json` | `{ county, systems[] }` — community systems, largest first |
| `county/<fips>.other.json` | `[system…]` — non-community systems |
| `system/<pwsid>.json` | Community systems only; see below |
| `state/<ST>.json` | `{ state, name, counties[] }` |
| `index/counties.json` | `[[fips, "Name, ST", population]…]`, largest first |
| `index/systems.json` | `[[pwsid, name, state, mainCounty, population]…]`, largest first |
| `index/prerender.json` | `{ counties[], states[], systems[] }` — pages to pre-render |
| `changes/latest.json` | `{ since, through, items[] }` — up to 500 new health-based violations, largest utilities first |
| `download/{counties,water_systems,system_county}.{csv,parquet}` | Bulk tables |

### System entry in a county file
`pwsid`, `name`, `type`, `src`, `owner`, `pop`, `pop_here` (estimated people in
this county), `conns`, `wholesale`, `school`, `phone`, `n_counties`, `viol5_n`,
`status`, `hb5_n`, `mcl5_n`, `open_n`, `open_hb_n`, `pb90_ppb`, `pb90_date`, `lead_over`,
`pfas_tested`, `pfas_detected`, `pfas_over`, `mapped` (has a service-area
shape), `viols[]` (recent or open, up to 8), `pfas[]`, `buys_from[]` (names).

### `system/<pwsid>.json`
Everything above except `pop_here`, plus:

| Key | Contents |
|---|---|
| `state`, `pop_cat`, `city`, `hb_all_n`, `pfas_last_date` | |
| `quality[]` | The "what's in the water" panel, one row per contaminant group: `k` (explainer slug, or `other`), `label`, `state` (`act` / `watch` / `ok` / `unknown`), `n` / `open` / `last` (recent violations in the group), `detected` (PFAS count), `names[]`, and `levels[]` |
| `quality[].levels[]` | `name`, `unit`, `limit`, `v` (the value), `vmax`, `basis` (`latest` single result, `average` of `n` tests in year `when`, `highest` sample), `when`, `n`, `hits`, `trend[]` (`{y, v}` yearly averages) |
| `counties[]` | `{ fips, name, state, share }`, largest share first |
| `viols[]` | Up to 150 health-based violations, newest first: `what`, `kind`, `cat`, `code`, `status`, `date`, `fixed`, `paperwork` (code 2E), `new` |
| `by_year[]` | `{ y, hb, other }` — every violation since 1990 by start year |
| `lead[]` | `{ d, ppb }` — up to 60 PB90 results, oldest first |
| `pfas[]` | `{ c, max_ppt, hits, n, limit_ppt, over }` per detected chemical |
| `buys_from[]`, `sells_to[]`, `sells_to_n` | `{ pwsid, name, pop, page }`; `page` = that system has its own page |
| `sources` | `{ wells, intakes, springs }` — counts of active sources |
| `zips[]` | Up to 60 ZIP codes |
| `bbox` | `[west, south, east, north]` of the service area; absent when unmapped |
| `changes[]` | `{ kind, date, hb, what, detail }` for this extract |
| `peers` | `{ state, us }` — the `peer_group` rows for this system's size class |

## Other countries

Tables and published files for France, Ireland, Denmark and India are documented per
country in `docs/intl/<cc>.md`; the shared file shapes (`meta.json`, `search.json`,
`prerender.json`) are in `docs/INTERNATIONAL.md`.

## Known limits of the data

- States report to EPA with delays; recent quarters are incomplete.
- Measured levels end in 2019 and cover about 86% of active community systems; some states and many small systems are missing.
- No violation on record can mean little testing, not clean water.
- Populations are self-reported and can be years old.
- Service-area shapes are partly modelled; 5,311 active community systems have none.
- UCMR 5 covers systems serving 3,300 people or more and a sample of 800 smaller ones; most small systems have no PFAS result.
- Private wells (roughly one resident in eight) appear nowhere in these sources.
- Territories other than Puerto Rico have systems but no county shapes.

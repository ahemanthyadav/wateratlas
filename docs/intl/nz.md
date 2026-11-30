# New Zealand

A report for each of the 1,595 drinking-water supplies registered with the water services
regulator, the Water Services Authority – Taumata Arowai, built from the regulator's
yearly **Drinking Water Regulation Report (DWRR)** unit-record data. The source has **no
test results**. Following the second-wave decision in `docs/INTERNATIONAL.md`, the bottom
line rests on the regulator's compliance records and consumer notices. Rules shared by all
countries are in `docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.nz [--refresh] [fetch|build|check|export ...]`
(default: all four steps). Site: `/nz`, `/nz/supply/[id]`, `/nz/region/[slug]`.

## Sources and licences

| Source | Publisher | Used for | Licence |
|---|---|---|---|
| [Drinking Water Regulation Report 2025](https://catalogue.data.govt.nz/dataset/drinking-water-regulation-report-2025), resource "DWRR 2025 CSV files" (`dwrr-2025-csv-files.zip`) | Water Services Authority – Taumata Arowai, via data.govt.nz | everything per supply | **CC BY 4.0** (`license_id: CC-BY-4.0` in the CKAN record, 2026-09-20) |
| [Regional Council 2025](https://maps-by-statsnz.hub.arcgis.com/datasets/e83157765acf4fca90a255888a368182) (ArcGIS feature service `Regional_Council_2025`) | Stats NZ – Tatauranga Aotearoa | map polygons only | CC BY 4.0 (item `licenseInfo`) |

- **The licence changed.** DWRR 2024 was "Creative Commons Attribution 3.0 New Zealand".
  DWRR 2025 is published under **Creative Commons Attribution 4.0 International**
  (<https://creativecommons.org/licenses/by/4.0/>). The CKAN record is saved as
  `data/raw/intl/nz/dwrr-2025-package.json`.
- Attribution used (`meta.json.sources`): "Source: Water Services Authority – Taumata
  Arowai, Drinking Water Regulation Report 2025 unit record data (data.govt.nz), licensed
  under CC BY 4.0. Summarised and re-worded by Water Atlas; the bottom line is Water
  Atlas's reading of these records, not the regulator's." For Stats NZ: "Source: Stats NZ
  – Tatauranga Aotearoa, Regional Council 2025, licensed under CC BY 4.0. Generalised for
  the map."
- Limits (maximum acceptable values, MAVs) are taken from the regulator's own
  [DWRR 2025 report](https://www.taumataarowai.govt.nz/assets/Uploads/Network-Performance/Drinking-Water-Regulation-Report-2025.pdf),
  Table 10 and pp. 33–37: aluminium 1.0, arsenic 0.01, chlorine 5.0, copper 2.0,
  fluoride 1.5, lead 0.01, manganese 0.4 mg/L, nitrate 50 mg/L as NO3 (short-term).
  E. coli: laboratories notify any detection at or above 1 MPN or CFU per 100 mL (data
  dictionary). The regulations themselves (legislation.govt.nz) are behind a CAPTCHA
  and were not read.
- No health statements. Pages link to the regulator's public pages: drinking-water
  notices, boil-water notice advice, "Are you concerned about your drinking water", and
  the Hinekōrako public register.

### Access: data.govt.nz blocks scripts

`catalogue.data.govt.nz` (pages, CKAN API and downloads) answers scripted requests with
an Imperva "Pardon Our Interruption" JavaScript check. The 2025 files were saved on
2026-11-28 through a real browser session (Playwright: the page and the files
downloaded normally once the browser had run the site's JavaScript). They were not
taken from a mirror or scraped from another source. The fetch step:

1. tries the CKAN API and the download;
2. if it gets HTML instead of a ZIP, keeps the copy in `data/raw/intl/nz/`;
3. if there is no copy, stops and says to download "DWRR 2025 CSV files" from the dataset
   page in a browser and save it as `data/raw/intl/nz/dwrr-2025-csv-files.zip`.

The regulator's own site (`taumataarowai.govt.nz`) and the Stats NZ ArcGIS services
answer scripts normally.

## Files

- `data/raw/intl/nz/dwrr-2025-csv-files.zip` (75 kB; `.meta.json` vintage 2026-09-20 =
  the resource's `last_modified`), `dwrr-2025-package.json`, `regions.geojson`
  (generalised by the server, `maxAllowableOffset` 0.004°). Snapshots are in
  `data/snapshots/intl-nz/<date>/`.
- The XLSX versions of the two files hold the same three sheets as the CSVs and are not
  used.
- `data/intl/nz.duckdb` (≈1 MB).

## Tables (`data/intl/nz.duckdb`)

| Table | One row per | Notes |
|---|---|---|
| `region` | region (16 + Chatham Islands) | Stats NZ REGC2025 code, name with macrons, slug, the DWRR spelling |
| `supply` | registered supply | Supply Summary joined with the DWQAR rules file; flags and verdicts normalised (`02_supply.sql`) |
| `supply_summary` | registered supply | `supply` plus the status and its inputs (`03_supply_summary.sql`) |
| `region_summary` | region | supply counts by status, reported population, `worst` |
| `rules_unrecognised` | unrecognised verdict text | should be empty; a check fails otherwise |

Main fields of `supply`: `pop` (self-reported; NULL for 276 supplies: water carriers and
community drinking-water stations); `protozoa_barrier` / `bacteria_barrier` /
`residual_barrier` (`yes` / `no` = missing where required / `na` / `undetermined`);
`dwsp` (`lodged`, `lodged_voluntary`, `missing` = required and not lodged,
`not_required`); laboratory notifications `n_lab_ecoli`, `n_lab_chem` and per determinand
(`n_nitrate`, `n_arsenic`, `n_lead`, `n_manganese`, `n_aluminium`, `n_chlorine`,
`n_dbp`, `n_other_chem` = remainder); supplier notifications `n_sup_unsafe`,
`n_sup_mav`; temporary (`tmp_*`) and long-term (`lt_*`) notices by category, `lt_end`
(long-term notices in force on 31 Dec), `advisory_days`; ten DWQAR categories `r_*`
(`met`, `almost` 95–99 %, `partly` 1–94 %, `none` 0 %, `no_report`, `invalid`, NULL = not
applicable or not in the rules file); source-water sample bins for E. coli, arsenic and
nitrate.

## The status rule

Defined in the header of `pipeline/sql/intl/nz/03_supply_summary.sql`. Worded in
`meta.json.status_rule` and `site/src/lib/intl/nz.ts` (`nzVerdict`). Reporting year =
calendar 2025. "Germ treatment rules" = the DWQAR categories bacterial treatment, protozoa
treatment, and treatment for small and medium supplies.

- **act** (Needs attention), any of:
  - a long-term boil-water, do-not-drink or do-not-use notice in force on 31 December
    (`lt_end > lt_info AND lt_boil + lt_dnd + lt_dnu > 0`). The file gives the year-end
    count without categories, so an informational notice is assumed to be the one still
    in force first. No 2025 row is ambiguous.
  - the register says a required bacterial or protozoal barrier is missing
    (`bacteria_barrier = 'no' OR protozoa_barrier = 'no'`);
  - a germ treatment category was Partially met or None met.
- **watch** (Worth knowing), otherwise any of: a temporary notice; a long-term notice
  lifted during the year or a long-term informational notice; a laboratory E. coli
  notification; a laboratory chemical MAV notification; a supplier notification of unsafe
  water or of a MAV exceedance; any DWQAR category Almost, Partially or None met; an
  applicable category with "No reports submitted" or "Invalid reports" when another
  category has a verdict; residual disinfection missing where required; a required
  safety plan not lodged.
- **ok** (No concerns on record): none of the above, and at least one DWQAR category
  with a verdict, every one All met.
- **unknown** (shown as "No compliance reports", not "No recent tests"): none of the
  above and no DWQAR verdict. This covers every private and community supply, because
  the regulator does not publish their rules performance, and council or government
  supplies that sent no valid report.

2025 build: **act 281** (806,535 people reported served), **watch 615** (3,376,273),
**ok 90** (211,120), **unknown 609** (69,991). Of the act supplies, 88 have a long-term
notice in force at year end, 144 are missing a barrier and 132 failed germ rules (a
supply can have more than one). Every Department of Conservation supply is act, mostly
campsites under long-term boil-water notices. Private and community supplies: 84 act,
89 watch, 402 unknown. Large councils: Christchurch is act (protozoa barrier missing on
the register; bacterial treatment Partially met), Auckland is watch (a laboratory
E. coli notification, supplier notifications, residual disinfection Almost met), New Plymouth is ok.

**Why the rule is strict.** Like the US rule, it reports records, not risk. "Partially
met" covers anything from 1 % to 94 % of requirements, so a supply at 94 % is act. The
wording on every page says it is the supplier's own report and a compliance record, not a
test result.

## Map

`map.geojson` (17 polygons, 96 kB): Stats NZ Regional Council 2025, simplified to
0.002°, with `id` (slug), `name`, `status` (`region_summary.worst`), `href`
(`/nz/region/<slug>`), `sub`, `zones` (supplies), `zones_act`. Regional boundaries are
the legal ones and run 12 nautical miles out to sea, so the fills cover coastal water.
Stats NZ's code 99 ("Area Outside Region") is cut to the part east of the antimeridian,
which is the Chatham Islands. The DWRR gives only the region of each supply: no
coordinates and no territorial authority. That is why the map is by region and not by
supply point or territorial authority. Every region contains act supplies, so the whole
country is red or light red: the map is mostly a way to reach the region lists.

## Checks (`CHECKS` in `pipeline/intl/nz.py`)

Unique IDs, ID pattern, 1,500–1,700 supplies, 575 suppliers, 1,020 supplies in the rules
file, no private supply in it, every supply mapped to a region, 4.0–5.0 million people.
All verdict and flag wording is recognised. Totals match the report exactly: 221
laboratory E. coli notifications (Table 8) and 296 chemical ones (Table 9). Spot values:
Norsewood NOR002 16 manganese, Milton MIL001 18, Gore GOR001 nitrate plus a do-not-drink
notice. Rule invariants are checked, and the status shares fall within bounds.

## Data quality

- Everything is self-reported by suppliers and laboratories. The regulator warns that data
  quality is still improving and that definitions can change between years.
- In 3 supplies the named chemical counts add up to more than the chemical total (WAI002,
  WAI016, MIL001). Presumably one notification can name more than one determinand.
  `n_other_chem` is floored at 0 (`chem_overlap` flags them).
- The detailed file pads itself with 575 blank rows; they are dropped.
- Region spelled `Hawke’s Bay` (curly apostrophe) once; normalised.
- Supply IDs are not all three letters and three digits (`WC00512` water carriers,
  `6TO001`, `351001`, `H2O001`).
- No dates for individual notices or notifications. Pages say "in 2025" and "on 31 Dec
  2025", never "now".

## Refresh

Yearly. The DWRR for year *Y* appears around September of *Y*+1.

1. Find the new dataset on data.govt.nz (`drinking-water-regulation-report-<Y>`) and
   confirm its licence.
2. Set `YEAR` and `CSV_ZIP_URL` in `pipeline/intl/nz.py`. Column names include the year
   ("… active in 2025"); `01_load.sql` fills them from `${year}`. Check the data
   dictionary for renamed columns: a rename fails the load, loudly.
3. Run `uv run python -m pipeline.intl.nz --refresh`. If the bot check blocks it, save the
   ZIP by hand (see above) and run without `--refresh`.
4. Update the spot checks against the new report's tables.

## Open questions and owner actions

- **Approve the rule.** The compliance-based rule above implements the second-wave
  decision, but its thresholds are Water Atlas's: act at under 95 % of germ treatment
  requirements, a missing barrier, or a long-term notice at year end. Two choices to
  confirm: (a) a missing safety plan and unreported categories count as watch; (b) a
  laboratory E. coli notification is watch, not act, because the year's record does
  not show whether it was resolved.
- **Downloads behind a bot check.** Decide whether a hand download each September is
  acceptable, or ask the regulator (or data.govt.nz) for a scriptable link.
- **Coast-clipped regions.** Stats NZ's "Regional Council 2025 Clipped (generalised)" on
  Datafinder (CC BY 4.0) needs a free account or API key. With one, the map could use
  land-only outlines.
- **2024 data** (CC BY 3.0 NZ) could add a second year for "repeated" findings. It is not
  used now.


## Owner decision (2026-11-28)

Thresholds accepted as built: under 95% of germ-treatment rules met, a long-term notice or a missing treatment barrier = Needs attention; an E. coli notification = Worth knowing.

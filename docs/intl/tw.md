# Taiwan (`/tw`)

A report for each of Taiwan's 368 townships and districts (鄉鎮市區), built from the Ministry
of Environment's monthly tap-water inspections. Each page lists the treatment plants and
booster stations that supplied the samples. Rules shared by every country are in
`docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.tw` (steps `fetch build check export`; `--refresh`
re-reads the API even if the copy is less than a week old). The fetch makes ~310 API calls
(about 5 minutes). Build, check and export together take a few seconds.

Build of 2026-11-28: 31,427 samples, 276,863 results with a standard (7,666 lead, 232 PFAS),
taken 2023-07-03 to 2026-02-25 at 3,461 sampling points, supplied by 375 plants or stations.
345 of the 368 townships have samples. Status: 1 act, 15 watch, 325 ok, 27 unknown.

## Unit: township, not treatment plant

- Every sample names the county, the township, the street address of the tap and the plant
  that supplies it (`plant`).
- Townships are stable, have official open outlines (NLSC) and are the places people know.
  Sample township names match the NLSC names except three spellings, fixed in `town_fix`
  (02_prepare.sql), and one plant name used as a township (below).
- Plant names are free text set by 22 local agencies: booster stations (加壓站), water towers
  (水塔) and compound names (大崗山給水廠北嶺加壓站) appear next to plants. No supply-area
  map exists, so a plant page could not be placed on the map except as a point, and plants
  have no published coordinates.
- So the unit is the township, but the plant is kept for the status rule: a failure is
  cleared only by a later passing sample from the same plant in the same township. Each
  township has one polygon, so the map file needs no `zones` / `zones_act`.

## Sources and licences

| Source | What we use | How it is fetched |
|---|---|---|
| MOENV 每月自來水水質抽驗資料, `DWS_P_28` ([data.gov.tw 139648](https://data.gov.tw/dataset/139648), [data.moenv.gov.tw](https://data.moenv.gov.tw/dataset/detail/DWS_P_28)) | Every row: ckid, county, township, address, plant, ckdate, itemid, item, itemval, standards | `https://data.moenv.gov.tw/api/v2/dws_p_28`, CSV, 1,000 rows a call, sorted `ckid asc,itemid asc` |
| NLSC 鄉鎮市區界線(TWD97經緯度) ([data.gov.tw 7441](https://data.gov.tw/dataset/7441)) | Township codes, names (Chinese and English), outlines (map only) | `https://maps.nlsc.gov.tw/download/鄉鎮市區界線(TWD97經緯度).zip`, layer `TOWN_MOI_1120317` |
| Chunghwa Post 3碼郵遞區號與行政區中心點經緯度對照表 ([data.gov.tw 25489](https://data.gov.tw/dataset/25489)) | 3-digit postal code and county + township name (postcode search only) | `https://www.post.gov.tw/post/download/1050812_行政區經緯度(toPost).xml` |
| 飲用水水質標準 Drinking Water Quality Standards ([law.moj.gov.tw O0040019](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=O0040019)) | The class of each parameter (Art. 3, 3-1), typed into `param` in `02_prepare.sql` | read by hand on 2026-11-28 |

**API keys.** The API needs a key. The fetch uses the public keys that data.gov.tw embeds in
its own download links (read from the dataset metadata at each run). Each key allows 5,000
calls a day, and the first one was already used up on 2026-11-28, so the fetch moves on to
the next. No personal key was registered.

**Boundaries.** The download link on data.gov.tw (tgos.tw, version 1140318) returns HTTP 403
from outside Taiwan. The same NLSC dataset on NLSC's own download page (maps.nlsc.gov.tw, "政府開放資料"
row) works. It is version 1120317 (2023-03-17); township codes have not changed since. The zip
also holds `Town_Majia_Sanhe` (a small separate polygon for the Majia/Sanhe area, explained in the
enclosed PDF), which is not used.

### Licence: Open Government Data License, version 1.0 (政府資料開放授權條款－第1版)

Both sources are released under it (data.gov.tw `license: "1"`). Text read on 2026-11-28 at
<https://data.gov.tw/license>. The key points:

- 2.1: a "perpetual, worldwide, non-exclusive, irrevocable, royalty-free copyright license to
  reproduce, distribute, publicly transmit … compile, adapt … for any purpose, including …
  Derivative Works". 2.2: users may sublicense.
- 3.2: "When User makes use of the Open Data and its Derivative Work, he/she must make an
  explicit notice of statement as attribution requested in the Exhibit". If you don't, the
  licence is "void ab initio".
- 4.2: "The License is compatible with the Creative Commons Attribution License 4.0
  International." Water Atlas's derived files can therefore be offered under CC BY 4.0 with
  the attribution below.
- Exhibit (顯名聲明): "提供機關／單位 [年份] [開放資料釋出名稱與版本號] 此開放資料依政府資料開放授權條款
  (Open Government Data License) 進行公眾釋出，使用者於遵守本條款各項規定之前提下，得利用之。
  政府資料開放授權條款：https://data.gov.tw/license"

`meta.json` `sources[].attribution` follows the exhibit exactly: agency, year, dataset name with
version or API-copy date, then the notice. Every country home page shows it. No letter is needed.

## Postcode search

The search box on `/tw` also accepts a postal code (郵遞區號) and lists the township page(s) it
leads to (`site/static/v1/intl/tw/postcodes.json`, about 33 kB; built by `04_postcode.sql`).

- **Source.** Chunghwa Post (中華郵政股份有限公司), 3碼郵遞區號與行政區中心點經緯度對照表,
  [data.gov.tw 25489](https://data.gov.tw/dataset/25489), file version 1050812 (generated
  2016-08-12; data.gov.tw metadata last updated 2023-06-27). 371 rows: one per county + township
  name, its 3-digit code and a centre point.
- **Licence evidence.** The data.gov.tw dataset page (read 2026-11-28) says "授權方式
  政府資料開放授權條款-第1版", "計費方式 免費", provider "中華郵政股份有限公司"; the portal API
  (`/api/v2/rest/dataset/25489`) gives `"license": "1"`, `"cost": "free"`, the same code as the
  other two sources. Same licence and attribution notice as above (see the licence section).
- **Matching.** By name: Chunghwa Post's `行政區名` (e.g. 臺北市大安區, 台 folded to 臺) equals NLSC
  `COUNTYNAME || TOWNNAME`. The centre points are not used for the mapping (10 of 368 lie in a
  neighbouring township or in the sea); the check only reports the share that falls inside
  (97%). Input is normalised by the shared helper and only the **first three digits** are used
  (`prefix: 3`), so 3+2 (`106-01`) and 3+3 (`106-001`) codes lead to the same township; the
  `note` in the file says so.
- **Match rate.** 368 of 371 codes (99.2%) match a township; every one of the 368 townships has a
  code. 365 distinct codes are exported. Unmatched: 290 (釣魚臺列嶼), 817 (東沙群島), 819 (南沙群島),
  which have no township in the NLSC boundary file and no water data; typing them shows "No area
  is known".
- **Caveats.** 300 covers Hsinchu City's three districts and 600 Chiayi City's two; all are
  listed, in township-code order (no population figure to rank them). The file dates from 2016;
  no township or 3-digit code has changed since (all 368 townships matched), but re-check at
  each refresh.

## Privacy

`address` is the street address of the tap (e.g. a house number). It is used only to count
distinct sampling points (`n_points`). It is never exported, and a check fails if a published
table has an `address` column. The `ckid` sample codes are not published either. Plant names
are facilities and are shown.

## Tables (`data/intl/tw.duckdb`)

| Table | One row per | Notes |
|---|---|---|
| `raw` | sample × parameter | all snapshots combined, newest snapshot wins; ROC dates parsed |
| `param` | parameter code | English name, unit, class, card group (02_prepare.sql) |
| `county` | county/city | English names |
| `township` | NLSC township | code (TOWNCODE, 8 digits, the page id), names, geometry |
| `result` | sample × parameter (not PASS) | parsed value, `nd`, standard `lo`/`hi`, `over_raw`, `over` |
| `sample` | sample (ckid) | township, plant, date, MOENV verdict `pass` |
| `meta_window` | — | built, data_through, window_start, recent_start, PFAS in force, snapshots |
| `wresult`, `wsample` | in-window rows assigned to a township | `latest` per township × plant × parameter |
| `failure` | result outside its standard in the window | `cls`, `open`, `recent` |
| `plant_summary` | township × plant | samples, failures |
| `township_summary` | township | the bottom line |
| `township_card` | township × group | headline latest / highest, failures, state |
| `postcode_raw`, `postcode` | Chunghwa Post row (code × township) | `town` (NULL for 290/817/819), `in_point` (04_postcode.sql) |

## The status rule (03_township_summary.sql header is the definition)

Window: the 36 months that end with the month of the latest sample (`data_through`). "Recent" means the last 12 of them.
A result is **over** when its value is outside the printed standard (`max`, or the range `lo~hi`; "ND", "<x" and "ND<x" mean not detected,
and ">x" is above x) **and** MOENV marked the sample as failing (PASS = 0).
Health-based = the bacteriological standards (coliform group, total bacterial count) plus the chemical substances that "affect
health" (影響健康物質) or "may affect health" (可能影響健康物質). PFAS (Art. 3-1, PFOA+PFOS ≤ 50 ng/L,
PFOS+PFHxS ≤ 70 ng/L) only count as health-based from 2027-07-01, when that limit takes effect.

- **act**: a health-based parameter's latest result for a supplying plant (township × plant ×
  parameter) is over.
- **watch**: a health-based failure that a later sample from the same plant passed; a PFAS result over the
  standard before it applies; an indicator over in the last 12 months; or a PASS = 0 sample with no
  over result (none today).
- **ok**: at least one health-based result in the window, and none of the above.
- **unknown**: no health-based result in the window, including townships sampled for indicators only.

The two bacteriological standards count as health-based because the law lists them as maximum limits
alongside the health-affecting chemicals, and the US section treats total-coliform MCL violations the same way.
Total bacterial count is treated as an **indicator** (owner decision 2026-11-28): it is a general sign of
system hygiene, not a health limit in EU practice. It is still shown, and a recent failure gives "worth knowing".

## Data quality

- **Lag.** The newest sample is from 2026-02-25, nine months before the build, even though data.gov.tw
  says the metadata was updated on 2026-11-28. The check allows up to 365 days. It may be a publication
  backlog. Re-check at the next refresh.
- **History.** The API holds about 2.5 years (the earliest sample is 2023-07-03). Each fetch is saved as
  `data/snapshots/intl-tw/<date>/dws_p_28.csv.gz` (gzip, ~2 MB, hard-linked from `data/raw`). The
  build reads every snapshot, so samples that drop out of the API are kept. Refresh at least every
  few months or samples will be lost for good.
- **Mixed date formats** (`1150223` and `112.07.03`, ROC calendar) are both parsed. A check fails
  if any date is unparsed.
- **The verdict and the values agree.** Every PASS = 0 sample has a failing result. Five samples marked as
  passing have a sulphate or TDS value a few percent over the standard (no health-based
  parameter). They are kept as `over_raw` but do not count, following MOENV's verdict.
- **Unassigned rows.** 35 samples from Taipei City name the Zhitan plant ("北縣水廠") instead of a
  township. They are left out of every page.
- **Uneven sampling.** 23 townships have no sample at all and 4 have indicator-only samples. 13 of
  them are Kaohsiung districts (e.g. Renwu, Linyuan, Qiaotou, Dashe); Kaohsiung's samples
  concentrate on fewer districts.
  These show as "No recent tests", which is not the same as "No concerns".
- **Thin parameter coverage.** Solvents and pesticides are tested in ~35–180 samples, and PFAS in 232 results
  (April 2025 onward), so most townships show "not tested" for those cards.

## Refresh

1. `uv run python -m pipeline.intl.tw --refresh` (fetch, build, check, export). If every public
   key is over its daily quota the fetch stops. Retry the next day.
2. Before running, check that the legal points below still hold, and update `PFAS_FROM`, `param` and the site text if not.
3. Run `npm run check` in `site/`. A full build needs the owner's go-ahead (shared build).

Things to re-check each time:
- PFAS standards take effect on 2027-07-01 (`PFAS_FROM` in `pipeline/intl/tw.py`). After that date the
  build treats PFAS failures as health-based by itself.
- The Drinking Water Quality Standards: any new parameter code makes the "every parameter code is classed" check fail.
  Add it to `param`.
- The NLSC boundary version (a new `TOWN_MOI_*` layer is picked up automatically, and the township
  count check guards against a broken file).

## Open questions / owner actions

- ~~Decide whether total bacterial count stays health-based~~ — decided 2026-11-28: indicator.
- Optionally register a personal MOENV API key (free) so the fetch does not depend on the portal's
  shared keys and their daily quota.
- Schedule a refresh at least quarterly so the history keeps growing (each run takes a snapshot).
- Ask MOENV (mhhuang@moenv.gov.tw, the dataset contact) why the API stops at February 2026.
- The site links to Taiwan Water Corporation (https://www.water.gov.tw/), which could not be reached from this
  machine (it may block traffic from outside Taiwan). The link is the corporation's well-known address; check it from inside Taiwan.
- `countries.ts` bounds for Taiwan (119.3–122.1 E, 21.8–25.4 N) leave out Kinmen (~118.3 E)
  and Matsu (~26.2 N), which have pages and map polygons.


## Owner decision (2026-11-28)

Total bacterial count is an **indicator**, not a health limit; a recent failure gives Worth knowing.

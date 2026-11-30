# South Korea (`/kr`)

A report for each water treatment plant (정수장) in K-water's yearly file of legally required
drinking-water tests, and a page per city/county (시·군) or metropolitan city listing its plants.
**Every result is measured where treated water leaves the plant, not at the tap**; every page says
so (`KrOutletNote.svelte`). Rules shared by every country are in `docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.kr` (steps `fetch build check export`; `--refresh`
re-downloads). The whole run takes a few seconds; raw files are 2.5 MB.

Build of 2026-11-28: file 2025-01 … 2025-12 (updated on data.go.kr 2026-08-24), 437 plants,
128 suppliers (127 local governments + K-water, which runs 39 plants), 5,200 plant-months,
306,304 results, 136 areas on the map, 8 K-water plants with no location. Status: 436 ok,
1 watch (Deoksong 덕송, Jeongseon County: turbidity 1.00 NTU in March 2025 against 0.5 NTU),
0 act, 0 unknown.

## Sources and licences

| Source | What we use | How it is fetched |
|---|---|---|
| [data.go.kr 15093930](https://www.data.go.kr/data/15093930/fileData.do) 한국수자원공사_법정수질검사결과_먹는물_정수장 (K-water) | One CSV per year: month, supplier (수도사업자), plant (시설명), location (소재지, often blank), raw-water source (수원), capacity (m³/day), sample date, ~60 parameters | No key. The page's hidden `publicDataDetailPk` → POST `/tcs/dss/selectFileDataDownload.do` (what the 다운로드 button does) → `atchFileId` → GET `/cmm/cmm/fileDownload.do`. Re-downloaded when the file id changes. |
| [먹는물 수질기준 및 검사 등에 관한 규칙](https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=278905), 별표 1 ([PDF](https://www.law.go.kr/LSW/flDownload.do?gubun=&flSeq=156749399&bylClsCd=110201), amended 2021-09-16, rule in force 2025-10-01) | The legal limits, typed into `pipeline/sql/intl/kr/params.csv` | by hand, read 2026-11-28 |
| [vuski/admdongkor](https://github.com/vuski/admdongkor) `parquet/simplified/sgg_20261001_light.parquet` | City/county outlines (map only), 2026-10-01 boundaries, already in the merged 전남광주통합특별시 and the new Incheon districts | pinned URL, `SGG_VERSION` in `kr.py` |
| [Korea Post 범위주소 DB](https://www.epost.go.kr/search/zipcode/areacdAddressDown.jsp) (data.go.kr 15000302) | Postcode → city/county (postcode search only) | direct zip, no key; see "Postcode search" |

Raw: `data/raw/intl/kr/kwater_plants.csv` (+ `.meta.json` with file id, original file name and
the portal's update date), `sgg_20261001_light.parquet`. Snapshots:
`data/snapshots/intl-kr/2026-08-24/`, `…/2026-10-01/`.

### Licence findings (checked 2026-11-28)

- **K-water file**: the dataset page states 이용허락범위 **"이용허락범위 제한 없음"** (no
  restriction on the scope of permitted use), links it to the portal policy page
  <https://www.data.go.kr/ugs/selectPortalPolicyView.do>, and marks the dataset
  `isAccessibleForFree: true`; the API reports `useScopeCode: COEX07`, `pchrgAt: N` (free). No
  공공누리 (KOGL) type is attached. The policy page explains why: a KOGL type must be attached to
  public data **that contains copyrighted works** (공공데이터 관리지침 제8조 ②: "저작물이 포함된
  공공데이터를 제공할 때에는 「저작권법」 등 관련 법령에 따른 공공누리 유형을 부착하여 공공데이터의
  이용허락 범위를 표시해야 한다"); other public data is provided so that users "별도의 이용허락 없이
  자유롭게 이용할 수 있도록" (may use it freely without separate permission). So this is **not
  KOGL Type 1 but no condition at all** (closer to Type 0). We credit K-water anyway.
  For comparison, the NGII dataset 15059910 on the same portal shows "공공저작물 : 출처표시 (제
  1유형)", so the portal does show KOGL types where they apply.
- **Boundaries**: admdongkor `LICENSE-DATA`: derived data **CC BY 4.0**; source boundaries from
  Statistics Korea SGIS under **KOGL Type 1 (출처표시)**; required attribution (kept verbatim in
  `meta.json`): "This data is derived from administrative-dong boundaries released by Statistics
  Korea SGIS (https://sgis.kostat.go.kr) under KOGL Type 1, modified by vuski/admdongkor
  (https://github.com/vuski/admdongkor), distributed under CC BY 4.0." `map.geojson` therefore
  carries CC BY 4.0 with that attribution.
- geoBoundaries KOR ADM2 (CC BY 3.0, via citypopulation.de) was tried first and rejected: it has
  no Yeonggwang-gun (a hole) and no province attribute. Official boundary shapefiles (NGII,
  MOLIT census boundaries 15125064) download only through vworld.kr, which needs an account.
- **Not used**: the data.go.kr OpenAPIs 15090339 (상수도법정수질정보, `MonPurification`) and
  15134145 (상수도 정수 수질검사 정보, 160 local governments), and K-water's hourly plant APIs. All
  need a data.go.kr service key (an unauthenticated call returns 401 `SERVICE_KEY_IS_NULL`).

## Tables (`data/intl/kr.duckdb`)

| Table | One row per | Built by |
|---|---|---|
| `raw` | row of the K-water CSV (plant × month), all text | `01_load.sql` |
| `param` | parameter: Korean column, English name, unit, limit, kind, class, card, 별표 1 item | `01_load.sql` from `params.csv` |
| `province`, `area_name` | province / city-county name lists (`provinces.csv`, `areas.csv`) | `01_load.sql` |
| `meta_window` | build: built, data_through (end of last month), window_start (11 months earlier), file_start | `02_prepare.sql` |
| `area` | area: id (`seoul`, `gangwon-jeongseon`, `jeonnam-gwangju`…), English and Korean names, province | `02_prepare.sql` |
| `place` | distinct first two words of a supplier or location → area id | `02_prepare.sql` |
| `plant` | plant (supplier + facility): id = first 8 hex of md5("supplier\|facility"), location, source, capacity, supplier area, location area, area | `02_prepare.sql` |
| `result` | plant × sample date × parameter: value or text, `over`, `lim_applies` | `02_prepare.sql` |
| `boundary_area` | admdongkor outline → area | `02_prepare.sql` |
| `plant_param` | plant × parameter in the window: latest, highest, failures, level | `03_plant_summary.sql` |
| `plant_summary` | plant: status and the parameters behind it | `03_plant_summary.sql` |
| `area_summary`, `area_geom` | area with plants: counts per status, worst; dissolved outline | `04_area_summary.sql` |
| `meta_counts` | build totals | `04_area_summary.sql` |
| `postcode` | postcode × area it leads to: n (address ranges), has_page, rank | `05_postcode.sql` |

## The bottom line (exact rule)

Defined in the header of `pipeline/sql/intl/kr/03_plant_summary.sql`, worded in `meta.status_rule`.

- Window: the 12 calendar months ending with the latest month in the file (2025-01 … 2025-12).
- Pass/fail per result against 별표 1, tap-water values. All limits read "…를 넘지 아니할 것"
  (must not exceed), so **a result equal to the limit passes** (several plants report lead,
  arsenic, selenium, bromate or aluminium exactly at the limit). Turbidity 0.5 NTU (tap water other
  than groundwater-fed village/small supplies), manganese 0.05 mg/L, hardness 300 mg/L. Uranium
  (30 µg/L) applies only to tap water made from groundwater: judged only where 수원 = 지하수, shown
  as information elsewhere. pH 5.8–8.5. E. coli and total coliforms: "검출" fails. Odour and taste:
  "부적합" fails.
- Health-based: E. coli / faecal coliforms; 별표 1 sections 2 (inorganic), 3 (organic) and 4
  (residual chlorine and disinfection by-products). Indicators: total coliforms, general bacteria,
  section 5 (aesthetic). Treating total coliforms as an indicator follows the EU/France
  convention used elsewhere on the site; Korean law lists it among the microbial standards.
- Parameter level: **act** health-based and the latest result in the window failed; **watch**
  health-based failure earlier in the window followed by a pass, or any indicator failure in the
  window; **ok** otherwise.
- Plant: act if any act; else watch if any watch; else ok if any health-based result in the
  window; else unknown.

Areas have no bottom line; the map colours an area by its worst plant, with `zones` / `zones_act`.

## Areas and the map

- A plant belongs to the local government that runs it (수도사업자 "강원특별자치도 정선군" →
  `gangwon-jeongseon`). Seoul, Busan, Daegu, Incheon, Daejeon, Ulsan, Sejong and Jeju run their
  plants as one supplier and are one area each. In 전남광주통합특별시 (Jeollanam-do and Gwangju,
  merged), Gwangju's five districts form one area, `jeonnam-gwangju`. Old province names in the
  file (전라남도, 강원도, 전라북도) are aliases.
- K-water's multi-regional plants are placed in the city/county where they stand (소재지); 8 have
  no location and are listed on the country home only. A plant run by a metropolitan city may stand
  outside it (Seoul's 강북 and 광암 plants are in Namyangju and Hanam); it stays under Seoul.
- `map.geojson`: 136 MultiPolygons (one per area with plants; city districts such as 수원시장안구
  dissolved into their city), coordinates rounded to 4 decimals, 2.0 MB. Properties: `id`, `name`,
  `ko`, `status`, `href` (`/kr/area/<id>`), `sub` ("3 treatment plants · Gangwon"), `zones`,
  `zones_act`. Plant points are not possible: the file has no coordinates.
- English names: city/county names typed in `areas.csv` (checked against Statistics Korea's
  official English list, data.go.kr 15135856); plant names are an automatic, approximate Revised
  Romanization (`romanize()` in `kr.py`), always shown with the Korean name.

## Published files (`site/static/v1/intl/kr/`)

- `meta.json`: shared shape plus `window_start`, `file_start`, `areas[]` (id, en, ko, province,
  whole, n, kwater, act, watch, ok, unknown), `unplaced[]` (plant briefs with no area),
  `findings[]` (parameter, class, results over, plants). `counts`: plants, areas, suppliers,
  kwater_plants, plants_no_area, rows, results, results_over, status_*.
- `search.json`: 136 areas (`kind: "area"`, `sub` = province) and 437 plants (`kind: "plant"`,
  `name` romanized, `ko` Korean, `sub` = area or "K-water, area").
- `prerender.json`: `/kr`, every area, every plant (574 paths).
- `plant/<id>.json`: names, supplier, area, location, source, capacity, status, `act` / `past` /
  `indicator` parameter names, counts, dates, `cards[]` (12 groups: microbes, lead, nitrate,
  arsenic, uranium, fluoride, metals, pesticides, solvents, dbp, chlorine, aesthetic; each with
  `level` and rows: latest value/text, date, limit, kind, class, highest value and date, counts,
  last failure), `failed[]` (every failing result).
- `area/<id>.json`: `area_summary` row plus `plants[]` briefs (local plants first, by capacity).
- `map.geojson`: see above.
- `postcodes.json`: postcode search, see below.

## Postcode search

`postcodes.json` (34,403 codes, 1.63 MB, 99 KB gzipped) lets the search box on `/kr` take a
5-digit postcode (우편번호, the national basic-zone number 국가기초구역번호). The lookup runs in the
browser via the shared `PostcodeHits` component; nothing typed is sent anywhere.

- **Source**: Korea Post (과학기술정보통신부 우정사업본부) 우편번호 DB, **범위주소 DB** (address
  ranges), <https://www.epost.go.kr/search/areacd/areacd_rangeaddr_DB.zip>, linked from the
  "우편번호 내려받기" page <https://www.epost.go.kr/search/zipcode/areacdAddressDown.jsp>. No login
  or key. Updated monthly; the build of 2026-11-28 used `20261110_도로명범위.txt` (postcodes as of
  2026-11-09). Only that member (road-name ranges, UTF-8, `|`-separated) is used: it lists all
  34,403 postcodes in use, the same set as the 115 MB full 지역별 주소 DB. Raw:
  `data/raw/intl/kr/epost_rangeaddr_DB.zip` (+ `.meta.json`), extracted
  `epost_road_range.txt`; snapshot `data/snapshots/intl-kr/2026-11-10/`.
- **Licence**: the same files are what data.go.kr dataset **15000302**
  "과학기술정보통신부 우정사업본부_우편번호 다운로드 서비스" serves (its API only returns the file
  location for download types 1 전체, 2 변경분, 3 범위 주소, 4 사서함). That dataset's page
  (<https://www.data.go.kr/data/15000302/openapi.do>, checked 2026-11-28) states 이용허락범위
  **"이용허락범위 제한 없음"** (no restriction on use), linked to the portal policy page, which —
  as for the K-water file above — means free use without separate permission. Postcodes are also
  set by public notice (우편번호 고시, Korea Post), and notices of state agencies are not protected
  works (저작권법 제7조 2호). We credit Korea Post in `meta.sources` ("(postcode search only)").
  Only postcode → city/county is published; no addresses.
- **Matching** (`05_postcode.sql`): each row's 시도 and the first word of 시군구 ("수원시 장안구"
  → 수원시) are matched to `area` the same way as suppliers: metropolitan cities, Sejong and Jeju
  are one area each, Gwangju's districts are `jeonnam-gwangju`, Incheon's new districts are
  Incheon. All rows match an area. A postcode leads to `/kr/area/<id>` when that area has a plant
  in the K-water file; otherwise to `/kr` with the note "no plant of its own in the file" (24
  areas, e.g. Jeonju, Sejong, Siheung). Postcodes in several areas list them by number of address
  ranges, largest first: only one does (26248: Yeongwol, then Taebaek).
- **Match rate**: 34,403 of 34,403 postcodes matched to an area; 31,669 (92.1%) lead to an area
  page, 2,734 to the country home.
- **Full codes, not a prefix**: in practice the first three digits identify the city/county (453
  of 455 prefixes fall in one 시군구; exceptions 228 Incheon 서해구/검단구 and 262 Yeongwol/Taebaek),
  but juso.go.kr describes the number as 2 digits for the 시·도 plus 3 for a serial number within
  it, so the published file keeps all five digits.
- **Caveats**: a postcode is a delivery zone, not a water supply zone; the area page lists the
  plants of the local government, and K-water plants may also supply it. Postcodes not in the
  file (new or retired) show "No area is known". Checks in `kr.py`: postcode count, format, every
  row matched, ≥70% to an area page, ≤50 multi-area codes, and five known codes (03187 Seoul,
  25627 Gangneung, 26136 Jeongseon, 61475 Gwangju, 16431 Suwon).

## Data quality notes

- Plant-outlet tests almost never fail: one failing result in 306,304 (an indicator). Nearly every
  page reads "No concerns on record"; the measured values are the useful part. The pages say this
  plainly and never imply anything about the tap.
- `0` is the file's value for most non-detects; no detection or reporting limits are given. Pages
  say "reported as 0".
- 소재지 (location) is blank in 2,114 of 5,200 rows (all rows of some plants), which is why plants
  are grouped by supplier, not by location.
- Uranium is blank for most plants (tested only where required); 1,4-dioxane and some by-products
  are blank in a few hundred rows. Blank = not tested; never shown as "below the limit".
- Coverage: 437 plants and 127 local suppliers, not every plant in Korea (the OpenAPI 15134145
  speaks of 160 local governments). Several cities (e.g. Jeonju, Sejong) have no plant in the file.
- The file is yearly (next registration due 2027-08-24 per the portal), so data lag is 8–20 months.
  The check `data_through within 24 months of the build` fails if a refresh finds no new file by
  early 2027-12.
- Plant ids are hashes of supplier + plant name; a renamed plant or supplier gets a new id.

## Refresh

1. `uv run python -m pipeline.intl.kr` — the fetch re-reads the dataset page and downloads only if
   the portal serves a new file id (a new year replaces the old one on the same dataset page).
2. If checks fail: new parameters (`every column of the file is a known parameter`) → add them to
   `params.csv` with the limit from 별표 1; new supplier or location names → `provinces.csv` /
   `areas.csv`; new boundaries → bump `SGG_VERSION`.
3. Re-check 별표 1 on law.go.kr for amendments (the table was last amended 2021-09-16).

## Open questions / owner actions

- **Optional, for more coverage and history**: register a free data.go.kr account and request a
  development key for OpenAPI **15134145** "한국수자원공사_상수도 정수 수질검사 정보"
  (<https://www.data.go.kr/data/15134145/openapi.do>, 160 local governments) and/or **15090339**
  "한국수자원공사_상수도법정수질정보 조회 서비스" (<https://www.data.go.kr/data/15090339/openapi.do>,
  monthly per plant, earlier years). Keys are auto-approved; keep the key out of git (an
  environment variable). Not needed for the current section.
- Tap-water results (수도꼭지 검사) exist at local governments and possibly on waternow.go.kr; no
  open bulk file was found. Without them the section cannot say anything about lead at the tap.
- Shared files: `countries.ts` lists `kr` with `kind: 'circle'`; the file is polygons, so it must
  be `kind: 'fill'`, then `on: true`. Its `what` text says "every water treatment plant", which is
  not accurate: suggest "Monthly legal tests at 437 water treatment plants, by city and county
  (plant outlet, not the tap)."

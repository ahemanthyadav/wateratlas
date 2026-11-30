# Estonia

Report per water system (*veevärk*) from the drinking-water test results the Health Board
(*Terviseamet*) publishes, with the inspector's verdict on every result, plus the Health
Board's register of water systems. Rules shared by all countries are in
`docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.ee [--refresh] [fetch|build|check|export ...]`
(default: all four steps, about 20 s after the download). Site: `/ee`, `/ee/system/[id]`.

## Sources and licences

| Source | Publisher | Used for | Licence |
|---|---|---|---|
| [Veevärkide veeproovid](https://vtiav.sm.ee/?active_tab_id=A) — `veevargi_veeproovid_YYYY.xml` (2007–2026, XSD + PDF description) | Terviseamet, vee terviseohutuse infosüsteem (VTIAV) | samplings, results, per-result and per-report verdicts | CC BY-SA 3.0 |
| [Veevärgid](https://vtiav.sm.ee/?active_tab_id=A) — `veevargid.xml` | Terviseamet, VTIAV | register: name, operator, consumers, m³/day, area served, coordinates, latest rating and inspector's note | CC BY-SA 3.0 |
| [Aadressid ja posti sihtnumbrid](https://geoportaal.maaamet.ee/est/ruumiandmed/aadressiandmed/aadressid-ja-posti-sihtnumbrid-p582.html) — `sihtnumbrid.zip` | Maa- ja Ruumiamet, address data system (ADS); postcodes assigned by Omniva | postcode search only (see "Postcode search") | CC0 1.0 |
| [Haldus- ja asustusjaotus – asustusüksused](https://geoportaal.maaamet.ee/est/ruumiandmed/haldus-ja-asustusjaotus-p119.html) — `asustusyksus_shp.zip` | Maa- ja Ruumiamet (Land and Spatial Development Board) | map only: a point for systems with no coordinate; county for systems whose area names only a city | open data, attribution required |

**Licence wording.** The national open-data portal lists both Health Board datasets with
`"license": "CC_BY_SA_3.0"` on every distribution:
[Joogivee proovid](https://andmed.eesti.ee/api/datasets/cddc79b2-e629-4509-af86-5640b9ae83df)
(samples) and [Veevärgid](https://andmed.eesti.ee/api/datasets/b62a73a7-bdc5-4e94-8dc1-5e7a0862a962)
(register), both checked 2026-11-28. The older portal's records
([koodivaramu, opendata.riik.ee](https://koodivaramu.eesti.ee/okee/opendata.riik.ee/-/blob/master/_datasets/veevarkide-veeproovid.md))
point to the Estonian port, `https://creativecommons.org/licenses/by-sa/3.0/ee/legalcode`.
The site links the generic CC BY-SA 3.0 deed; the obligations are the same.

**Share-alike (decided 2026-11-27, `docs/INTERNATIONAL.md`).** Everything under
`site/static/v1/intl/ee/` is adapted from CC BY-SA 3.0 data and is published under CC BY-SA
3.0: `meta.json.data_licence` says so, the folder has a `LICENCE.txt`, the country home has a
"Share-alike" box and every system page's footer names the licence. These files must never be
merged into a CC BY download. Attribution used: "Terviseamet – vee terviseohutuse
infosüsteem; adapted by Water Atlas".

**Land Board terms.** The geoportal page says the settlement data are open data and that a
publication must credit Maa- ja Ruumiamet with the data date, e.g. "Haldus- ja
asustusjaotus: Maa- ja Ruumiamet 28.11.2026"; its
[terms of use](https://kataster.ee/sites/default/files/documents/2024-03/MTP_andmeteenuste_kasutustingimused.pdf)
(§ 2.5) allow commercial and non-commercial use including making the data public. Credited in
`meta.json.sources` as "(map only)". Only derived points are published, not the outlines.

## Which samples are published

The open data contain "only the water samples subject to publication" and, for water systems,
"only samples of the water systems under supervision" (*"Veeproovide puhul esitatakse ainult
avalikustamisele kuuluvad veeproovid. Veevärkide puhul esitatakse ainult järelevalve aluste
veevärkide veeproovid."*: andmed.eesti.ee description and the older opendata.riik.ee records).
Neither the XSD nor the PDF field description (`veevargi_veeproovid.pdf`, checked 2026-11-28)
says which samples are not subject to publication. What is in the files (window below):
operator self-monitoring *Enesekontroll* 15,624 samplings (69%), commissioned analyses
*Tellimustöö* 5,800, suspected hazard *Ohu kahtlus* 360, hazard prevention *Ohu ennetus* 335,
Health Board monitoring *Seire* 245, targeted surveys *Sihtuuring …* ~340, follow-up
*Järelkontroll* 23, a few others. The country home quotes the sentence above and lists these.

## Files and window

- `data/raw/intl/ee/`: `veevargid.xml` (3.5 MB), `veevargi_veeproovid_YYYY.xml` for the four
  years in the window (5–16 MB each), `asustusyksus_shp.zip` (17 MB), `sihtnumbrid.zip` (29 MB;
  unzipped into `_flat/` during the build). Older years are removed
  by the fetch step; dated copies stay under `data/snapshots/intl-ee/<date>/`. The VTIAV server
  sends no Last-Modified header, so the snapshot date is the download date.
- **Window:** 1 January of (latest year − 3) to the latest sampling date. In the 2026-11-28
  build: 2023-01-01 to 2026-08-25: 22,747 drinking-water samplings, 205,842 results, 2,111 of
  them failed.
- `data/intl/ee.duckdb` (≈9 MB). The XML is flattened to CSV in `data/raw/intl/ee/_flat/`,
  loaded and deleted.

## Tables (`data/intl/ee.duckdb`)

| Table | One row per | Notes |
|---|---|---|
| `meta_window` | build | `built`, `data_through`, `window_start`, `recent_start` (data_through − 12 months) |
| `meta_counts` | build | samplings, results, failed results, mineral/spring-water samplings left out |
| `system_raw` | register entry | as published (personal names and contact details are not loaded) |
| `settlement` | settlement unit (EHAK) | name, municipality, county, a point inside it (WGS84) |
| `param_pattern` | pattern | how a parameter name is classified; see the header of `02_prepare.sql` |
| `param_class` | (parameter name, unit) | `pkey`, `grp`, `kind` health/indicator/radio/other, `headline`, `micro`, `lim` |
| `sample` | drinking-water sampling in the window | system, date, purpose, sampling point |
| `result` | result in the window | value as published (`rq`), numeric `value`, unit, verdict pass/fail, class |
| `failure` | failed result | `open` (on the latest test date of that parameter), `param_open` |
| `system_card` | (system, card group) tested | latest headline result, `n`, `n_over`, `state` |
| `system_summary` | system (register ∪ seen in samples) | status, counts behind it, location, register fields |
| `postcode_area` | (postcode, settlement unit) | addresses of the postcode in that settlement |
| `postcode_target` | (postcode, water system) | `ord`, `kind` direct / municipality / fallback, `place` |
| `postcode_meta` | build | addresses, postcodes, addresses placed in a settlement |

## The bottom line

Defined in the header of `pipeline/sql/intl/ee/03_system_summary.sql`, worded in
`meta.json.status_rule` and `site/src/lib/intl/ee.ts`. A result fails when the inspector's
verdict is *"ei vasta nõuetele"*; the value is never compared with a limit by us.

- **act** — for at least one health-based parameter (§ 4 microbiological or § 5 chemical limit
  of Sotsiaalministri määrus nr 61), the result on the system's latest test date for that
  parameter failed.
- **watch** — otherwise: a health-based failure earlier in the window with a later pass; a
  microbiological indicator (coliforms, *Clostridium perfringens*, colony counts, and tests with
  no § 4 limit such as *Legionella*, *Pseudomonas*, *Salmonella*) failed in the last 12 months;
  a radiological screening value (§ 7) exceeded in the window; a lab report marked failing with
  no failing result in it; or the register's latest rating is *mittevastav* (does not comply).
- **ok** — sampled in the window, none of the above.
- **unknown** — no drinking-water sampling in the window (and not rated *mittevastav*).

Chemical and physical indicators (iron, manganese, ammonium, chloride, sodium, residual
chlorine, turbidity, colour, odour, taste …) are listed but do not set the level: 1,922 of the
2,111 failures are indicators, mostly natural iron and manganese.

2026-11-28 build, 970 register systems: **act 9** (703 people), **watch 129** (754,786 people),
**ok 818** (422,403), **unknown 14** (45). Watch reasons (a system can have several): earlier
health failure 57, indicator bacteria in 12 months 68, radiological 5, report-only flag 1,
*mittevastav* rating 15 (12 of them for that reason alone). Tallinn's main system (396,000
consumers) is "watch" for 35 coliform detections in the last 12 months, which is why most
people are in "watch". Parameters behind "act": fluoride 6, nitrate 1, total pesticides 1,
chloridazon-desphenyl 1. A further 71 systems appear only in samples (not in the register):
pages, no map point, not counted.

Cards tested in the window (register systems): bacteria 956, fluoride 594, nitrate 570, other
570, lead 522, arsenic 519, by-products 517, pesticides 515, radioactivity 81, PFAS 30.

### Limits

From [Sotsiaalministri 24.09.2019 määrus nr 61](https://www.riigiteataja.ee/akt/115032023010),
"Joogivee kvaliteedi- ja kontrollinõuded ja analüüsimeetodid ning tarbijale teabe esitamise
nõuded", consolidated text in force from 18.03.2023 (RT I, 15.03.2023, 10), which transposes
Directive 2020/2184. Riigi Teataja's site needs JavaScript; the text was read from the
[FAOLEX copy of the same consolidated version](https://faolex.fao.org/docs/pdf/est194015.pdf).
§ 4: E. coli and intestinal enterococci 0/100 ml. § 5 (selection): lead 5 µg/l with 10 µg/l
until 12.01.2036, arsenic 10 µg/l, nitrate 50 mg/l, nitrite 0.50 mg/l, fluoride 1.5 mg/l,
boron 1.5 mg/l, PFAS sum 0.10 µg/l, PFAS total 0.50 µg/l (PFAS, BPA, chlorate, chlorite, HAAs,
microcystin and uranium from 12.01.2026, § 15), pesticides 0.10 µg/l each (0.030 for aldrin,
dieldrin, heptachlor, heptachlor epoxide), 0.50 µg/l total. § 6 indicators: iron 200 µg/l,
manganese 50 µg/l, sodium 200 mg/l, coliforms 0/100 ml, etc. § 7: indicative dose 0.10 mSv,
radon and tritium 100 Bq/l (screening values). The limits are shown for reading only, in
`param_pattern.lim`.

## Map

`map.geojson`: 968 points, one per register system with a location, ≈230 kB; properties
`id`, `name`, `status`, `href` (`/ee/system/<id>`), `sub` (municipality, county; "(approximate
location)" when placed at a settlement). Placement: register coordinate 213 (L-EST97 →
WGS84; the file's `x` is the northing), mean of its sampling points' coordinates 91,
a point inside the first settlement it serves or the mean of its municipality's settlement
points 662 (approximate). Two register systems have no usable area text and are not drawn.
`countries.ts` already has `map: { file: 'intl/ee/map.geojson', kind: 'circle' }`.

## Postcode search

The search box on `/ee` also takes a five-digit postcode (*sihtnumber*) and lists the water
systems for it, best first (`site/static/v1/intl/ee/postcodes.json`, format in
`docs/INTERNATIONAL.md`; looked up in the browser, nothing typed is sent anywhere).

**Source.** Maa- ja Ruumiamet, address data system (ADS), "Aadressid ja posti sihtnumbrid":
[`sihtnumbrid.zip`](https://geoportaal.maaruum.ee/docs/aadress/sihtnumbrid.zip) from the
[geoportal page](https://geoportaal.maaamet.ee/est/ruumiandmed/aadressiandmed/aadressid-ja-posti-sihtnumbrid-p582.html),
one row per current address: `ADR_ID; SIHTNUMBER; LAHIAADRESS; TAISAADRESS; VIITEPUNKT_X;
VIITEPUNKT_Y` (L-EST97, X = easting), refreshed on the 5th of each month (28 MB zip, 1.37 million
addresses, 5,436 postcodes in the 2026-11-05 file). Postcodes are assigned by Omniva; the page
says *"Posti sihtnumbreid haldab Omniva. Vastavalt Omniva määratud sihtnumbri aladele lisatakse
ADSi aadressidele posti sihtnumbrid"* (Omniva manages postcodes; the Land Board adds them to ADS
addresses). We use the Land Board's public extract, not Omniva's own list. Address texts are
read during the build and not kept; only counts per (postcode, settlement) are stored.

**Licence resolved (2026-11-28).** CC0 1.0. Evidence:
- The national open-data portal record of the ADS information system, *Eesti aadressiandmete
  süsteemi infosüsteem*
  ([andmed.eesti.ee API](https://andmed.eesti.ee/api/datasets/6112461d-3b9a-4291-910e-63aec3b3685d)),
  has `"license": "CC0_1.0"` on every distribution, including "Aadressiandmetest maa- ja
  ruumiameti geoportaalis" (the geoportal address pages this file is linked from) and
  "Aadressiandmete süsteemi avalik teenus – väljavõtted" (the extracts).
- The INSPIRE metadata record
  ([b0bd266e-…](https://metadata.geoportaal.ee/geonetwork/srv/est/catalog.search#/metadata/b0bd266e-b4c6-45db-b7ea-f47486b6258b))
  gives as use constraint *"Creative Commons CC0 1.0 Üldine
  (https://creativecommons.org/publicdomain/zero/1.0/deed.et)"* and *"avaliku juurdepääsu
  piirangud puuduvad"* (no public-access restrictions).
- The Land Board's general terms (§ 2.5, see "Land Board terms" above) also allow publication.
CC0 needs no credit, but the source is credited in `meta.json.sources` as "(postcode search
only)" with the extract date. `postcodes.json` also carries system names from the Health Board
register, so it stays under the folder's CC BY-SA 3.0.

**Matching** (`pipeline/sql/intl/ee/04_postcode.sql`, header is the specification):
1. Every address point is placed in a settlement unit polygon (99.99% placed).
2. A register system serves the postcode when its area-served text names one of the postcode's
   settlements (same settlement and municipality) or the whole municipality (a line with no
   settlement, e.g. "Tallinn", "Viimsi vald, Harju maakond"). Settlements with fewer than 3 of the
   postcode's addresses are ignored. Ranked by the postcode's addresses in the settlements the
   system names, then named settlement before whole municipality, then consumers; at most 6.
   Note: "serves *place* · *n* people".
3. If no system names any of them, the 3 largest systems in the municipality holding most of the
   postcode's addresses are listed, marked "in *municipality*; area not matched".
4. Systems with 0 consumers (factories) and mineral-water bottling systems are left out.

**Match rate (2026-11-28 build).** All 5,436 postcodes lead somewhere; 1,768 (32.5%) through a
named settlement or municipality, covering 76.6% of addresses. The rest are mostly rural postcodes
where no register system names the villages (many homes there are on private wells, which are not
in the register) and get the municipality fallback. `postcodes.json` is 1.4 MB (≈50 kB gzipped).
Examples: 51007 → Tartu linna ühisveevärk; 80010 → Pärnu, Audru, Paikuse, Sindi, Sauga, Tammiste
ühisveevärk; 93819 → Kuressaare Veevärk; 10621 (Mustamäe tee 51, Tallinn) → Tallinna pinnavee
piirkond ja Harku, then the smaller systems named for the districts the postcode touches;
45201 → Kadrina aleviku veevärk. `POSTCODE_CHECKS` in `pipeline/intl/ee.py` test these.

**Caveats.** Areas served are free text written by the Health Board, so a system can be missed
when its text uses another spelling, or listed when it serves only part of a settlement (a
Tallinn district postcode lists the city system and the district's small systems). A rural
postcode can span several villages with different systems; all are listed. Fallbacks may not
reach the address at all.

## Data quality

- **2026 is thin.** The file is updated daily but its newest sampling is 2026-08-25 (95 days
  before the build) and 2026 has about half the samplings per month of 2023–2025 (2,045 to
  August). The Health Board gives no reason; the country home says so. `CHECKS` allow
  data_through up to 185 days old.
- **Units vary** for the same parameter (`µg/l`, `μg/l`, `ug/l`; a few metals in `mg/l`). Units
  are normalised for display only; verdicts are the inspector's.
- **Values** include `ei leitud` (not found), `ei esine` (absent), `&lt;3` (HTML-escaped twice;
  unescaped) and `-`.
- **107 results** carry the verdict "Kvaliteediklass I" (a quality class, not pass/fail); they
  are kept but never count as failures.
- **134 samplings** of natural mineral and spring-water bottling systems are left out.
- **Resolution across sampling points:** a failure at one point counts as resolved when a later
  sample of the same parameter anywhere in the system passes (as for France).
- **Areas served** are free text; the county is taken from it, or from the settlement units when
  the text names only a city (Tallinn).
- **Inspector's notes** (*inspektori_markused*) are shown verbatim in Estonian on system pages,
  where they exist. Inspector names, sampler names and operator phone/e-mail are not published.

## Refresh

`uv run python -m pipeline.intl.ee --refresh` re-downloads the register, the four yearly sample
files, the settlement units and the postcode extract (≈100 MB), then builds, checks and exports. A failed check stops
the export. Then rebuild the site.

## Open questions / owner actions

- Ask the Health Board (kesk@terviseamet.ee) which samples are "not subject to publication",
  and why 2026 has fewer published samplings.
- Confirm the regulation text is still the 2023 consolidated version at each refresh (Riigi
  Teataja), and the lead limit change on 12.01.2036.
- Switch Estonia on in `site/src/lib/intl/countries.ts` (`on: true`, add a `mapNote`) and add
  the CC BY-SA note to `/data`.

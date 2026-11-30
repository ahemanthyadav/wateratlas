# Slovenia (`/si`)

A report per drinking-water supply zone (*oskrbovalno območje*) from Slovenia's state
drinking-water monitoring (*Monitoring pitne vode*, MPV). Pipeline
`pipeline/intl/si.py` + `pipeline/sql/intl/si/`; database `data/intl/si.duckdb`; raw
files `data/raw/intl/si/`; dated copies `data/snapshots/intl-si/<Last-Modified>/`;
published files `site/static/v1/intl/si/`; site `site/src/routes/(content)/si/`,
`site/src/lib/intl/si.ts`, `site/src/lib/intl/si/`.

**State: built, not published. No licence is stated for the source; only derived
per-zone summaries are published (see Licence findings and Owner actions).**

## Sources and licences

| Source | Publisher | Used for | Licence |
|---|---|---|---|
| [mpv.si/rezultati](https://mpv.si/rezultati): one spreadsheet per year, 2013 to the current year (2022 is a CSV; 2015 is `.xls`) | NLZOH (Nacionalni laboratorij za zdravje, okolje in hrano), which runs MPV for the Ministry of Health, with NIJZ (Nacionalni inštitut za javno zdravje) | every sample: verdict, zone, operator, users, coordinates, values | **none stated** |
| Same files, sampling-point coordinates | NLZOH / NIJZ | one rounded point per zone (map only) | **none stated** |
| [Uredba o pitni vodi](https://pisrs.si/pregledPredpisa?id=URED8706) (Uradni list RS, 61/23 and 192/26), Priloga 1 | Government, via PISRS | the legal limits in `02_params.sql` | public legal text |

The pipeline reads the 3 files of the window plus 3 earlier ones (2020–2026 in the
first build): ~5 MB in total.

### Licence findings (checked 2026-11-28)

- mpv.si has no licence, terms of use or copyright page. The only legal page is the
  cookie notice ([mpv.si/piskotki](https://mpv.si/piskotki)); the footer links to
  Predstavitev, Program, Rezultati, Poročila, Obvestila and Piškotki only. The results
  page lists the files with no conditions. The contact page names
  Primož Tič, NLZOH, Prvomajska ulica 1, 2000 Maribor, tel. 02 4500251.
- The MPV files are not on the national open-data portal OPSI (podatki.gov.si API
  searches for "pitne vode", "monitoring", "NIJZ" on 2026-11-28 found only an old
  NIJZ municipal indicator and unrelated datasets).
- A third-party site (dragaslovenija.si) republishes the data per municipality with
  "Vir: NIJZ in NLZOH, mpv.si". That shows tolerance, not permission.
- No general reuse rule for public-sector information was relied on: only a statement
  by the publisher would settle it.

**What is published, therefore:** only Water Atlas's derived summaries per supply zone
(counts, latest value per parameter group, failures with date and value, the bottom
line), with the attribution "Vir: NIJZ in NLZOH, Monitoring pitne vode (mpv.si)". No
sample rows, no sample ids, no sampling-point names, addresses or exact coordinates,
and no raw-data download. Map points are the average of a zone's sampling points,
rounded to 0.01° (about 1 km).

## Files and window

- Columns are found by header name (the layout differs per year: 2020 has no
  "Opomba vzorca", the date header is "Vzorčenje dne" in 2020). Every header that is not
  a sample-description column is a parameter. Rows whose first cell is not a sample id
  (`NN/NNNN`) are skipped: these are the unit and limit rows under the header.
- **Units are not read from the files.** The unit row is shifted by one column in most
  years (e.g. in 2026 the unit under "Okus" is the °C of the next column), and the
  2024 file has wrong units further along (manganese "mg/L", boron "µg/L"). Units are
  fixed per parameter in `02_params.sql`, and `check` tests medians of nitrate, arsenic,
  lead, copper, boron, iron, manganese and sodium against those scales.
- Window: the 3 years ending at the latest sample date (`data_through`), not at
  today: 2023-09-01 to 2026-08-31 in the first build. "Recent" = the last 12 months of
  it. Three years because small zones are sampled once or twice a year: 45 zones have a
  single sample in the window, 23 two.
- Values: text such as `<0,0005`, `0.11`, `>80`, `4.2000000000000003E-2`. The
  qualifier (`<`, `>`) is kept; the number is parsed with a decimal comma or point and
  rounded to 5 significant digits. `<x` is never over a limit; `>x` is over when x ≥ the
  limit.
- Coordinates: `x=<northing>, y=<easting>` in the Slovenian grid, read as D96/TM
  (EPSG:3794). The older D48/GK grid would move points by about 500 m, which the 1 km
  rounding hides. 6% of samples in the window have no coordinates; 121 zones (12% of
  zones sampled in the window) have none at all and are not on the map.

## Tables (`data/intl/si.duckdb`)

| Table | One row per | Notes |
|---|---|---|
| `param` | parameter name in the files | key, English name, unit, limit, class (health / indicator / info), card, `valid_from` |
| `sample` | sample | year, NLZOH verdict, date, zone, operator, users, NIJZ region, NUTS 3, lon/lat (WGS84), `in_window`, `recent`, `n_over` |
| `result` | sample × parameter | qualifier, value, limit, `limited` (a limit was in force), `over`, `accepted`, `open` |
| `zone` | supply zone (OO ID) | description from the newest sample; centroid; sample counts |
| `zone_summary` | supply zone | the bottom line and what it rests on; `current`, `replaced_by` |
| `zone_card` | zone × parameter group | headline parameter, latest result, failures, quantified substances |
| `zone_indicator` | zone × indicator parameter | latest result, failures in the window |
| `zone_year` | zone × year | samples, samples marked Neskladen |
| `meta_window`, `meta_counts` | — | window dates, totals |

## The status rule

Defined once in the header of `pipeline/sql/intl/si/04_zone_summary.sql` and worded in
`meta.json` `status_rule`:

- **Health-based** = Uredba o pitni vodi, Priloga 1, Del A (E. coli, enterococci) and
  Del B (chemicals). **Indicator** = Del C. Parameters with no numeric limit ("acceptable
  to consumers and no abnormal change": taste, odour, colour, turbidity, colony count at
  22 °C, TOC) and unregulated substances (benzotriazoles, pharmaceuticals, single PAHs,
  single THMs and HAAs, single PFAS) are shown but never compared.
- Transitional values: lead 10 µg/L and chromium 50 µg/L until 12 January 2036.
  Article 37 applies the limits for PFAS (sum of 20, 0.10 µg/L), uranium, chlorate,
  chlorite, haloacetic acids and bisphenol A from 1 January 2026, so they are applied
  only to samples from that date.
- **act**: for at least one health-based parameter, the zone's latest result in the
  window is over its limit, in a sample NLZOH did not mark compliant.
- **watch**: not act, and any of: a health-based limit exceeded earlier in the window
  with a passing latest result; a health-based value over its limit in a sample NLZOH
  marked compliant (*accepted*, see below); indicator bacteria (coliforms, *Clostridium
  perfringens*, colony count at 36 °C) over their value in the last 12 months; a sample in
  the last 12 months marked *Neskladen* with no value over a numeric limit.
- **ok**: sampled in the window and none of the above.
- **unknown**: no sample in the window. Such zones come from the earlier files.
- Lead counts like any other health-based parameter: the decree's limit applies at the
  consumer's tap, where MPV samples are taken (schools, kindergartens, public
  buildings, homes). The page says a high lead result may come from the building's pipes.
- Chemical indicators (iron, manganese, pH, ammonium, aluminium …) are listed but never
  change the level.

### Distribution (build of 2026-11-28)

| Status | Zones | Users (operator-reported) |
|---|---|---|
| act | 40 | 6,520 |
| watch | 245 | 689,833 |
| ok | 729 | 1,340,819 |
| unknown | 27 | (103,177, mostly old Ljubljana zone numbers) |

Behind "act": E. coli (25 zones), enterococci (25), lead (2: Žlebe–Seničica 15 µg/L,
Mar 2025), metolachlor ESA (2), desethylatrazine (1). Almost all are small village
supplies.

## Published files (`site/static/v1/intl/si/`)

- `meta.json`: window, rule, sources, the files used (heading, URL, Last-Modified),
  counts (zones, users per status, renumbered zones, zones without a map point),
  NUTS-3 table, act drivers.
- `zone/<id>.json` (1,047): the summary, cards, open failures, up to 40 failed results,
  indicator table, samples per year. Renumbered zones keep a page that points to the
  new number.
- `search.json` (1,041 zones; renumbered ones left out), `prerender.json` (`/si` and
  the 1,013 zones sampled in the window that report users).
- `map.geojson`: 920 points, 186 kB. Properties `id`, `name`, `status`, `href`
  (`/si/zone/<id>`), `sub` (operator), `users`.
- `postcodes.json`: poštna številka → supply zones (see Postcode search), ~100 kB.

## Postcode search

The search box on `/si` also takes a *poštna številka* (4 digits, e.g. `4000`) and lists
the supply zones it leads to, from `postcodes.json` (format: `docs/INTERNATIONAL.md`,
"Postcode search"). The lookup runs in the browser.

- **Source:** GURS *Register prostorskih enot* (RPE): postal areas (*poštni okoliši*,
  466 polygons) and municipalities (*občine*, 212), read from the government's ArcGIS
  service `geohub.gov.si/ags/rest/services/TEMELJNE_VSEBINE/GH_Prostorske_enote/MapServer`
  (layers 1535 and 1530) as GeoJSON in WGS84, simplified to ~10 m. e-prostor's own WFS,
  OGC API and JGP download (`ipi.eprostor.gov.si`) answer this client with HTTP 407, and
  the `MDP_DGO_APPS/eUprava_GH_prostorske_enote` service withholds geometry. Raw files
  `data/raw/intl/si/rpe-postni-okolisi.geojson`, `rpe-obcine.geojson`; snapshots under
  `data/snapshots/intl-si-rpe/<date>/`. Fetched once; `--refresh` re-downloads.
- **Licence: CC BY 4.0** (checked 2026-11-28). OPSI dataset page
  (https://podatki.gov.si/dataset/register-prostorskih-enot): "Licencirano pod
  “Priznanje avtorstva (CC BY 4.0)”", publisher Geodetska uprava Republike Slovenije.
  GURS general terms (https://www.e-prostor.gov.si/en/access-to-geodetic-data/, Slovenian
  PDF https://www.e-prostor.gov.si/fileadmin/struktura/EGP/preberi_me.pdf of 19.09.2022):
  "Data from the Surveying and Mapping Authority of the Republic of Slovenia (hereinafter:
  GURS) have the status of public information and are available under the terms of the
  international Creative Commons license 4.0 (recognition of authorship)… any user is
  allowed to use the data from the GURS records for commercial and non-commercial
  purposes, provided they indicates the data source." Required attribution: "Geodetska
  uprava Republike Slovenije, vrsta podatka in čas … oziroma datum stanja zbirke
  podatkov" — in `meta.sources` as "Register prostorskih enot (poštni okoliši, občine),
  stanje <fetch date>" (the service gives no Last-Modified, so the fetch date is the
  stand-in).
- **Matching** (`pipeline/sql/intl/si/05_postcodes.sql`). Supply-zone outlines are not
  published, so a zone is placed by its MPV sampling points (all years on disk, exact
  points, used only for this join and never published), in three tiers:
  1. *in area*: zones with at least one sampling point inside the postal area;
  2. *municipality*: if none, zones sampled in a municipality covering ≥20% of the
     postal area (the largest when none does); note "sampled elsewhere in Občina X";
  3. *nearby*: if still none, the 3 zones with the closest sampling point within 8 km;
     note "sampled N km outside this postal area".
  Within a tier: municipality share or distance, then zones sampled in the window, then
  users (largest first). At most 12 zones per postcode; the operator is the note.
- **Match rate** (build of 2026-11-28): all 466 postal areas lead somewhere; 377 (80.9%)
  through a sampling point inside the area, 71 (15.2%) through the municipality, 18
  (3.9%) only through nearby zones (e.g. 1236 Trzin, 2325 Kidričevo, 5290 Šempeter pri
  Gorici, served by a neighbour's system). Examples: 4000 → Kranj (104), 6000 →
  Rižanski vodovod (172), 2000 → območje 1-MARIBOR (799), 1000 → KLEČE - 1 (1701) and
  11 more VOKA SNAGA / suburban zones, 1236 → DOMŽALE - TRZIN - MENGEŠ (334).
- **File:** `postcodes.json`, ~100 kB (~18 kB gzipped).
- **Caveats.** A sampling point inside a postal area is not proof that the zone serves
  the whole area: small village zones and the main town zone can both appear, and the
  zone serving a given street may be missing (the note says so and points to the
  operator or municipality). P.O.-box-only codes (e.g. 1001) have no area and show "No
  area is known". Zones with no coordinates in any year (121 sampled in the window) can
  never be found by postcode. `check` tests counts, the share matched per tier and four
  known postcodes.

## Data-quality issues

- **NLZOH's verdict vs our limit test.** 93% of samples marked *Neskladen* in the
  window have a value over a numeric limit; the other 56 are flagged for something
  with no numeric limit (taste, odour, colony count at 22 °C) and count as "watch".
  0.9% of over-limit results sit in samples marked *Skladen*: all of them metolachlor
  ESA (11 in the window). NLZOH marks metolachlor ESA above 0.10 µg/L non-compliant in
  some zones and compliant in others, even in the same year; most likely an exemption
  (*odstopanje*) the files do not record. Those results are *accepted*: shown, they make
  the zone "watch", never "act".
- **Zone renumbering.** Ljubljana's zones (JP VOKA SNAGA) got new numbers in 2023
  (164 → 1701 KLEČE - 1 and five others). A zone missing from the window whose name and
  operator reappear under another number is marked `replaced_by` and left out of
  counts, search and the map. Three other VOKA SNAGA zones (1694 HRASTJE/KLEČE - 1,
  167 ŠENTVID-1, 140 KLEČE/HRASTJE/BREST; 96,000 users together) last sampled in 2021–22
  have no same-name successor; they stay "no recent tests" with a callout that the zone
  may have been merged, renumbered or closed. The operator would know.
- **Users** are what the files report for the zone and change between years (the latest
  is used). Zones of one system can overlap; totals are indicative.
- **Names**: the 2023 file lower-cases "Ž" inside upper-case names ("žUSEM"); fixed in
  `03_prepare.sql`. Double spaces in names are collapsed. "Â" mojibake in the 2024
  headers is removed.
- 2 rows in the 2023 file have no sample date and are skipped; 1 value in 2021 is not
  a number (outside the window).
- PFAS: the sum of 20 is in the 2026 file only (83 zones). PFOA and PFOS alone were
  measured in 2023–2024 at a few zones, with no limit then; the card says so.
- The window holds the state monitoring only, about 3,000 samples a year. The operators'
  own checks are far more numerous and are not in any open file.

## Refresh

```bash
uv run python -m pipeline.intl.si --refresh   # re-read mpv.si/rezultati, download changed files
uv run python -m pipeline.intl.si             # rebuild from the files on disk
```

`fetch` reads the results page, takes the newest year and the 6 before it, and
re-downloads a year whose URL changed (the current year's file is replaced under a new
name as months are added, e.g. `Rezultati_MPV_2026_1-8.xlsx`). A failed check stops the
export. New parameter names (pesticides are added most years) fail the check "every
parameter name is in the parameter table": add them to `02_params.sql` with their
class. The `.xls` format (2015) is not supported.

At each refresh, re-check: the decree (PISRS) for amendments to Priloga 1; mpv.si for
any licence or terms statement; whether the files' units still need fixing.

## Open questions and owner actions

1. **Owner action: write to NIJZ / NLZOH asking for reuse terms** for the MPV result
   files (and ideally an open licence such as CC BY 4.0, or a listing on OPSI). Ask
   specifically about: republishing derived per-zone summaries with attribution;
   republishing sample-level rows and sampling-point locations; a supply-zone outline
   layer, if one exists, under an open licence. Contact: NLZOH, Prvomajska ulica 1,
   2000 Maribor (the MPV contact on mpv.si/kontakti) and NIJZ (nijz.si/kontakt). Record the answer here and in `PLAN.md` before publishing.
2. Ask NLZOH how metolachlor ESA is assessed (relevant metabolite or not, exemptions per
   zone), and whether a list of exemptions (*odstopanja*) is public.
3. Confirm the coordinate grid (D96/TM assumed).
4. Ask whether zones 1694, 167 and 140 (Ljubljana) still exist.


## Licence resolved (2026-11-28)

mpv.si has no licence page, but it is public-sector information: monitoring prescribed by the Drinking Water Decree and run by NLZOH, a public body. The Slovenian Access to Public Information Act (ZDIJZ, implementing the EU Open Data Directive) gives everyone the right to reuse freely accessible public information for commercial and non-commercial purposes, free of charge (https://www.gov.si/teme/informacije-javnega-znacaja/). NIJZ publishes its other drinking-water datasets on podatki.gov.si under CC BY 4.0, "Ni omejitev (navedba vira)". Reproduced with attribution; no letter needed.

Owner policy (2026-11-28): where a source states no clear licence, follow what the source's own documentation, portal and national reuse law say, reproduce the data with attribution, and record the evidence here.

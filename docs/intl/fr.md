# France

Report per supply zone (*unité de distribution*, UDI) and per commune, from every official
tap-water sample the regional health agencies (ARS) took since 1 January three years before
the latest year. Rules shared by all countries are in `docs/INTERNATIONAL.md`.

Run: `uv run python -m pipeline.intl.fr [--refresh] [fetch|build|check|export ...]`
(default: all four steps). Site: `/fr`, `/fr/zone/[id]`, `/fr/commune/[code]`.

## Sources and licences

| Source | Publisher | Used for | Licence |
|---|---|---|---|
| [Résultats du contrôle sanitaire de l'eau distribuée commune par commune](https://www.data.gouv.fr/datasets/resultats-du-controle-sanitaire-de-leau-distribuee-commune-par-commune/) — `dis-YYYY.zip` | Ministère chargé de la santé (DGS), SISE-Eaux, via data.gouv.fr | samples, results, limits, conformity flags, operator, commune ↔ zone links | Licence Ouverte 2.0 |
| [API Découpage administratif](https://geo.api.gouv.fr/decoupage-administratif) (`/communes`, `/communes_associees_deleguees`, `/departements`, `/regions`) | Etalab, INSEE data (populations légales) | commune names, populations, département and region names | Licence Ouverte 2.0 |
| [Base officielle des codes postaux](https://www.data.gouv.fr/datasets/base-officielle-des-codes-postaux/) — `codes-postaux.csv` | La Poste, via data.gouv.fr / data.laposte.fr | postcode search only | Licence Ouverte 2.0 |

Licence Ouverte 2.0 is an attribution licence compatible with CC BY; the attribution
strings are in `meta.json.sources`. Its one extra condition: a reuse must not mislead about
the content, source or date of the information, which is why every page shows the data date
and says "a test result, not a legal violation".

**Not used: zone outlines.** The national UDI layer on AtlaSanté is marked "Copyright", most
regional layers say "free use with attribution" without a named licence, and Occitanie's is
restricted. There is therefore no map and no address-to-zone lookup; a visitor finds their
commune and, where several zones serve it, picks the zone by quartier name. Hub'Eau is not
used either: the bulk files hold everything, including the commune ↔ zone links.

## Files and window

- `data/raw/intl/fr/dis-YYYY.zip` for the four years in the window (≈290 MB each; the text
  inside is ≈1.8 GB a year and is extracted one year at a time, loaded, then deleted). Older
  years are removed from `data/raw/` by the fetch step; dated copies stay under
  `data/snapshots/intl-fr/<date>/`.
- **Window:** 1 January of (latest year − 3) to the latest sample date (`meta_window`). In the
  2026-11-26 build: 2023-01-01 to 2026-09-30. Three full years are needed because small zones
  get pesticides, metals and PFAS tested far less often than bacteria (in this build 13,780 of
  23,241 current zones have a lead result in the window and 17,905 a PFAS result).
- `data/intl/fr.duckdb` (≈120 MB). The 35-million-row result table is dropped at the end of
  the build; rebuild (≈15 s) to query it.

## Map

`communes.pmtiles` (layer `communes`, z4–10): Etalab's 2026 commune outlines simplified to 100 m
(`communes-100m.geojson.gz`, IGN Admin Express, Licence Ouverte 2.0), with `code`, `name`,
`status` (`commune_summary.worst`, the most serious status among the zones serving the
commune, except `act_some` when only some of them need attention: 1,452 communes, drawn light red), `zones`, `zones_act`. 34,824 of 35,014 outlines match a commune in the data. The map
legend and tooltip say "most serious status among its zones"; it is not a verdict on the commune.
GDAL's default tile limits dropped communes in dense tiles, hence `MAX_SIZE`/`MAX_FEATURES`.

## Tables (`data/intl/fr.duckdb`)

| Table | One row per | Notes |
|---|---|---|
| `meta_window` | build | `built`, `data_through`, `window_start`, `recent_start` (data_through − 12 months) |
| `meta_counts` | build | samples and results in the window |
| `sample` | (sample, zone) in the window | PLV fields; upstream samples appear once per zone they feed |
| `param` | SANDRE parameter code | name, usual limit and unit, card group (`grp`), `headline` |
| `failure` | result outside its limit or reference, per zone | `kind` limit/reference, `micro`, `derog`, `open`, `param_open` |
| `open_failure` | currently failing health-based result | subset of `failure` |
| `zone_card` | (zone, group) tested in the window | latest headline value, `n`, `n_over`, `state` |
| `zone_commune` | (zone, commune) | from the latest year the zone is listed; quartiers joined with "; " |
| `zone_summary` | zone | status and its inputs (definition in `04_zone_summary.sql`) |
| `commune_summary` | commune in the links | zone counts by status (current zones only) |
| `region`, `departement`, `commune_ref`, `commune_old` | INSEE units | from geo.api.gouv.fr |
| `postcode_raw` | (INSEE code, postcode) in La Poste's file | 5-digit codes only |
| `postcode` | (postcode, commune page) | `name`, `pop`, `note` (arrondissement or former commune), `rank` (largest first); `06_postcode.sql` |

Card groups (`02_prepare.sql`): lead (SANDRE 1382), PFAS sum of 20 (8847), nitrate (1340,
plus nitrite 1339 and the nitrate/50 + nitrite/3 rule 6374), arsenic (1369), bacteria
(E. coli 1449, enterococci 6455), pesticides (total 6276, the two triazine sums 6282/6283, and
every parameter whose limit is the 0.1 µg/L or 0.03 µg/L pesticide limit except PFAS,
acrylamide, epichlorohydrin and PAHs), disinfection by-products (THM4 2036 and its four THMs,
chlorate, chlorite, bromate, haloacetic acids), and "other" (every remaining parameter with a
legal limit). Headline values: lead, PFAS sum, nitrate, arsenic, E. coli, total pesticides, THM4.

## The status rule

Defined in the header of `pipeline/sql/intl/fr/04_zone_summary.sql`; worded in
`meta.json.status_rule` and `site/src/lib/intl/fr.ts` (`frVerdict`). A result *fails a limit*
when `valtraduite` is above the `<=` bound or below the `>=` bound of `limitequal` (the
*limite de qualité*, health-based); it *fails a reference* likewise for `refqual` (the
*référence de qualité*, indicator). `valtraduite` turns "<X", "N.D." and "<SEUIL" into 0, so a
non-detect never fails.

- **act** — for at least one health-based parameter (same SANDRE code `cdparametre`), a result
  on the zone's most recent test date for that parameter fails its limit, and the sample is
  not under a *dérogation*. That is, the failure has not been followed by a passing result.
- **watch** — otherwise, any of: an earlier limit failure in the window (a later result of the
  same parameter passed); a limit failure under a *dérogation* (sample flag
  `plvconformitechimique = 'D'`, chemical parameters only); a sample the ARS flagged `N` on
  `plvconformitebacterio` or `plvconformitechimique` with no failing result in the published
  file; a **microbiological** indicator reference failed in the last 12 months (coliform
  bacteria, sulfite-reducing spores: unit "/100 mL").
- **ok** — sampled in the window and none of the above.
- **unknown** — no sample in the window.

Chemical and physical indicator failures (conductivity, calco-carbonic balance, temperature,
pH, turbidity reference, iron, manganese, aluminium, radon …) are listed on the zone page but
**do not** set the level: in the last 12 months alone they touch about two thirds of all
zones, mostly describing the natural character of the water. Without this choice "watch"
would cover 68% of zones and "ok" 14%.

**Current zones.** A zone is `current` when it appears in the commune links of the latest year
or the year before. 622 zones appear only in older lists (probably merged or closed); they keep
a page with a warning and a status, but are left out of commune lists (shown separately) and
national counts.

### Distribution (build of 2026-11-26, current zones)

| Status | Zones | Share |
|---|---|---|
| act | 4,205 | 18% |
| watch | 10,458 | 45% |
| ok | 8,577 | 37% |
| unknown | 1 | <1% |

Behind "act": chlorothalonil R471811 (2,522 zones), chloridazone desphényl (940), total
pesticides (630), chloridazone méthyl desphényl (525), enterococci (369), chlorothalonil
R417888 (368); lead in 189 zones. 1,177 act zones have no pesticide failure. These are real
findings: pesticide metabolites over 0.1 µg/L are widespread in France, and when a
metabolite exceeds the limit but stays below the health value set by ANSES, the ARS usually
allows continued drinking. The data does not say which case applies, so the page tells
visitors to check ARS and town-hall notices and never says "unsafe".

## Published files (`site/static/v1/intl/fr/`)

- `meta.json` — shared shape plus `window_start`, `regions` (status counts by region),
  `act_drivers` (parameters behind the most act zones), `counts.zones_older`.
- `search.json` — 34,842 communes (by population) then 23,863 zones (by estimated size);
  `sub` is the département, or for zones "main commune, département". ≈4.4 MB, ≈0.86 MB
  gzipped; loaded only when the search box gets focus.
- `prerender.json` — `/fr`, the 1,067 communes with ≥10,000 residents, and the 900 current
  zones with the largest estimated population (1,949 paths).
- `zone/<id>.json` — `zone_summary` row (without `est_pop`), `communes`, `cards`, `open`
  (one row per failing parameter), `failed` (newest 60 failures, limit and reference).
- `commune/<code>.json` — `commune_summary` row plus `zones` (with `current`).
- `postcodes.json` — code postal → commune pages, format in `docs/INTERNATIONAL.md`
  ("Postcode search"). 6,188 codes, ≈1.4 MB, ≈0.34 MB gzipped; loaded only when the search box
  text contains a digit.

`est_pop` (commune population split evenly between the zones serving it) is only used to order
search results and choose zones to pre-render. It is not published: France publishes no
population per zone.

## Postcode search

The `/fr` search box also takes a 5-digit *code postal* and lists the commune pages it covers,
largest commune (INSEE legal population) first. The lookup runs in the browser on
`postcodes.json`; nothing typed is sent anywhere.

**Source.** La Poste, [Base officielle des codes postaux](https://www.data.gouv.fr/datasets/base-officielle-des-codes-postaux/)
(file served by [data.laposte.fr](https://data.laposte.fr/datasets/laposte-hexasmal),
`…/laposte-hexasmal/raw`, Latin-1 CSV, `;`-separated): one row per INSEE commune code ×
postcode × *lieu-dit* or commune déléguée (`Ligne_5`). Version of 2026-11-17: 39,192 rows,
35,007 INSEE codes, 6,328 postcodes. Fetched with the other sources, with a dated snapshot.

**Licence evidence** (checked 2026-11-28). The data.gouv.fr dataset record
(`https://www.data.gouv.fr/api/1/datasets/base-officielle-des-codes-postaux/`) gives licence id
`lov2`, which data.gouv.fr's licence list names "Licence Ouverte / Open Licence version 2.0"
(`https://www.etalab.gouv.fr/licence-ouverte-open-licence`). La Poste's own portal
(`https://data.laposte.fr/data-fair/api/v1/datasets/laposte-hexasmal`) states licence
"Licence Ouverte / Open Licence", `https://www.etalab.gouv.fr/licence-ouverte-open-licence`.
It is not ODbL, so there is no share-alike condition; attribution is in `meta.json.sources`
("La Poste – Base officielle des codes postaux", with the file version).

**Matching** (`06_postcode.sql`). Each distinct (postcode, INSEE code) pair leads to a commune
page (`commune_summary`):
1. the INSEE code has a page (almost all rows);
2. Paris, Lyon, Marseille: La Poste uses the arrondissement codes (751xx, 6938x, 132xx); they
   lead to the whole commune (75056, 69123, 13055) with the arrondissement as the note
   ("11e arrondissement"); the commune page lists zones by quartier;
3. a commune nouvelle that has no page because its zones are still linked under a former
   commune's code (Aurseulles, Orée d'Anjou, Porte des Pierres Dorées) leads to every former
   commune of it that has a page, found through `communes_associees_deleguees.chefLieu`, noted
   "former commune, now part of …".

**Match rate.** 6,188 of 6,328 postcodes (97.8%) lead to at least one page, 35,311 pairs. All but
one of the 6,189 postcodes of mainland France and the DOM match (check: ≥99%). Not matched: the
overseas collectivities (French Polynesia, New Caledonia, Wallis-et-Futuna 98xxx;
Saint-Pierre-et-Miquelon 97500) and Monaco (98000), which are not in the water data; and
**83260 La Crau** (Var, ≈18,000 people), which is missing from the ministry's commune ↔ zone
links. A few small or uninhabited communes (the Meuse *villages morts pour la France*, some
Haute-Saône communes) have no page, but their postcodes still match through neighbours.
Checks cover counts, uniqueness, the match rate and known codes (75011, 69003, 13008, 33000,
01400, 97400).

**Caveats.** A postcode is a delivery area, not a water area: the communes listed share a
postcode, not a supply zone, and one commune may have several postcodes (each leads to the same
page). CEDEX codes (businesses, PO boxes) are not in the source and show "No area is known".
Within a commune, the postcode does not choose the zone; the commune page does that by quartier.

## Known data-quality issues

- **Publication suspended in 2026.** The dataset notice says an anomaly was corrected and
  past data back-filled through 2024; 2021–2025 files were re-uploaded in July 2026. The fetch
  step re-downloads any year whose URL changed, so corrections are picked up.
- **Per-result test vs. the ARS verdict:** 99.97% of samples the ARS flagged non-conform have a
  result above its limit by our test, and 0.02% of our limit failures sit in samples flagged
  conform (both are checks). The 12 current zones with a flag but no failing result are
  "watch".
- **Upstream samples.** Samples at a plant or main are reported against every zone they feed
  (`cdreseauamont`, `pourcentdebit`), so one plant result can move many zones together.
- **Lead** is measured at a consumer's tap, typically a handful of samples per zone over
  several years. One high result (often from a building's own pipes) makes a zone "act" until
  a later lead sample passes. Example: Paris CENTRE (075000221) has one lead sample in the
  window, 13 µg/L on 2026-06-01.
- **Future dates**: samples dated after the build date are dropped; `data_through` is the
  latest remaining date.
- **Commune links** are re-issued each year and list only zones sampled that year, which is
  why the "current" rule uses two years.
- **Merged communes** (9 codes in the 2026 links) are matched through
  `communes_associees_deleguees`; they have no population.
- Some parameters (chlorate, turbidity) have different limits depending on the treatment or
  sampling point; each result is compared with the limit written on it.

## Refresh

1. `uv run python -m pipeline.intl.fr` (add `--refresh` to force every download). The
   current-year file is replaced monthly around the 1st; a changed URL triggers a download.
2. Read the check output; a failed check stops before export.
3. Re-check the content notes below, then rebuild the site.

## Open questions

- Zone outlines: ask the DGS / ARS for an explicit open licence on the national UDI layer.
  With it, the site could add a map and an address-to-zone lookup.
- Whether a national register of *restrictions de consommation* or *dérogations* exists in
  open form; it would make "act" closer to the US meaning.
- Population per zone: in AtlaSanté layers only (same licence question).
- Lead limit: 10 µg/L until the EU limit of 5 µg/L applies (by January 2036). The PFAS
  sum-of-20 limit (0.1 µg/L) applies from January 2026. Re-check both at each refresh.
- Whether the French metabolite classification ("pertinent" vs not) changes for
  chlorothalonil R471811; it drives a large share of "act".

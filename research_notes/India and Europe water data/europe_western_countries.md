# National open drinking-water-quality data in Western Europe (UK, France, Germany, Netherlands, Belgium, Ireland, Spain), as of November 2026: could each country feed a Water Atlas-style site?

Scope: seven countries. Researched 2026-11-26. "Confirmed" means I fetched the URL or the API or file and saw the content myself. "Per search snippet" means the claim comes from a search-engine extract of the page and I did not open the page itself. "Inferred" means my own reasoning. EU-level sources (the EEA/WISE Drinking Water Directive reporting) are covered by another researcher.

Water Atlas features used as the yardstick: a register of systems (ID, population); legal violations; lead and PFAS; measured level against the limit; supply-area outlines; address → zone lookup; quarterly change records; CC BY 4.0 redistribution.

---

## 1. France: is there national, sample-level, open data with a commune → supply-zone mapping, lead and PFAS?

### Takeaway
Yes. France is the strongest country in this group by a wide margin and comes closest to the US SDWIS/EPA data. The Ministry of Health publishes every validated ARS compliance sample since 2016. Each record carries its unité de distribution (UDI), a commune ↔ UDI link table, the legal limit, and a per-sample conformity verdict. Updates are monthly, under Licence Ouverte 2.0. Hub'Eau mirrors the same data as a free JSON/CSV API with CORS. UDI polygons exist from the ARS through AtlaSanté, but the licence is "copyright, free use with attribution" rather than a named open licence, and one region marks its layer "restricted".

### Cited findings
- **Dataset.** "Résultats du contrôle sanitaire de l'eau distribuée commune par commune", published by the Ministère des Solidarités et de la Santé. API metadata: `license: "lov2"` (Licence Ouverte / Open Licence 2.0), `frequency: monthly`, temporal coverage starting 2016-01-01, and a "hvd" (EU High-Value Dataset) badge. Confirmed. — [data.gouv.fr API](https://www.data.gouv.fr/api/1/datasets/resultats-du-controle-sanitaire-de-leau-distribuee-commune-par-commune/)
- **Files.** One ZIP per year, `dis-2016.zip` to `dis-2026.zip`, each 240–310 MB, plus a per-département variant. The years 2021–2025 were re-uploaded in July 2026, and the current-year file was replaced on 2026-11-02. Confirmed. — [same](https://www.data.gouv.fr/api/1/datasets/resultats-du-controle-sanitaire-de-leau-distribuee-commune-par-commune/)
- **Data problem in 2026.** The description carries a notice: "L'anomalie identifiée a été corrigée. La diffusion des données a repris. Un rattrapage des données passées a été réalisé jusqu'en 2024 inclus." Publication was therefore suspended for a period and earlier years were backfilled. Confirmed. — [same](https://www.data.gouv.fr/api/1/datasets/resultats-du-controle-sanitaire-de-leau-distribuee-commune-par-commune/)
- **Structure.** Three file types: PLV (samples), RESULT (analysis results, joined to PLV on `referenceprel`), and UDI_COM (the UDI ↔ commune link, used to rebuild results by commune). Updates are monthly at m+1 for the current year and annual for earlier years. The source is the national SISE-Eaux database, which has been run since 1994. France has more than 25,300 UDIs, and the programme takes more than 300,000 samples and about 12 million analyses a year. Confirmed. — [same](https://www.data.gouv.fr/api/1/datasets/resultats-du-controle-sanitaire-de-leau-distribuee-commune-par-commune/)
- **Hub'Eau "Qualité de l'eau potable" API (v1).** Has endpoints `communes_udi` and `resultats_dis`, outputs JSON and CSV, supports CORS and JSONP, and needs no key. The page shows "Dernière alimentation : 15/11/2026 – Dernier prélèvement : 30/09/2026", so the lag is roughly six weeks. Pagination is limited in depth. Confirmed. — [Hub'Eau page](https://hubeau.eaufrance.fr/page/api-qualite-eau-potable)
- **`communes_udi` example (Paris, 75056).** Returns 44 rows mapping commune → `code_reseau` (UDI code, for example 075000221 "CENTRE"), `nom_quartier` (the arrondissements served), `debut_alim`, and `annee` 2026. Confirmed. — [API call](https://hubeau.eaufrance.fr/api/v1/qualite_eau_potable/communes_udi?code_commune=75056&size=3)
- **Lead (code_parametre 1382) in Paris.** 14 results. Each sample record includes:
  - `resultat_numerique` with its unit, and the limit ("<=10 µg/L");
  - the operator (`nom_distributeur` "EAU DE PARIS"), the responsible body (`nom_moa`) and the management unit (`nom_uge`);
  - the `reseaux` (UDI) list;
  - a conformity verdict, `conclusion_conformite_prelevement`, plus separate flags for the bacteriological and physico-chemical limits and references (C/N/S).

  Example: a 2026-06-01 sample at 13 µg/L lead was flagged "Eau d'alimentation non-conforme aux limites de qualité" (`conformite_limites_pc_prelevement: "N"`). The history reaches at least 2019. Confirmed. — [API call](https://hubeau.eaufrance.fr/api/v1/qualite_eau_potable/resultats_dis?code_commune=75056&size=2&code_parametre=1382)
- **PFAS.** `code_parametre=8847` ("Somme de 20 substances perfluoroalkylées (PFAS)", `code_parametre_se` "SPFAS", limit "<=0,1 µg/L") returns 32,750 results nationally. The latest sample in the response was dated 2026-09-30, and results below the detection threshold are coded "<SEUIL". Confirmed. — [API call](https://hubeau.eaufrance.fr/api/v1/qualite_eau_potable/resultats_dis?code_parametre=8847&size=1)
- **UDI polygons.** The DGS publishes a national aggregated layer, "Métropole – Unités de distribution (UDI) – 2023", built from the ARS regional layers, with WFS, WMS, GeoJSON API and download links. Its metadata says "Use constraints: Copyright". Per search snippet. — [AtlaSanté catalogue](https://catalogue.atlasante.fr/geonetwork/srv/api/records/4e35f55a-e09f-4f92-9428-1d8c8ddc9c14)
- **Regional UDI layers.** These carry "Utilisation libre sous réserve de mentionner la source … et la date de sa dernière mise à jour":
  - Hauts-de-France 2024;
  - Bretagne 2025, published 2026-04-02;
  - Nouvelle-Aquitaine 2022;
  - Île-de-France 2022.

  The Occitanie 2023 layer instead says "Access constraints: Restricted", citing L124-4-I-2 of the Code de l'environnement. Bourgogne-Franche-Comté is on a CKAN portal as "Creative Commons Attribution" (SHP, updated 2026-01-06). Per search snippet. — [ARS HdF](https://catalogue.atlasante.fr/geonetwork/srv/api/records/02f0f1ae-110c-4fd7-a4ae-d261de9716fc); [ARS Bretagne](https://geobretagne.fr/geonetwork/srv/api/records/6daf7888-6d31-484e-a231-ad2d52edd52c); [ARS Occitanie](https://catalogue.atlasante.fr/geonetwork/srv/api/records/5c8b1136-538e-43ac-ae14-6fb752d68110); [DataBFC](https://ckan2.data.arnia-bfc.fr/fr/dataset/udi-bfc-2024/resource/1b19ddda-5c39-4064-beca-8f7381bd4ea2)

### Inferences
- **Mapping to Water Atlas.** UDI ≈ PWSID; commune ≈ county, with a many-to-many link table; `nom_distributeur`/`nom_moa` ≈ utility. The per-sample `conformite_limites_*` flags = "exceedance on record", which could drive an act/watch/ok bottom line. Note this is a sample non-conformity, not a formal enforcement record like an SDWIS violation.
- **No enforcement layer.** I found no national open register of formal enforcement, derogations or restrictions (*dérogations*, *restrictions de consommation*). An "act" level would have to come from sample non-conformities alone.
- **Address search** can be built: geocode with the BAN (national address base) or Census-style tools, find the commune, then use UDI_COM. This gives several UDIs for large cities. Point-in-polygon on the UDI layers would be more precise wherever those layers are openly licensed.
- **Volume.** About 300 MB compressed per year; the 2016–2026 run is roughly 3 GB compressed. Monthly cadence supports quarterly change records.

### Gaps
- I did not open a ZIP to list its exact columns or population fields. Whether UDI population is in the data.gouv files (rather than only in the AtlaSanté polygons, which mention a population field) is unverified.
- The licence of the national DGS UDI polygon layer is "Copyright" in the metadata. Whether that permits CC BY redistribution is unclear; ask the DGS/ARS.
- I did not verify whether the 2025–2026 national PFAS campaign results are published separately beyond this data stream.

---

## 2. United Kingdom: are zone-level results open, and in what form?

### Takeaway
The picture is fragmented. **Northern Ireland** is the best: OGL CSVs of anonymised individual sample results by water supply zone, plus a postcode → zone lookup by year. **England & Wales**: the DWI publishes national and company-level compliance in its annual reports (OGL), but I could not confirm a DWI-published zone-level open dataset. The water companies' **Stream** platform publishes sample-level tap results geo-anonymised to **LSOA**, not to supply zone. **Scotland**: DWQR annual reports and performance tables (PDF), and Scottish Water's postcode → zone web lookup; I found no bulk zone dataset. Supply-zone boundaries are not openly published as polygons in any of the three, except as a map in NI reports.

### Cited findings
- **DWI reports.** The DWI publishes the Chief Inspector's Report each year around end of June or early July for the previous calendar year, with quarterly reports since 2016. Reports for 2016–2025 are online. They contain "a summary of all results of the water companies regulatory sampling programme and a list of all the cautions and prosecutions". The site states: "All content is available under the Open Government Licence v3.0 except where otherwise stated." Confirmed. — [DWI Annual Report](https://www.dwi.gov.uk/what-we-do/annual-report/)
- **DWI 2025 report, England.** Overall compliance was 99.97%. Annex B covers compliance with standards and Annex C covers compliance failures and events "by site type and by company". 447 compliance failures related to consumer distribution systems. The Compliance Risk Index is published per company. Per search snippet. — [DWI 2025 compliance](https://www.dwi.gov.uk/what-we-do/annual-report/drinking-water-2025/drinking-water-2025-summary-of-the-chief-inspectors-report-for-drinking-water-in-england/compliance-with-water-quality-standards/)
- **Third-party claims (aggregators).** These say DWI data is OGL at "water supply zone level … 1990 onwards … csv, xlsx". I could not verify a primary DWI download for zone-level data, so treat this as unconfirmed. — [Hydrionis (aggregator)](https://hydrionis.com/data/sources/uk-dwi/)
  - A commercial API (MyTapWater) claims 1,614 supply zones and 1.8M postcodes, built from "statutory sampling reported to the DWI" and "each company's annual regulatory publication". This implies the zone data is assembled from per-company publications, not from a single DWI file. — [MyTapWater](https://mytapwater.co.uk/data/)
- **Stream (water companies' open-data platform, ArcGIS Hub).** "Domestic Drinking Water Quality" datasets in a standard schema agreed by the 16 member companies in 2023: `SAMPLE_ID`, `SAMPLE_DATE`, `DETERMINAND`, `DWI_CODE`, `UNITS`, `OPERATOR` (</>), `RESULT`, and `LSOA` or `DATA ZONE`. Per search snippet. — [Stream hub](https://hub.arcgis.com/pages/water-quality); [Yorkshire Water 2025 dataset](https://open-data.org.uk/dataset/stream_water/b9278dad0f1e42b29509fd5aadd531f7_0)
  - The companies chose LSOA instead of supply zone for anonymisation, and state: "Water supply zones are not linked to LSOAs".
  - Yorkshire Water publishes monthly, back to 2022. Wessex Water covers 2016–2025, Southern Water 2016–2026, and others are annual.
  - Formats: CSV, GeoJSON, SHP, ESRI REST.
  - Some results affected by internal plumbing are omitted. — [Southern](https://open-data.org.uk/dataset/stream_water/c5bf5e8411364c308272137b08177872_0); [Wessex](https://open-data.org.uk/dataset/stream_water/9d9900db3b5d484e84e2319fd1c6ca54_0)
- **Yorkshire Water EIR reply, April 2026.** In response to a request, it supplied all water-quality sample data (2024 and 2026 year to date) with a "Water Supply Zones Key" (zone numbers), and noted its postcode lookup and its Stream LSOA data. Zone-level raw data therefore exists, but in this case it was released through an EIR request rather than as a standing open dataset. Per search snippet. — [Yorkshire Water EIR PDF](https://www.yorkshirewater.com/media/zxlpkaiu/peir-237.pdf)
- **Northern Ireland (OpenDataNI, mirrored on data.gov.uk).** Licence "UK Open Government Licence (OGL)", updated 2026-07-23. Resources: Confirmed. — [data.gov.uk](https://www.data.gov.uk/dataset/38a9a8f1-9346-41a2-8e5f-944d87d9caf2/ni-water-customer-tap-authorised-supply-point-results)
  - Customer Tap & Authorised Supply Point Results CSVs for 2022–2025 (about 9–10 MB each), "anonymised individual results … within Water Supply Zones";
  - "Postcode v Zone Lookup by Year" CSV (8 MB);
  - Public Register PDFs by zone;
  - hardness by zone;
  - annual reports back to 2002.
- **NI regulator tables.** The NI regulator (the Drinking Water Inspectorate within DAERA) publishes per-zone contravention tables: number of samples, number of non-compliant tests, cause, remedial action, and whether a restriction was required. NI had 62 supply zones and 1.92M people in 2024. Per search snippet. — [DAERA DWI NI 2024 tables (PDF)](https://www.daera-ni.gov.uk/sites/default/files/2026-02/DWI%20-%20Annual%20Report%202024%20-%20Drinking%20Water%20Quality%20Tables.PDF)
- **Scotland.**
  - DWQR publishes annual reports from 2010 to 2025, with "Performance Tables 2025" (PDF) and a "Summary of Incidents 2025". The pages are marked Crown Copyright. Confirmed. — [DWQR annual report](https://dwqr.scot/information/annual-report/)
  - The 2025 report: 275 water supply zones; 296,935 regulatory tests with 255 failures; lead 4,148 tests with 16 failures in 15 zones; "Sum of PFAS" 1,648 tests, 0 failures. Per search snippet. — [DWQR 2025 report PDF](https://dwqr.scot/media/ed4lxeno/public-supplies-annual-report-2025.pdf)
  - Zone-level results are on Scottish Water's postcode lookup. DWQR says this is "the same data that DWQR used to display using the interactive map". — [DWQR check your local water](https://dwqr.scot/public-water-supply/check-your-local-water-quality/)
- **Reuse terms of supplier websites differ.** A third-party guide says, for example, that Thames Water's terms "require written consent to copy content". Per search snippet; secondary source. — [WaterGrade guide](https://watergrade.co.uk/guides/where-uk-water-quality-data-is-published)

### Inferences
- **For an England & Wales site**, the realistic open inputs are:
  - **Stream LSOA sample data**: measured levels, lead, and PFAS where reported. It maps to LSOA polygons, which are openly available from ONS, so address → LSOA works.
  - **DWI annual report annexes**: company-level failures and enforcement (cautions, prosecutions).

  A true supply-zone layer would need company-by-company scraping or EIR requests, and polygons are not open.
- **Northern Ireland** alone could support zone pages: results CSV + postcode → zone lookup + regulator contravention tables.
- **Scotland** would need scraping of Scottish Water's lookup; its licence was not checked.

### Gaps
- I could not confirm the licence on the Stream datasets. I believe it is a Stream open licence or OGL-like, but it is unverified.
- I could not confirm whether the DWI itself publishes a zone-level CSV.
- I did not check whether PFAS is a determinand in Stream data for 2026 (PFAS became a regulated parameter in England via guidance and the DWI's information letters).
- England & Wales supply-zone polygons: none found openly.

---

## 3. Germany: is there any national dataset?

### Takeaway
No. There is no national sample-level or zone-level open dataset. The Umweltbundesamt (UBA) publishes only aggregate triennial EU-reporting statistics, the latest covering 2020–2022 and dated 2025. Data sits with about 2,500 large supply areas and their operators, mostly as annual-median PDFs. Some Länder hold databases, such as NRW's ZTEIS, but publish only aggregates. A third-party site has scraped operator PDFs into a CC BY 4.0 dataset.

### Cited findings
- **UBA aggregate data.** The latest EU report covers 2020–2022: 2,507 large Wasserversorgungsgebiete (>1,000 m³/day or >5,000 people) serving 74.1M people, 88.6% of the population. The national table is downloadable as PDF or Excel and was last updated 2025-04-07/08. Per search snippet. — [UBA Daten zur Trinkwasserqualität](https://www.umweltbundesamt.de/themen/wasser/trinkwasser/trinkwasserqualitaet/daten-zur-trinkwasserqualitaet); [UBA Qualität aus zentralen Anlagen](https://www.umweltbundesamt.de/daten/wasser/wasserwirtschaft/qualitaet-des-trinkwassers-aus-zentralen); [BMG/UBA Bericht 2020–2022](https://www.umweltbundesamt.de/publikationen/bericht-des-bundesministeriums-fuer-gesundheit-des-5)
- **NRW PFAS (GovData).**
  - The dataset gives 2023 drinking-water PFAS and BPA statistics by Kreis, not by municipality, taken from the state's drinking-water database ZTEIS.
  - Mandatory PFAS-20 testing applies from 2026-01-12 and PFAS-4 from 2028-01-12.
  - Health offices only begin transmitting results to the Land after the limits take effect.
  - Per search snippet. — [GovData NRW PFAS](https://data.gov.de/suche/daten/trinkwasser-und-rohwasserdaten-pfas-nrwa0b27)
- **Sachsen-Anhalt** published a PFAS-20 monitoring report for 2022–2025 (128 samples, no exceedances), as a PDF. Per search snippet. — [LAV Sachsen-Anhalt PDF](https://verbraucherschutz.sachsen-anhalt.de/fileadmin/Bibliothek/Politik_und_Verwaltung/MS/LAV_Verbraucherschutz/hygiene/wasserhygiene/Trinkwasser/Spurenstoffe/Abschlussbericht_PFAS-Monitoring_2026-03-05.pdf)
- **Berlin.**
  - The Berlin open-data portal has Berliner Wasserbetriebe annual medians per waterworks, but only for 2016 (PDF) and 2017 (XLSX), CC BY, last updated 2018.
  - The current 2025 annual medians for nine waterworks, including lead, PFAS-4 and PFAS-20, are a PDF on bwb.de. A postcode lookup is on the BWB site.
  - Per search snippet. — [daten.berlin.de](https://daten.berlin.de/datensaetze/berliner-wasserbetriebe-wasseranalysedaten-der-wasserwerke); [BWB PDF](https://www.bwb.de/de/assets/downloads/analysewerte-wasserwerke.pdf); [BWB PLZ lookup](https://www.bwb.de/de/analysedaten-nach-postleitzahlen.php)
- **Third-party "Trinkwassermonitor" (wasser-evidenz).** CC BY 4.0 CSV/JSON. As of 2026-11-04 it covers 1,564 cities and 33,169 values extracted from operator test-report PDFs (March 2021 to November 2026), with a Zenodo DOI and an API. Its own report says only 505 of 1,500 reports (34%) state PFAS-20. It notes "Die Prüfberichte selbst gehören den Wasserversorgern". It is non-official and not a representative sample. Per search snippet. — [trinkwassermonitor downloads](https://trinkwassermonitor.ink/downloads/); [report 2026](https://trinkwassermonitor.ink/downloads/trinkwasser-report-2026/trinkwasser-report-2026.pdf)

### Inferences
- Germany cannot currently feed an official per-utility site with violations. A site would have to rely on operator PDFs, which are annual medians at the waterworks rather than at the tap, with uncertain reuse rights, or on the third-party compilation.
- There is no open register of exceedances, and no supply-area polygons nationally.
- Mandatory PFAS reporting to the Länder starts in 2026–2027, so state datasets may improve later. This is speculative.

### Gaps
- I did not survey all 16 Länder portals. Bayern (LGL), Baden-Württemberg and Niedersachsen may have more, and Water Atlas should check them before ruling Germany out entirely.

---

## 4. Netherlands: RIVM / ILT / REWAB

### Takeaway
There is a national open dataset, but it is coarse. RIVM publishes annual-mean concentrations **per pumping station** (2012 to present, only values above the detection limit), as an INSPIRE dataset with "no restrictions" on use. The underlying REWAB database (since 1992) holds aggregated results and is not open: research use needs Vewin approval. The ILT's annual report lists exceedances (normoverschrijdingen) in an annex. With only ten drinking-water companies, utility-level coverage is simple. Distribution-area polygons and an address lookup appear to be company-specific; not verified.

### Cited findings
- **RIVM dataset.** "Kwaliteit van drinkwater in Nederland (2012 – heden) (INSPIRE)": "jaargemiddelde concentraties van stoffen in het drinkwater … per drinkwaterpompstation … Alleen de meetresultaten boven de detectiegrens", updated annually. Use limitation: "Geen beperkingen" / "Geen condities voor toegang en gebruik". Contact: drinkwaterdata@rivm.nl. Per search snippet. — [RIVM metadata](https://data.rivm.nl/meta/1mEnCtdLO/api/records/6e60360d-5502-4edb-bc3d-f8a64324e4be)
- **REWAB.** Companies enter aggregated measurements (min, max, mean) from 1992 onward; use of the data "is subject to conditions … Vewin zal vervolgens bekijken of de REWAB-gegevens gebruikt mogen worden". Per search snippet. — [KWR REWAB](https://www.kwrwater.nl/tools-producten/rewab/)
- **ILT "Drinkwaterkwaliteit 2024"** (dated 2025-11-04): 682,474 legally required measurements with 1,081 normoverschrijdingen (99.84% compliant). Most chemical exceedances were lead, attributed to indoor installations. PFAS is flagged as a source-water risk. Annex A gives a full overview of exceedances. Per search snippet. — [ILT 2024 report PDF](https://www.ilent.nl/site/binaries/site-content/collections/documents/drinkwater/drinkwater/rapporten/drinkwaterkwaliteit-2024/ilt-rapportage-drinkwaterkwaliteit-2024.pdf); [ILT periodieke rapportages](https://www.ilent.nl/onderwerpen/drinkwater/toezicht-drinkwater/periodieke-rapportages)
- **ILT/Vewin benchmarking.** The performance comparison scores companies on a water-quality index and on exceedances from REWAB, using data for 2025 available by 2026-04-01. Per search snippet. — [Protocol Prestatievergelijking 2025](https://www.ilent.nl/site/binaries/site-content/collections/documents/drinkwater/drinkwater/publicaties/protocol-prestatievergelijking-drinkwaterbedrijven-2025/Protocol+Prestatievergelijking+2025+Definitief.pdf)

### Inferences
- A Dutch site could show measured levels per pumping station (including PFAS where above detection), company-level exceedances from the ILT report (PDF), and company service areas.
- It could not show sample-level tap data or a per-zone legal record.
- Treating "Geen beperkingen" as public-domain-like is reasonable, but confirm with RIVM.

### Gaps
- I did not verify the download format of the RIVM dataset (WFS/CSV?).
- I did not verify whether pumping-station ↔ delivery-area polygons or company postcode lookups (for example Vitens, Evides, Brabant Water) are open.
- I did not verify a PFAS-specific national dataset.

---

## 5. Belgium: Flanders (VMM) and Wallonia (SPW)

### Takeaway
Both regions have **open supply-zone polygons**. Wallonia is the stronger of the two: there is a CC BY 4.0 dataset of distribution zones with per-zone quality information and an address lookup tool, updated 2026-11-24. Flanders has 138 leveringsgebieden as open polygons (WFS, OGC API) and per-zone maximum and median values in an annex to the VMM's annual report. Neither region publishes sample-level open data. Brussels (Vivaqua) was not researched.

### Cited findings
- **Wallonia, quality dataset.**
  - "Qualité de l'eau de distribution – Wallonie" (SPW ARNE) is on ODWB (Open Data Wallonie-Bruxelles) under CC Attribution 4.0, updated annually (last 2026-11-24).
  - Formats: CSV, GeoJSON, SHP, Parquet, XLSX and others.
  - It backs a map that lets citizens look up the quality of their water from their address, covering all distribution zones.

  Per search snippet. — [data.gov.be / ODWB](https://data.gov.be/fr/datasets/httpswwwodwbbeexploredatasetzones-de-distribution-en-eau-wallonie)
- **Wallonia, method.** The published values are an annual median per zone, updated each June with the previous year's validated results. Parameters without a standard in force (such as PFAS in 2024) were left out of the 2024 sheets but published in separate reports. Per search snippet. — [Wallonie FAQ](https://environnement.wallonie.be/home/milieux/eau/eau-de-distribution/qualite-de-l-eau-de-distribution/questions-frequentes.html)
- **Wallonia, zone polygons.** The "Zones de distribution en eau – Série" layer (ZDE) carries the Walloon and EU code, category, distributor and a link to the PDF quality report. Formats: SHP, GPKG, FGDB, EPSG:3812. The distributors edit it continuously through ZDEOnMap; last update 2026-09-04. Licence CC BY 4.0. Per search snippet. — [Géoportail Wallonie série](https://geoportail.wallonie.be/catalogue/ee453149-a2d1-483c-814a-7ff73a7e4431.html); [zones layer](https://geoportail.wallonie.be/catalogue/d08e993e-bb1d-4322-a044-2aa7bfc03247.html)
- **Wallonia, zone count and PFAS.**
  - 641 zones as of 2026-01-20, served by 48 distributors.
  - PFAS monitoring of 640 zones ran from September 2023 to the end of 2025, with a full report in March 2026. Periodic PFAS checks at the tap have been required since 2026-01-01.
  - The region states that the 100 ng/L PFAS-20 limit has been met in all zones since January 2024.
  - TFA reports give per-zone values.

  Per search snippet. — [PFAS FAQ](https://environnement.wallonie.be/home/gestion-environnementale/environnement-sante/risques-pour-la-sante/pfas/f-a-q.html); [TFA report June 2026](https://environnement.wallonie.be/files/eDocs%20Environnement/Milieux/Eau/Eau%20de%20distribution/Monitoring%20TFA/4.%20Monitoring%20TFA%20-%203eme%20rapport%20-%20Juin%202026.pdf)
- **Flanders, zones.** 138 leveringsgebieden in 2024; boundaries are re-evaluated yearly and De Watergroep refined its own in 2024.
- **Flanders, quality data.**
  - Annex 2 of the VMM's "Kwaliteit van het drinkwater 2024" (2025-10-23) gives the maximum and median per leveringsgebied per parameter, colour-coded, with a commune → leveringsgebied tab.
  - At the tap, overall compliance was 99.56%. Lead had the most exceedances (1.12%).
  - Operational monitoring found exceedances in some zones for E. coli, enterococci, benzene, chromium, lead, nickel, sum PFAS and pesticides.

  Per search snippet. — [VMM report 2024](https://vmm.vlaanderen.be/publicaties/kwaliteit-van-het-drinkwater-2024); [VMM per leveringsgebied](https://vmm.vlaanderen.be/feiten-cijfers/water/drinkwater/kwaliteit-drinkwater-per-leveringsgebied)
- **Flanders, polygons.** "Leveringsgebieden drinkwater, toestand 01/01/2023" (VMM, through Digitaal Vlaanderen): GML and SHP, free and without registration, plus WFS and OGC API Features at `https://geo.api.vlaanderen.be/DWD-WaterSupplyZones/wfs`. Licence: "Modellicentie voor gratis hergebruik" (the Flemish free-reuse model licence). Per search snippet. — [Vlaanderen dataset news](https://www.vlaanderen.be/digitaal-vlaanderen/update-dataset-leveringsgebieden-drinkwater); [WFS catalogue](https://www.vlaanderen.be/datavindplaats/catalogue/wfs-vlaamse-leveringsgebieden-drinkwater-drinkwaterrichtlijn)
- **Flanders, indicator CSV.** A drinking-water quality indicator CSV is on data.gov.be under the "Open Data License Flanders", updated 2024-12-06. Per search snippet. — [data.gov.be VMM](https://data.gov.be/en/datasets/54a2001b-71ed-4ea6-9fcd-2defbe314822)

### Inferences
- Wallonia could support zone pages with outlines, address lookup and annual medians against limits, plus PFAS and TFA from separate reports.
- Flanders could support zone outlines and annual maximum/median per zone, but only through Excel annexes.
- Neither region has an open per-zone "violation" register; exceedances have to be inferred from maximum > limit. That is weaker than a legal violation record.

### Gaps
- The Flemish 2023 polygon dataset may be out of step with the 138 zones of 2024.
- I did not verify the exact columns of the Walloon ODWB dataset.
- Brussels (Vivaqua) was not researched.

---

## 6. Ireland: EPA Ireland and Uisce Éireann

### Takeaway
Ireland is good. The EPA publishes an annual Excel of **all regulatory monitoring results for every public and private supply**, sample-level with exceedances, on its SAFER-Data portal; 2025 was published 2026-07-30. It also publishes the **Remedial Action List** of supplies needing corrective action, twice a year. Uisce Éireann publishes its 692 supply zones (with population) under CC BY 4.0, and runs a per-zone results search back to 2014. Zone polygons were not confirmed: the open supply-zone file is XLSX. The EPA download licence is a custom "cite the source" condition rather than a standard licence.

### Cited findings
- **EPA SAFER-Data, 2025 file.** "Drinking Water Monitoring Results and Water Supply Details for Ireland – Year 2025": `DrinkingWater_Public_Private_All_Data_2025.xlsx` (20.98 MB). Contents: a listing of invalid parameters, all summary data, parameter types, all schemes by county, and all results. Published on SAFER 2026-07-30. Annual files exist back to at least 2020, with links to earlier years. Per search snippet. — [SAFER 2025](https://eparesearch.epa.ie/safer/iso19115/display?isoID=20267); [SAFER listing](https://eparesearch.epa.ie/safer/dataAndResources/browsePubliclyAvailableResources.jsp?N=437&index=0)
- **EPA SAFER-Data, 2023 file.** Includes "Raw Results for all samples by county and supply" and "Raw Results for all exceedances by county and supply". Per search snippet. — [SAFER 2023](https://eparesearch.epa.ie/safer/iso19115/displayISO19115.jsp?isoID=20247)
- **SAFER licence.** Data "can be downloaded for further use in scientific applications under the condition that the source is properly quoted and cited"; users must accept the "Conditions of Download and Access". This is not a standard open licence, and redistribution on a public website needs checking. Per search snippet. — [SAFER 2025](https://eparesearch.epa.ie/safer/iso19115/display?isoID=20267)
- **EPA "Drinking Water Quality in Public Supplies 2025"** (July 2026). About 4M people on public supplies; 99.8% microbiological and 99.7% chemical compliance; about 9,500 regulatory samples. Appendix B gives zones monitored and zones with exceedances per parameter, for example lead: 690 zones monitored, 27 with exceedances; THMs: 24 zones. Per search snippet. — [EPA 2025 report PDF](https://www.epa.ie/publications/compliance--enforcement/drinking-water/annual-drinking-water-reports/Drinking-Water-in-Public-Supplies-2025.pdf)
- **Remedial Action List (RAL).** "a register of public water supplies that are in need of corrective action". It is updated twice a year (the latest linked is Q4 2025), and the first list in 2008 had 339 supplies. Confirmed. — [EPA RAL](https://www.epa.ie/our-services/compliance--enforcement/drinking-water/remedial-action-list/)
- **Uisce Éireann open data.** "Most datasets are available under a standard Creative Commons Attribution 4.0 licence", with five required attribution statements. "Water Supply Zones Uisce Éireann" is XLSX, last updated 2026-03-30. Per search snippet. — [water.ie open data](https://www.water.ie/open-data)
- **Third-party join.** The 692 public supply zones are keyed by EDEN code, which is also the `Scheme_Code` on the EPA RAL. This allows a join between Uisce Éireann zones and the RAL. Group water schemes are not in the Uisce Éireann file. Per search snippet; third party. — [WaterWatch Ireland data](https://waterwatch.solas33.com/data); [sources](https://waterwatch.solas33.com/sources)
- **Uisce Éireann zone search.** "Search water quality tests back to 2014 using over 100 parameters", per supply zone. A web tool, not bulk data. Confirmed. — [water.ie results](https://www.water.ie/help/water-quality/results/allresults)

### Inferences
- Ireland maps well onto Water Atlas. Supply zone ≈ system (with population); the EPA per-sample results and exceedances give measured levels and "watch" signals; the RAL is a clean "act" list; boil-water notices would also fit.
- The weak points are polygons (not confirmed open), address lookup (the web tool only), and the EPA licence.

### Gaps
- Uisce Éireann zone boundary polygons: not found.
- Boil Water Notice / Do Not Consume open feed: not verified.
- I did not open the EPA xlsx to confirm the column for lead and PFAS. PFAS is regulated under the 2023 Regulations, which suggests it should appear in the data from 2026.

---

## 7. Spain: SINAC

### Takeaway
Spain is much better than expected. The Ministerio de Sanidad publishes annual **sample-level SINAC databases for distribution networks** (2016–2024) as Access files. The 2024 file is a 221 MB ZIP that expands to about 2 GB. Each row carries the sample date, autonomous community, province, municipality, distribution network, managing body, sampling point, bulletin class, analysis type, parameter, value and unit. It also publishes an annual technical report listing all 10,867 supply zones (ZA) with population. The SINAC citizen portal lets users query by municipality. Lag is about one year, and no ZA polygons were found. Regional portals (Aragón, Castilla y León) republish under CC BY 4.0.

### Cited findings
- **Annual downloads.** The Ministry page lists "Bases de datos anuales de la calidad de consumo en agua de red de distribución": `DATOS_2016.zip` … `2021_DATOS.zip` and `INFORMACION_CIUDADANO_2022.zip` … `INFORMACION_CIUDADANO_2024.zip`. The 2024 annual report has the list of ZA, tables, individual parameters and maps. Confirmed. — [Sanidad publicaciones](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/publicaciones/home.htm)
- **2024 file contents.** I downloaded and opened `INFORMACION_CIUDADANO_2024.zip` (221 MB). It contains `datos red 2024 indicadores.accdb` (916 MB) and `datos red 2024 sin indicadores.accdb` (1.17 GB). The table "datos red 2024 indicadores" has these columns: Confirmed (downloaded and parsed locally). — [file](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/publicaciones/docs/INFORMACION_CIUDADANO_2024.zip)
  - Fecha toma de muestra, Laboratorio, Valor cuantificado;
  - Comunidad Autónoma, Provincia, Municipio;
  - Red Distribución (for example "RED DISTRIBUCION-ALBACETE-AB");
  - Organismo gestor (for example "AGUAS DE ALBACETE, S.A.");
  - Punto Muestreo;
  - Clase de boletín (Autocontrol, Otro tipo…);
  - Tipo de análisis;
  - Denominación del parámetro, Unidad de medida.
- **2024 technical report.**
  - 10,867 ZA registered, 9,402 of which notified bulletins; 2.44M bulletins.
  - The SINAC population is 40.5M, 83.3% of the INE population; ZAs under 50 inhabitants are excluded.
  - The ZA is "the information unit".
  - Data entry is done by operators, municipalities and regional health authorities.
  - It is the 20th annual report, under RD 3/2023.

  Per search snippet. — [2024 Informe técnico PDF](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/publicaciones/docs/2024_Informe_AC.pdf); [Anexo I ZA list PDF](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/publicaciones/docs/2024_INFORME_ANUAL_AGUA_DE_CONSUMO_ZA.pdf)
- **SINAC citizen portal.** Lets users query a supply by autonomous community → province → municipality. Confirmed. — [SINAC ciudadano](https://sinac.sanidad.gob.es/CiudadanoWeb/ciudadano/informacionAbastecimientoActionEntrada.do); [SINAC description](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/informacionSinac.htm)
- **Regional republication.** Aragón publishes "Calidad de las aguas de consumo humano. Aragón y España" under CC BY 4.0 on datos.gob.es. Castilla y León publishes zone, infrastructure and quality data under CC BY 4.0, updated annually; it has 1,876 ZA. Its report shows 2,627 "no apta para el consumo" bulletins out of 129,865 in 2025. Per search snippet. — [datos.gob.es Aragón](https://datos.gob.es/es/catalogo/a02002834-calidad-de-las-aguas-de-consumo-humano-aragon-y-espanya); [JCyL open data](https://datosabiertos.jcyl.es/web/jcyl/set/es/salud/calidad-aguas-consumo/1284839789043); [JCyL 2025 report](https://www.saludcastillayleon.es/transparencia/es/transparencia/sanidad-cifras/informes-estadisticos/ordenacion-alfabetica/calidad-aguas-consumo-humano.ficheros/3328423-Calidad%20de%20las%20Aguas%20de%20Consumo%20Humano%202025.pdf)

### Inferences
- **Mapping to Water Atlas.** Red de distribución / ZA ≈ system; municipality ≈ county; organismo gestor ≈ utility. The per-bulletin "apta / no apta para el consumo" classification is the closest thing to a violation flag. I did not confirm that it is in the open file; it may be in the "sin indicadores" table.
- **Parameters.** Lead (plomo) is a standard RD 3/2023 parameter and should be present. PFAS (suma de PFAS / 20 PFAS) became mandatory in 2026 under RD 3/2023, so it will appear only in the 2026 file, likely published around end of 2027. Both points are inferred.
- **Format.** Access .accdb needs mdbtools or access-parser in a pipeline. It is workable but heavy.
- **Licence.** I did not confirm a licence for the Ministry ZIPs. Spain's default for public-sector information (Ley 37/2007 and the sanidad.gob.es legal notice) generally allows reuse with attribution, but this needs checking.

### Gaps
- I did not inspect the "sin indicadores" table schema, the population per network, or the coverage of lead values.
- ZA polygons: none found.
- No API.
- Address → ZA mapping is only by municipality.

---

## Cross-country summary (for the report writer)

| Country | Sample-level open | Unit | Zone polygons open | Exceedance/violation record | Lead | PFAS | Cadence | Licence | Address lookup |
|---|---|---|---|---|---|---|---|---|---|
| France | Yes (2016–), plus API | UDI + commune link | Partly (ARS layers, "copyright, free with attribution"; one region restricted) | Per-sample conformity flags | Yes | Yes (sum of 20, 32k results) | Monthly (~6-week lag) | Licence Ouverte 2.0 | Via commune → UDI |
| UK – NI | Yes (2022–) | Supply zone | No (map in PDF) | Regulator per-zone contravention tables (PDF) | Yes (inferred) | ? | Annual | OGL | Postcode → zone CSV |
| UK – E&W | Yes, via Stream (LSOA-anonymised) | LSOA (not zone) | No | DWI report annexes, by company | Yes (inferred) | ? | Monthly to annual by company | Stream licence unverified; DWI OGL | LSOA (ONS) |
| UK – Scotland | No bulk | Zone (web lookup) | No | DWQR tables (PDF) | Aggregate | Aggregate (0 failures 2025) | Annual | Crown copyright / OGL (unverified) | Scottish Water web |
| Germany | No | Waterworks / operator PDFs | No | No | Per-PDF | Per-PDF; NRW by Kreis | Varies | Varies | Operator sites |
| Netherlands | No (annual means per pumping station) | Pumping station / company | Not verified | ILT annex (PDF) | ILT aggregates | Above-detection means | Annual | "Geen beperkingen" | Not verified |
| Belgium – Wallonia | No (annual medians) | Distribution zone (641) | Yes, CC BY 4.0 | Implicit (median vs limit) | Yes (inferred) | Separate reports | Annual (June) | CC BY 4.0 | Yes (official map) |
| Belgium – Flanders | No (max/median per zone) | Leveringsgebied (138) | Yes (Flemish free-reuse model licence) | Implicit (max vs limit) | Yes | Yes (sum PFAS mentioned) | Annual | Free-reuse model licence / Open Data License Flanders | Commune tab |
| Ireland | Yes (annual xlsx) | Supply zone (692 public) | Not confirmed | Yes: exceedances + Remedial Action List | Yes | From 2026 (inferred) | Annual; RAL twice a year | EPA "cite source" terms; UÉ CC BY 4.0 | UÉ web tool |
| Spain | Yes (annual Access DB, 2016–2024) | Distribution network / ZA / municipality | No | "No apta" bulletins (aggregate; presence in open file unverified) | Yes (inferred) | From 2026 (inferred) | Annual (~1-year lag) | Unverified (regional copies CC BY 4.0) | By municipality |

### Overall inference (ranked fit for a Water Atlas-style site)
1. **France.** Near drop-in.
2. **Ireland.** Results, exceedances, and the RAL as an "act" list.
3. **Spain.** Sample-level, but annual and in Access format.
4. **Wallonia.** Polygons and an address lookup, but annual medians only.
5. **Northern Ireland.**
6. **Flanders.**
7. **England & Wales.** Possible only through Stream's LSOA data.
8. **Netherlands.**
9. **Scotland.**
10. **Germany.** Not feasible from official open data.

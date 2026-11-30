# EU/EEA-wide drinking-water data (status November 2026) — can it feed a European "Water Atlas"?

Scope: pan-European sources only (EU law, EEA, Eurostat/GISCO, EU-wide NGO/academic compilations). National sources are covered by other researchers. Research date: 2026-11-26. "Confirmed" = read on the cited page during this session; "Inferred" = my reasoning, not stated by a source.

## 1. Recast Drinking Water Directive (EU) 2020/2184 — what must be reported/published, and when

### Takeaway
The recast DWD gives the public **per-supplier online information** (Annex IV, applicable from 12 Jan 2023) but this lives on thousands of national/supplier websites in no common format. The only EU-level dataset of drinking-water quality is the annual **Article 18.1(c,d,e) dataset — exceedances, incidents and derogations only, by water supply zone** — reported to EEA Reportnet 3 since 2024. It is "exceptions-only" (no full results for compliant zones), and as of Nov 2026 I found **no public EEA download or published Union-wide overview** of it, only statements that publication was planned for 2026.

### Cited Findings
**Scope / thresholds**
- The directive (and the Art. 18 reporting) covers, as a minimum, all individual supplies providing ≥10 m³/day on average or serving ≥50 persons; the old 98/83/EC "large zone" (>1,000 m³/day or >5,000 people) split no longer applies to reporting — [EEA WISE.DWD guidance (2025), raw markdown](https://raw.githubusercontent.com/eeadata/WISE.DWD.Documentation/HEAD/docs/ExceedancesIncidentsAndDerogations/DWDExceedancesIncidentsAndDerogations.md); confirmed for Germany in [UBA/BMG reporting format v8 (20.03.2025)](https://www.umweltbundesamt.de/system/files/medien/5620/dokumente/uba_bmg_format_fuer_die_berichterstattung_v8d.pdf) ("alle WVG, in denen täglich mindestens 10 m³ … oder mindestens 50 Personen").
- The "10,000 m³/day or 50,000 people" threshold in the directive is **not** a reporting-to-EU threshold; it is the Annex IV point 7 threshold for extra annual consumer info (leakage/efficiency, ownership, tariff structure, complaints statistics) — [Annex IV, Directive 2020/2184 (legislation.gov.uk copy of EU text)](https://www.legislation.gov.uk/eudr/2020/2184/annex/IV).
- Directive in force 12 Jan 2021; application date 12 Jan 2023; "unified material standards at the end of 2026 and final system risk assessments by January 2029" — [European Commission, Drinking water page](https://environment.ec.europa.eu/topics/water/drinking-water_en).

**Article 17 + Annex IV — information to the public (per supplier, online)**
- Art. 17(1): Member States ensure "adequate, up-to-date information" is available in accordance with Annex IV. Art. 17(2): every person supplied receives at least yearly, unrequested (e.g. on invoices or apps): (a) quality info incl. indicator parameters; (b) price per litre and m³; (c) household volume consumed + yearly trends; (d) comparison with average household; (e) a link to the Annex IV website — [Art. 17](https://www.legislation.gov.uk/eudr/2020/2184/article/17).
- Annex IV (online, "user-friendly and customised"): (1) identity of supplier, area and number of people supplied, production method incl. treatment/disinfection (MS may derogate on INSPIRE Art. 13(1) grounds, e.g. security); (2) **most recent monitoring results for Annex I Parts A, B and C parameters, with monitoring frequency and the parametric value; results not more than one year old** (unless monitoring frequency allows otherwise); (3) hardness, Ca, Mg, K; (4) in case of potential danger following an exceedance, health and consumption advice; (5) relevant risk-assessment info; (6) consumer advice (consumption, stagnant water); (7) for suppliers ≥10,000 m³/day or ≥50,000 people: annual leakage/efficiency, ownership, tariff structure, complaint statistics; (8) on justified request, historical data for points 2–3 up to 10 years back, **not earlier than 13 January 2023** — [Annex IV](https://www.legislation.gov.uk/eudr/2020/2184/annex/IV).

**Article 18 — datasets for the Commission/EEA/ECDC**
- Art. 18.1: (a) access-to-water measures and share of population with access — set up by **12 Jan 2029**, update every 6 years; (b) catchment risk assessment (Art. 8) — by **12 July 2027**, every 6 years; domestic-distribution risk assessment (Art. 10) — by 12 Jan 2029, every 6 years; (c) **monitoring results in cases of exceedances** of Annex I Parts A and B, plus remedial actions — annual; (d) **incidents** with potential health risk lasting >10 consecutive days and affecting ≥1,000 people, with causes and remedial actions — annual; (e) all **derogations** under Art. 15(1) — annual. "Where possible, spatial data services as defined in [INSPIRE] shall be used to present the data sets." Art. 18.3: "The EEA shall publish and update a Union-wide overview … indicators …, Union-wide overview maps and Member State overview reports." Art. 18.5: MS may derogate on INSPIRE Art. 13(1) grounds — [Art. 18](https://www.legislation.gov.uk/eudr/2020/2184/article/18/data.xht).
- Commission letter (updated 1 Oct 2024): MS datasets must be updated annually by 12 January; transfer via EEA Reportnet 3, continuously open; "The first Union-wide overview, to be published in June 2025, will include both 2023 and 2024 data sets. The next … June 2026, will cover the 2025 data sets" — [DG ENV letter to DWEG, 21 Oct 2024 (third-party mirror)](https://adr-docs.karlerss.com/0qHqUhV8vjGoRTENC6j9gxUc7NIG31SO/Letter%20ENV%20EEA%20(3)_updated%2001.10.2024.pdf). Same text in the EEA Reporting Obligations Database, which lists frequency "Annually", principal repository Reportnet 3, **"Next report due 30/09/2027"** — [ROD obligation 832](https://rod.eionet.europa.eu/obligations/832).
- Reportnet 3 dataflow for 2025 reporting is dataflow 1994 (GeoPackage templates in its "Supporting documents") — [WISE.DWD guidance 2025](https://raw.githubusercontent.com/eeadata/WISE.DWD.Documentation/HEAD/docs/ExceedancesIncidentsAndDerogations/DWDExceedancesIncidentsAndDerogations.md). Separate guidance exists for 2023–2024 (v2.4 PDF) and 2025 (v1.1 PDF) in the repo — [GitHub eeadata/WISE.DWD.Documentation](https://github.com/eeadata/WISE.DWD.Documentation) (file tree read via GitHub API).
- Reporting implemented nationally, e.g. Sweden: suppliers report exceedances/incidents to Livsmedelsverket 2 Jan–31 Mar each year; Livsmedelsverket reports to EEA — [Livsmedelsverket](https://www.livsmedelsverket.se/foretagande-regler-kontroll/dricksvattenproduktion/rapportering-enligt-drickvattendirektivet/). Germany: new Länder format applies from reporting year 2027; transitional arrangement until 2026 — [UBA/BMG format v8](https://www.umweltbundesamt.de/system/files/medien/5620/dokumente/uba_bmg_format_fuer_die_berichterstattung_v8d.pdf).

**Art. 18.1(c,d,e) data model (field list, 2025 guidance)** — [WISE.DWD guidance 2025](https://raw.githubusercontent.com/eeadata/WISE.DWD.Documentation/HEAD/docs/ExceedancesIncidentsAndDerogations/DWDExceedancesIncidentsAndDerogations.md):
- Reporting unit = **water supply zone (WSZ)**. "The water supply zones to report are those, at least, affected by an exceedance, incident or derogation. Once a water supply zone has been reported, it must continue to be reported in subsequent years" (prefilling tool from 2024).
- `ResponsibleParty`: responsiblePartyIdentifier, organisationName, electronicMailAddress, link.
- `Exceedance`: exceedanceIdentifier, reportingUnitIdentifier, trivialExceedance, trivialExceedanceJustification, parameterCode, exceedanceStartDate, exceedanceEndDate, exceedanceAffectedPopulation, pointOfComplianceType, numberOfSamplesPerYear, remarks, incidentIdentifier, derogationIdentifier.
- `ExceedanceCauseRemedialAction`: exceedanceIdentifier, exceedanceCause, exceedanceRemedialAction, …StartDate, …EndDate, remarks.
- `Incident`: incidentIdentifier, reportingUnitIdentifier, incidentStartDate, incidentEndDate, incidentCategory, incidentAffectedPopulation (QC rejects <1,000), remarks; `IncidentCauseAndRemedialAction`: cause, remedial action, dates.
- `Derogation`: derogationIdentifier, trivialDerogation(+justification), start/end dates, volumeOfWaterSupplied, derogationAffectedPopulation, foodProductionAffected, derogationGrounds, previous-derogation fields, reportingUnitIdentifier, qualityAndMonitoringRequirementIdentifier; `DerogationRemedialAction` (incl. cost); `QualityAndMonitoring` (parameterCode, parameterThresholdValue + unit, samplingFrequency, samplingPeriod, samplingLocationType).
- `MonitoringResult` (only "in case of derogations and exceedances"): reportingUnitIdentifier, phenomenonTimeSamplingDate, parameterCode, resultUom, procedureLOQValue, resultObservedValue, resultQualityObservedValueBelowLOQ, resultObservationStatus, exceedanceIdentifier, derogationIdentifier.
- `WaterSupply`: reportingUnitIdentifier, referenceYear, **populationServed**, volumeOfWaterSupplied.
- Spatial `WaterSupplyZone` (INSPIRE Area Management/Reporting Units theme, GeoPackage): geometry_polygon (**polygon or NULL**), inspireId*, thematicIdIdentifier, lifespan/predecessor/successor fields, wiseEvolutionType, nameText, zoneType, legalBasis*, relatedZoneIdentifier, sizeValue/Uom, link. "If a polygon geometry is not presently available, and the water supply zone is within a given … NUTS 2022 level 3 region, then the water supply zone can simply be associated with a NUTS 3 code." CRS: EPSG 4258, 3035 or 4326.
- Note: no supplier/operator ID or name field in the WSZ table (only zone name + identifier).

**Publication status (as of Nov 2026)**
- EEA Consolidated Annual Activity Report 2025: "Preparations for the first annual report under the Drinking Water Directive are planned for publication in WISE in 2026"; "Country profiles based on reporting data from the nitrates, drinking water and water reuse reporting were developed and will soon be published" — [EEA CAAR 2025](https://www.eea.europa.eu/en/analysis/publications/consolidated-annual-activity-report-2025/th-01-26-028-en-n/@@download/file).
- I did not find a published Union-wide overview, dashboard or downloadable Art. 18 dataset on WISE Freshwater or the EEA Datahub in searches (WISE Freshwater drinking-water URL attempts timed out) — see Gaps.

**New limits relevant to a site**
- Annex I Part B: **PFAS Total 0.50 µg/l** (applies only once technical guidelines under Art. 13(7) exist; MS may use either or both PFAS parameters) and **Sum of PFAS 0.10 µg/l** (20 PFAS listed in Annex III Part B point 3) — [Annex I](https://www.legislation.gov.uk/eudr/2020/2184/annex/I).
- **Lead 5 µg/l** to be met at the latest by **12 January 2036**; 10 µg/l until then — [Annex I](https://www.legislation.gov.uk/eudr/2020/2184/annex/I).
- Other values seen: arsenic 10 µg/l, nitrate 50 mg/l (+ nitrate/50 + nitrite/3 ≤ 1), nitrite 0.50 mg/l, bisphenol A 2.5 µg/l, chlorate 0.25 mg/l (0.70 with chlorine dioxide), boron 1.5 mg/l (2.4 for desalinated) — [Annex I](https://www.legislation.gov.uk/eudr/2020/2184/annex/I).
- EEA: the recast DWD "requires PFAS levels in drinking water to be monitored from 2026 with a limit of 0.5µg/l for total PFAS and 0.1µg/l for the sum of 20 PFAS"; EEA notes values "are not aligned with the most recent knowledge" (EFSA 4 PFAS) and the Commission engaged WHO in 2023 to reassess — [EEA briefing "PFAS pollution in European waters" (modified 7 Aug 2026)](https://www.eea.europa.eu/en/analysis/publications/pfas-pollution-in-european-waters).

### Inferences
- An EU-wide per-zone "bottom line" analogous to SDWIS violations could only be built from the Art. 18.1(c,d,e) data, which is exceptions-only: zones with no exceedance need not appear at all, so absence ≠ compliant and there is no EU register of all zones. This is weaker than SDWIS (which lists every system).
- Because exceedances must be reported annually from 2023 and PFAS limits apply from 12 Jan 2026, the first EU-level PFAS exceedance records would be in the 2026 dataset, reported by Jan 2027 / ROD due date 30 Sep 2027, and published (if the June cadence holds) no earlier than mid-2027.
- The real per-utility quality data (Annex IV) is on supplier websites; any Europe-wide site would need per-country scraping/aggregation, not an EU feed.
- Licence of the eventual EEA overview is likely EEA standard CC BY (see §6), but MS confidentiality flags (Art. 18.5 / INSPIRE 13(1)) may withhold geometry for some zones.

### Gaps
- Could not confirm whether the "June 2025" and "June 2026" Union-wide overviews were actually published, or whether any Art. 18 data is downloadable (EEA Datahub / WISE pages timed out or did not surface it). ROD deliveries page for obligation 832 timed out.
- Whether Reportnet 3 public dataflow 1994 exposes country releases publicly (the public API URL I tried returned 404).
- Text of Art. 25 transposition dates for PFAS (12 Jan 2026) was not read directly; relied on EEA's "from 2026".
- Status of the PFAS Total technical guidelines (Commission guidelines reportedly 2024) not verified.

## 2. Old DWD 98/83/EC triennial reporting (large water supply zones)

### Takeaway
Member States reported per-zone data for large zones (>1,000 m³/day or >5,000 people) every three years (2008–10, 2011–13, 2014–16, 2017–19, 2020–22) to EEA's CDR. The national deliveries are public envelopes on cdr.eionet.europa.eu, but there is no consolidated EEA download; the EU catalogue entry has "No Distributions Available". Usable as historical context only, with heavy per-country cleaning.

### Cited Findings
- Data Dictionary dataset WISE_DWD v1.3 (Jan 2015), reporting obligation ROD 171, 3-year cycles; tables: 01_AnnualMonitoring, 02_MemberState, 03_NationalSummary, 04_NonComplianceInformation (+04_1), 05_NCI_Cause, 06_NCI_Remedial, 08_ProductSpecifiedParameters, 09_PublicInformation, 10_QualityInformation, 11_WaterSupplyZone (+11_1), 12_1–12_3 SmallWaterSupplyZone; formats XML, Excel or TSV uploaded to CDR — [EIONET DD WISE_DWD](https://dd.eionet.europa.eu/datasets/latest/WISE_DWD).
- 11_WaterSupplyZone fields: CountryCode, WSZ_ID, WSZ_Name, WSZ_NUTScoordinates, WSZ_Residents, WSZ_Volume, Year — [DD table DWD_WSZ](http://dd.eionet.europa.eu/datasets/latest/WISE_DWD/tables/DWD_WSZ). 11_1 adds NUTS2 code (2013), LAU2 code, lat/lon, closed flag/reasons/successor ID, link to national fiche — [DD table DWD_WSZ_1](http://dd.eionet.europa.eu/datasets/latest/WISE_DWD/tables/DWD_WSZ_1).
- 04_NonComplianceInformation fields: CountryCode, WSZ_ID, Parameter, DerogationRef, TotalAnalysis, TotalNoncompliances, Maximum, MedianTotalAnalysis, MedianNonCompl, Year — [DD table DWD_NCI](https://dd.eionet.europa.eu/tables/9122).
- Deliveries for 2017–2019 (2021–2022) and 2020–2022 (Dec 2023–May 2025) are listed per country (e.g. France, Germany, Poland, Norway, Iceland) — [ROD 171 deliveries](http://rod.eionet.europa.eu/obligations/171/deliveries). Example envelope: Poland 2017–19 at cdr.eionet.europa.eu/pl/eu/dwd/envxgfq/ — [GIS Poland](https://www.gov.pl/web/gis/raport-o-jakosci-wody-przeznaczonej-do-spozycia-przez-ludzi-za-lata-2017-2019) (envelope fetch timed out for me).
- Commission catalogue entry "Report on the quality of drinking water" (DG ENV) shows **"No Distributions Available"** (updated 10 Dec 2025) — [data.europa.eu](https://data.europa.eu/data/datasets/report-on-the-quality-of-drinking-water?locale=en).
- Synthesis report for **2020–2022** (KWR, completed Sept 2025) covers 27 MS, focuses on large zones; small-zone data only from BG, HU, EL, IE, LU; "data from member states contain reporting gaps"; compliance defined as ≥99% of analyses meeting the standard per parameter — [Synthesis Report 2020–2022 (mirror)](https://euagenda.eu/publications/download/660270). Earlier synthesis report 2011–2013 published 2016 — [GHDx record](https://ghdx.healthdata.org/record/synthesis-report-quality-drinking-water-european-union-2011-2013).
- ECA 2017: large zones = >1,000 m³/day or >5,000 persons; small-zone reporting voluntary; EEA told the Commission it would stop QC/repository support for DWD reporting due to resources — [ECA Special Report 12/2017](https://op.europa.eu/webpub/eca/special-reports/drinking-water-12-2017/en/).
- Coverage example: German large zones served 73.1 M people (88.1%) in 2,485 zones in 2019 — [UBA report 2017–2019](https://www.umweltbundesamt.de/system/files/medien/5750/publikationen/2021-04-06_uug_01-2021_trinkwasserqualitaet_0.pdf); Polish reported zones ~69.5% of population — [GIS Poland](https://www.gov.pl/web/gis/raport-o-jakosci-wody-przeznaczonej-do-spozycia-przez-ludzi-za-lata-2017-2019).

### Inferences
- Zone-level historical data exist but are per-country files in CDR envelopes (XML/Excel), aggregated per parameter per year (counts of analyses and non-compliances, max) — not sample-level and not consolidated; zone IDs/coordinates are points or NUTS codes, not polygons. The 2020–2022 cycle is the last under the old directive.

### Gaps
- Could not verify CDR envelope access/licence (timed out). Did not find a consolidated EEA zone-level download for 2011–2022.

## 3. INSPIRE / spatial: are water supply zone boundaries published?

### Takeaway
Under the new reporting, WSZ polygons are an INSPIRE Area-Management dataset sent to EEA — but only for zones with exceedances/incidents/derogations, polygon optional (NUTS3 fallback). No pan-European WSZ boundary layer is public as far as I found; boundaries must come from national sources.

### Cited Findings
- WSZ spatial data "fall under the scope of the INSPIRE AM Theme (Area Management, Restriction, Regulation Zones & Reporting Units)"; polygon or NULL with NUTS3 fallback; only zones affected by exceedance/incident/derogation must be reported — [WISE.DWD guidance 2025](https://raw.githubusercontent.com/eeadata/WISE.DWD.Documentation/HEAD/docs/ExceedancesIncidentsAndDerogations/DWDExceedancesIncidentsAndDerogations.md).
- Slovenian contractor TC Vode developed the Reportnet 3 WSZ spatial schema, aligned with INSPIRE, "open for reporting for the first time in 2024" — [TC Vode news](https://tcvode.si/reportnet-3-efficient-environmental-data-management-for-the-eu).
- Art. 18.1(b) catchment/abstraction data (due 12 July 2027) adds CatchmentArea polygons, WaterAbstraction ↔ WaterSupplyZone many-to-many links, and safeguard zones; MS "may restrict the publication of the location of safeguard zones … using a confidentialityStatus value" — [WISE.DWD RA/RM guidance](https://eeadata.github.io/WISE.DWD.Documentation/RiskAssessmentWithinCatchmentAreas/DWDRiskAssessmentWithinCatchmentAreas.html).
- Annex IV point (1) allows MS to derogate from publishing supply area info on INSPIRE Art. 13(1) grounds — [Annex IV](https://www.legislation.gov.uk/eudr/2020/2184/annex/IV).

### Inferences
- Utility/Governmental Services (US) INSPIRE theme datasets for water networks may exist nationally in the INSPIRE Geoportal, but they are network/facility data rather than service areas, and coverage varies (not verified).

### Gaps
- Did not query the INSPIRE Geoportal (inspire-geoportal.ec.europa.eu) for national WSZ datasets — time budget.

## 4. EEA Waterbase / WISE SoE, Nitrates — context layers

### Takeaway
Waterbase – Water Quality ICM is a large, openly downloadable (CSV/SQLite) dataset of raw/ambient water measurements (rivers, lakes, groundwater; nitrate, pesticides, PFOS etc.) by monitoring site, 1900–2025. It is source-water context, **not tap water**, and should never drive a utility verdict.

### Cited Findings
- "Waterbase - Water Quality ICM, 2026": ascii (.csv, .txt, .sql) and SQLite; published 7 Jul 2026; temporal coverage 1900–2025 — [EEA Datahub](https://www.eea.europa.eu/en/datahub/datahubitem-view/fbf3717c-cd7b-4785-933a-d0cf510542e1?activeAccordion=1102455).
- Up to 38 countries contribute; downloads in CSV, Excel, SQLite and GeoPackage/shapefile; flows now managed in Reportnet 3 — [WISE SoE data collection](https://water.europa.eu/freshwater/resources/wise-soe-data-collection). Pesticides: 24.6% of surface water bodies and 13.6% of groundwater bodies exceeded thresholds in 2024; groundwater assessed against 0.1 µg/l — [WISE pesticides page (modified 6 Nov 2026)](https://water.europa.eu/freshwater/resources/wise-soe-data-collection/pesticides).
- Nitrates Directive: share of groundwater sites >50 mg/l: 13.3% (2020–23), 14.1% (2016–19), 13.2% (2012–15); all 27 MS had sites above 50 mg/l — [EEA indicator, 19 Nov 2026](https://www.eea.europa.eu/en/analysis/indicators/nitrate-in-groundwater-8th-eap).
- PFOS from Waterbase: 27 countries reported 2010–2022; 51–60% of river sites exceeded the annual average EQS (0.65 ng/l) 2018–2022; EEA says future briefings "may examine … PFAS in drinking water … for which less data are currently available" — [EEA PFAS briefing](https://www.eea.europa.eu/en/analysis/publications/pfas-pollution-in-european-waters).
- Two thirds of EU drinking water depends on groundwater; 22% of groundwater body area failed good chemical status in 2021 — [EEA groundwater briefing, 20 Nov 2026](https://www.eea.europa.eu/en/analysis/publications/groundwater-resilience-securing-the-future-of-europes-water-resources).

### Inferences
- Could support an optional "source water around you" layer (groundwater body nitrate/pesticide status), with clear wording that ambient EQS ≠ drinking-water limits.

### Gaps
- Did not check the exact Waterbase licence string on the datahub item (EEA default is CC BY — see §6).

## 5. Eurostat and GISCO (population, boundaries)

### Takeaway
Eurostat gives only **national** % of population connected to public water supply (env_wat_pop, annual to 2024). GISCO provides NUTS (2003–2024) and LAU (2011–2024, with LAU population) boundaries; administrative-unit downloads carry a **non-commercial + EuroGeographics attribution** clause, not plain CC BY.

### Cited Findings
- `env_wat_pop` "Population connected to public water supply", annual, 1990–2024, updated 3 Jul 2026, DOI 10.2908/ENV_WAT_POP; Germany 99.46% in 2022 (many values estimated) — [Eurostat API](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/env_wat_pop?format=JSON&lang=EN&geo=DE&unit=PC). Geo dimension is "Geopolitical entity (reporting)" (country).
- GISCO NUTS: years 2003–2024; GeoPackage, SHP, TopoJSON, GeoJSON, PBF, SVG; scales 1:1M–1:60M; EPSG 3035/4326/3857; also via GISCO distribution API — [GISCO NUTS](https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/territorial-units-statistics).
- GISCO LAU: annual 2011–2024, "include total resident population figures per LAU where available"; "specific download rules … must be complied with" — [GISCO LAU](https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/local-administrative-units).
- GISCO administrative units (communes, countries, postal codes): right granted "on condition that: the data will not be used for commercial purposes; the source will be acknowledged"; notice "© EuroGeographics for the administrative boundaries"; commercial use → contact EuroGeographics — [GISCO administrative units](https://ec.europa.eu/eurostat/web/gisco/geodata/administrative-units).

### Inferences
- For a non-commercial site, GISCO NUTS/LAU with the EuroGeographics notice is workable; re-publishing derived boundary files under CC BY 4.0 may conflict with the non-commercial clause — prefer national open boundaries or OSM-derived ones if downloads must be CC BY.
- Eurostat statistical tables (not GISCO geodata) are generally reusable with attribution under the Commission re-use policy (believed CC BY 4.0) — not verified this session.

### Gaps
- No regional (NUTS2/3) series for population connected found/verified. Did not read the NUTS-specific copyright text (page excerpt didn't show it) or Eurostat's general licence page.

## 6. Licences (EEA, Eurostat/GISCO)

### Takeaway
EEA content and data are CC BY by default (attribution, no distortion), with third-party exceptions; GISCO boundaries are more restrictive (non-commercial).

### Cited Findings
- "Unless otherwise indicated, the EEA is the owner of copyrights and database rights … and EEA materials are published under the CC-BY license"; re-use free for commercial or non-commercial purposes with acknowledgement; "re-use of certain data may be subject to different conditions" — [EEA legal notice (modified 2 Jul 2026)](https://www.eea.europa.eu/en/legal-notice).
- WISE dashboards carry "EEA standard re-use policy: … re-use … for commercial or non-commercial purposes is permitted free of charge, provided that the source is acknowledged" — [WISE pesticide dashboard](https://water.europa.eu/freshwater/resources/wise-soe-data-collection/dashboards/pesticides-exceedances-by-country-overview-table).
- GISCO administrative units: non-commercial, attribution, © EuroGeographics — [GISCO](https://ec.europa.eu/eurostat/web/gisco/geodata/administrative-units).

### Inferences
- EEA data are compatible with republishing under CC BY 4.0 with attribution; check each datahub item for a non-default licence (CC BY version not stated on the legal notice page).

### Gaps
- Exact CC BY version for EEA (4.0 is common on Datahub items but not stated on the legal notice).

## 7. Pan-European geocoding (brief)

### Takeaway
The public Nominatim server is usable only for low-volume, user-triggered searches with attribution and caching; no autocomplete; ODbL. A Europe-wide production site should self-host Nominatim/Photon or use national geocoders.

### Cited Findings
- Nominatim policy: max 1 request/second absolute; identifying User-Agent/Referer; attribution; ODbL share-alike; end-user-triggered use OK "provided that your number of users is moderate", limits apply to the sum of all users; proxy + caching recommended; **auto-complete forbidden**; systematic/grid queries forbidden; apps must be able to switch service on request; specific restrictions on LLM-generated/no-code use — [OSMF Nominatim Usage Policy](https://operations.osmfoundation.org/policies/nominatim/).

### Inferences
- Photon (komoot, OSM-based, Elasticsearch) can be self-hosted for Europe and supports type-ahead; national geocoders (e.g. BAN in France, PDOK in NL) exist — not verified this session; other researchers cover countries.

### Gaps
- Did not verify Photon public-instance terms or national geocoder licences.

## 8. Existing pan-European PFAS / tap-water mapping projects

### Takeaway
The only Europe-scale PFAS compilation is the **Forever Pollution Project → CNRS PFAS Data Hub (PDH)**: open, daily-updated CSV/Parquet + API, mostly environmental matrices (some drinking water where national data exist). Licence statements are inconsistent across sources (free reuse with citation vs. non-commercial vs. CC BY 4.0).

### Cited Findings
- FPP map: ~23,000 contamination sites and ~21,500 presumptive sites; map last updated 6 Nov 2023; updated data maintained by PDH at CNRS — [FPP map page](https://foreverpollution.eu/map/).
- FPP dataset page: "The data are freely reusable, as long as you cite the Forever Pollution Project and this webpage, and inform Stéphane Horel (Le Monde)" — [FPP Dataset and Maps](https://foreverpollution.eu/map/dataset-and-maps/). IGRAC's copy adds "that no commercial use is made of it" — [IGRAC](https://un-igrac.org/data/dataset/pfas-contamination-2023/). A French reuser (cartepfas.fr) states "Licence CC-BY 4.0 : attribution « Forever Pollution Project »" — [Carte PFAS sources](https://cartepfas.fr/donnees-sources). **Conflicting licence statements.**
- PDH downloads: full dataset as CSV and Parquet; map export with per-substance columns; minimal API at https://pdh.cnrs.fr/api/docs ("can change without notice") — [PDH downloads](https://pdh.cnrs.fr/download/).
- PDH data paper (Peer Community Journal, 22 Jul 2026): "the only compilation of PFAS contamination data at the European scale"; several sources auto-updated monthly, data processed nightly; schema fields: dataset_id, dataset_name, source_text, source_type, source_url, data_collection_method, lat, lon, country, city, name, category, type, sector, date, year, matrix, unit, pfas_values (JSON: substance, CAS, isomer, unit), pfas_sum, details; website code AGPLv3; data snapshot DOI 10.5281/zenodo.19627467 (17 Apr 2026); data repo gitlab.com/pfas-data-hub/pdh-data (DOI 10.5281/zenodo.17672526) — [Martinon et al. 2026](https://peercommunityjournal.org/articles/10.24072/pcjournal.750/).
- PDH about page: project started Jan 2024 at CNRS; FPP drew on >100 sources — [PDH about](https://pdh.cnrs.fr/about/).

### Inferences
- PDH is a candidate PFAS context layer (with "matrix" filter to drinking water where available), but it is not a regulatory dataset and coverage reflects where testing happened; data licence should be confirmed with pdh.cnrs@proton.me before CC BY redistribution.

### Gaps
- Did not research ECHA (restriction dossier data) or Générations Futures, nor any other EU-wide tap-water quality map — none surfaced in searches. Did not verify the explicit licence on the Zenodo record.

## Overall assessment for Water Atlas (inferences)
- **No EU-level equivalent of SDWIS exists**: there is no public EU register of all water supply zones/suppliers with IDs, population and compliance. The new Art. 18 dataset is exceptions-only, zone-based (no supplier field), polygon-optional, and apparently not yet publicly downloadable (Nov 2026).
- A Europe product would have to be built **country by country** from Annex IV supplier publications and national registers/open data; EU sources serve as (a) a common legal frame and limits (Annex I), (b) future exceedance/incident/derogation records per zone once EEA publishes them, (c) context layers (Waterbase, Nitrates, PFAS Data Hub), (d) admin boundaries/population (GISCO/Eurostat, non-commercial clause).
- UK/CH: not covered by EU reporting (UK post-Brexit retains 98/83-era law; Switzerland separate) — brief mention only; Norway and Iceland did report under the old DWD (EEA countries) per [ROD 171 deliveries](http://rod.eionet.europa.eu/obligations/171/deliveries).

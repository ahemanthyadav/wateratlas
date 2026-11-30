# India: groundwater, surface-water, urban-utility and geographic data for a public water-quality site (as of Nov 2026)

Scope: everything for India except Jal Jeevan Mission / WQMIS (covered by another researcher). Research date 2026-11-26. "Confirmed" means I saw it in a primary or official page or document in search results or a fetched page. "Inferred" items are under Inferences. Several government pages (cgwb.gov.in, cpcb.nic.in) timed out on direct fetch, so their content comes from search-result extracts of those same official pages.

## 1. CGWB groundwater quality: well-level data, annual reports, India-WRIS / National Water Data Portal

### Takeaway
CGWB publishes station-level groundwater chemistry (about 15,000 wells a year, including arsenic, fluoride, nitrate, uranium, EC and iron) in machine-readable CSV form, with an API, through the Ministry of Jal Shakti's National Water Data Portal (NWDP, nwdp.nwic.gov.in). The data runs from 1961 to 2025 and is split by state. It is the strongest Indian dataset for a "measured levels against the BIS limit" card. But it describes aquifers at monitoring wells, not what comes out of anyone's tap. It is sampled once or twice a year, and its reuse terms are an NWIC "copyright policy" rather than a named open licence.

### Cited Findings
- **Annual Ground Water Quality Report 2024** (released December 2024, data from the 2023 pre-monsoon sampling) is based on 15,259 monitoring locations. It covers EC, fluoride, arsenic, heavy metals, nitrate and uranium, and is the first report under CGWB's new uniform Standard Operating Procedure. — [PIB, 10 Mar 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2109942&reg=3&lang=2); [CGWB report PDF](https://cgwb.gov.in/cgwbpnm/public/uploads/documents/17363272771910393216file.pdf)
- 2024 report national totals (2023 data): nitrate above 45 mg/L in 19.8% of 15,259 samples (parts of 443 districts); fluoride above 1.5 mg/L in 9.04% (263 districts); arsenic above 10 ppb in 3.1% of 12,626 samples (118 districts); uranium above 30 ppb in 6.6% of 11,445 samples (132 districts). No data for Manipur, Lakshadweep, Ladakh or Sikkim. — [Rajya Sabha USQ 1211 annexure, Mar 2025](https://sansad.in/getFile/annex/267/AU1211_qACPHr.pdf?source=pqars)
- The ministry says districts are flagged where there is an exceedance "in one or more isolated locations". Districts with nitrate over the limit rose from 359 (2017) to 440 (2023), "however there is no evidence to establish its spread". — [Lok Sabha USQ 648, Feb 2025](https://sansad.in/getFile/loksabhaquestions/annex/184/AU648_3TgUhs.pdf?source=pqals)
- **Annual Ground Water Quality Report 2025** (CGWB, Faridabad, November 2025; 2024 data, pre- and post-monsoon). [PDF](https://cgwb.gov.in/cgwbpnm/public/uploads/documents/1762854375262680475file.pdf); [publication page](https://cgwb.gov.in/cgwbpnm/public/publication-detail/1743). The report also says CGWB issues **fortnightly Water Quality Alerts** to state governments and to ICAR, DDWS, CPCB, MoHUA and GSI. — [CGWB AGWQR 2025](https://cgwb.gov.in/cgwbpnm/public/uploads/documents/1762854375262680475file.pdf)
- 2025 report headline figures: 14,978 samples collected in 2024; 71.7% met BIS permissible limits and 28.3% exceeded at least one. Pre-monsoon exceedances: iron 11.71%, manganese 10.94%, uranium 5.34%, arsenic 3.45%, lead 0.93%. — [ET Infra, 1 Dec 2025](https://infra.economictimes.indiatimes.com/news/water/72-of-indias-groundwater-meets-bis-norms-but-states-face-uranium-arsenic-and-nitrate-hotspots-cgwb-report/125685983)
- Uranium in the 2025 report: 3,754 samples. Above 30 ppb in 6.71% pre-monsoon and 7.91% post-monsoon. Punjab had 296 samples, of which 53.04% (pre) and 62.50% (post) exceeded. Nitrate exceeded in about 20.71% of samples nationally, ranging from BDL to 2,070 mg/L. The report covers "approximately 5368 monitoring wells" in the pre/post-monsoon trend exercise. — [New Indian Express, 27 Nov 2025](https://www.newindianexpress.com/nation/2025/nov/27/6250-of-groundwater-samples-from-punjab-have-uranium-levels-above-safety-threshold-limit-report); [Times of India, 26 Nov 2025](https://timesofindia.indiatimes.com/city/chandigarh/62-5-of-punjabs-groundwater-contaminated-with-uranium-report/articleshow/125598348.cms)
  - Conflict: secondary summaries of the 2025 report give inconsistent figures. PWOnlyIAS says nitrate was about 25% and fluoride about 18%, and repeats a fluoride figure under "uranium". VisionIAS says fluoride was 8.05% and salinity 7.23%. Take numbers from the PDF, not from summaries. — [PWOnlyIAS](https://pwonlyias.com/current-affairs/annual-ground-water-quality-report); [VisionIAS](https://visionias.in/current-affairs/news-today/2025-11-29/environment/annual-groundwater-quality-report-2025-released-by-central-ground-water-board-cgwb)
- CGWB's Ground Water Quality page lists downloadable "Ground Water Quality Data" for each year 2019–2024, thematic reports (coastal aquifers, geogenic contamination, uranium, Punjab, nitrate 2019 vs 2023) and a link to India-WRIS for water-quality data. Sampling is "once a year during the premonsoon period". CGWB runs 16 Regional Chemical Laboratories (ICP-MS, AAS). — [CGWB Ground Water Quality page](http://cgwb.gov.in/en/ground-water-quality)
- A CGWB file portal lists half-yearly water-level and water-quality **bulletins** (PDF) by state and year (2010–2026), plus "Yearbook" and "WQ Alerts" sections. — [CGWB bulletin list](http://150.242.13.199/public-file-list/Bulletin)
- **National Water Data Portal** (NWIC, Ministry of Jal Shakti) dataset "Ground Water Quality (Manual – Chemical Parameters), CGWB": one CSV per state, "(1961 – 2025)", format "CSV, API", last updated 5 Nov 2026. Parameters: pH, EC, TDS, CO3, HCO3, alkalinity, Cl, NO3, SO4, PO4, SiO2, F, hardness, Ca, Mg, Na, K, Fe, As, U, Mn, Cu, Pb, Zn, Ni, Cd, Cr. Each record has "the date, station identifier with geographic hierarchy". — [NWDP chemical dataset](https://nwdp.nwic.gov.in/en/dataset/ground-water-quality-manual-chemical-parameters-cgwb-f-gfg)
- A companion physical-parameters dataset (temperature, turbidity) exists in the same per-state CSV layout. — [NWDP physical dataset](https://www.nwdp.nwic.gov.in/dataset/ground-water-quality-manual-physical-parameters-cgwb)
- India-WRIS Data Catalogue: CGWB groundwater quality comes in three series (physical, chemical, biological). The biological series covers BOD, COD, TOC, fecal coliform and total coliform. All are "Manual", "Annual". — [India-WRIS Data Catalogue PDF](https://indiawris.gov.in/downloads/Data%20Catalogue.pdf)
- The India-WRIS API Catalog covers rainfall, river level, groundwater **level**, discharge, reservoir and similar series. Water quality is **not** in the API Catalog's list; it is downloadable through NWDP. — [India-WRIS API Catalog manual](https://indiawris.gov.in/downloads/API%20Catalog_User%20Manual.pdf)
- NWDP says it has "570 APIs" for water datasets. — [NWDP APIs](https://nwdp.nwic.gov.in/dataset_api/home_api_page)
- NWIC is the repository set up in March 2018. India-WRIS was created by MoWR notification of 28 Mar 2018. — [India-WRIS](https://indiawris.gov.in/wris); [NWIC](https://nwdp.nwic.gov.in/en/about/nwicwaterdata)
- Reuse terms for NWDP: "Material featured on this site may be reproduced free of charge in any format or media without requiring specific permission… subject to the material being reproduced accurately and not being used in a derogatory manner or in a misleading context… the source must be prominently acknowledged." — [NWDP Copyright Policy](https://nwdp.nwic.gov.in/footer/copyrightPolicy). One NWDP (CWC) resource page shows "License: Other (Open)". — [NWDP CWC resource](https://nwdp.nwic.gov.in/en/dataset/surface-water-quality-manual-physical-parameters-central-water-commission-cwc/resource/0f3e0188-4fe7-43c0-83ae-278c3a73a661)
- A draft **National Water Data Policy 2026** (dated 20 Mar 2026) supersedes the Hydro-Meteorological Data Dissemination Policy 2018 and commits NWIC to an open data portal with APIs. — [NWDP 2026 draft PDF](https://nwdp.nwic.gov.in/pdf/national-water-data-policy.pdf)
- Ministry position in Parliament: "there is no reporting of contaminated ground water containing hazardous chemicals, being used for drinking in the country on a large scale", and water is a state subject. — [Lok Sabha USQ 2456, Mar 2025](https://sansad.in/getFile/loksabhaquestions/annex/184/AU2456_DIAZy9.pdf?source=pqals)

### Inferences
- The NWDP per-state CSVs are the bulk-download route a pipeline would use. They have station IDs and an administrative hierarchy, so district-level aggregation (as % of wells above a BIS limit) is feasible. That is a natural fit for the "county map" equivalent, not the per-utility report.
- These are monitoring wells in shallow aquifers ("hydrograph network stations"), often not drinking sources. Showing them as "your water" would break the site's content rules. They could feed a "groundwater in your district" context card.
- The "1961–2025" range and the 2024 SOP change both mean methods and parameter coverage differ over time. Arsenic and uranium are analysed on only a subset of samples (12,626 and 11,445 of 15,259 in 2023), so "not tested" must stay distinct from "below limit", as with `pfas_tested` today.
- The NWDP copyright wording (reproduce free, acknowledge the source, no misleading context) is probably compatible in practice with republishing under CC BY 4.0 with attribution. It is not a formal open licence, so the owner should treat it as a risk.

### Gaps
- I could not open the cgwb.gov.in "Ground Water Quality Data – 2024" download (the fetch timed out), so its file format (XLSX or PDF) and whether it carries well coordinates are unconfirmed. I did not see whether the NWDP CSVs carry latitude/longitude per station.
- No documentation found of the NWDP API rate limits or authentication.
- Whether the fortnightly WQ Alerts are published publicly in full (the bulletin portal lists a "WQ Alerts" section) is unverified.

## 2. CPCB National Water Quality Monitoring Programme (rivers, lakes, groundwater) and real-time stations

### Takeaway
CPCB publishes NWMP results each year (2012–2025) as downloadable station-wise tables, split into rivers, medium/minor rivers, groundwater, lakes, canals, coastal, and drains/STPs/WTPs. The data is collected by state pollution control boards. Most sites are deliberately "impact" locations downstream of pollution. Monitoring is monthly for core parameters and twice a year for metals. It is environmental (ambient) monitoring, not drinking water. The data has no explicit open licence on the CPCB page. The 40 real-time Ganga stations are a pilot.

### Cited Findings
- The CPCB NWMP data page has yearly data for 2012–2025, "NWMP Data Updated On: 18 Jun 2026". CPCB states "most of the locations under NWMP are impact locations as per Guidelines for Water Quality Monitoring, 2017", and that monitoring is done by SPCBs/PCCs. — [CPCB NWMP data](https://cpcb.gov.in/nwmp-data/)
- 2024 downloads: water quality of rivers; medium and minor rivers (state-wise); groundwater 2024 (state-wise); lakes/ponds/tanks/wetlands; canals; creek/marine/beach; drains/STPs/WTPs. — [CPCB NWMP 2024](https://cpcb.gov.in/nwmp-data-2024)
- Network size: 4,736 locations (2024–25), of which 2,155 are on rivers (645 rivers), 909 on lakes/ponds/tanks, 227 coastal, **1,233 wells**, and 212 drains/canals/WTPs/STPs. No network in Andaman & Nicobar. — [CPCB Polluted River Stretches report, Sep 2025](https://dste.py.gov.in/ppcc/pdf/Laboratory/PRS-2025.pdf)
- Latest count: 4,922 locations, of which 2,265 are on rivers and **1,271 groundwater**. Core and bacteriological parameters are monitored monthly or bimonthly; heavy metals and pesticides twice a year. CPCB has not set heavy-metal limits for river water. — [Rajya Sabha USQ 541, Jul 2026](https://sansad.in/getFile/annex/271/AU541_JcSCbB.pdf?source=pqars); [Lok Sabha USQ 1449, Feb 2026](https://sansad.in/getFile/loksabhaquestions/annex/187/AU1449_UXOWP2.pdf?source=pqals)
- Network growth: 3,500 (2017–18) → 4,736 (2023–24). — [CPCB brief note on CoP scheme](https://cpcb.nic.in/pcp/briefnote_css.pdf)
- Real-time: 40 Real-Time Water Quality Monitoring stations on the Ganga and its tributaries "on a pilot basis", funded by Namami Gange. — [Rajya Sabha USQ 881, Jul 2026](https://sansad.in/getFile/annex/271/AU881_QsmomV.pdf?source=pqars)
- State boards also publish monthly NWMP sheets. Goa SPCB publishes PDFs per location with about 35 parameters (DO, BOD, coliforms, metals, etc.) and notes such as "DRY" or "LOCATION NOT ACCESSIBLE". Bihar SPCB's PDF includes sampling date, latitude/longitude, water-body type and district. — [Goa SPCB Dec 2024](https://goaspcb.gov.in/wp-content/uploads/2026/01/December-2024-NWMP.pdf); [Bihar SPCB Dec 2024](https://bspcb.bihar.gov.in/NWMP_December_2024.pdf)
- CPCB uses NWMP to identify Polluted River Stretches by BOD against bathing criteria. The 2025 report (Version I, Sep 2025) used 2022–23 data. — [CPCB PRS 2025](https://avantiscdnprodstorage.blob.core.windows.net/legalupdatedocs/47384/CPCB-issued-a-Report-on-Polluted-River-Stretches-for-Restoration-of-Water-Quality-2025-SEP292025.pdf)
- Surface water quality from **CWC** (Central Water Commission) is also on NWDP as monthly manual CSVs per state (for example Tamil Nadu 2026–2030, updated 20 Nov 2026). — [NWDP CWC surface WQ](https://nwdp.nwic.gov.in/en/dataset/surface-water-quality-manual-physical-parameters-central-water-commission-cwc/resource/0f3e0188-4fe7-43c0-83ae-278c3a73a661)

### Inferences
- NWMP's design (impact sites, BOD and coliform focus, bathing-water criteria) makes it unsuitable for a drinking-water bottom line. At most it could feed a "rivers near you" layer, worded as ambient pollution.
- CPCB files appear to be per-year PDF or XLS tables (format unconfirmed, see Gaps). A parser would need to handle different layouts each year and across states; the Goa and Bihar examples already differ.

### Gaps
- The cpcb.nic.in/nwmp-data-2025 page failed to fetch, so I did not confirm whether the yearly downloads are XLSX or PDF, or whether they include coordinates.
- No licence statement was found on the CPCB NWMP pages. Whether CPCB data is also on data.gov.in under GODL was not checked.
- Public access to real-time RTWQM station data (API or dashboard) was not found.

## 3. Urban water utilities: published test results, Pey Jal Survekshan, wards and service areas

### Takeaway
No Indian city utility publishes machine-readable, per-sample tap-water test results comparable to US compliance data. Delhi Jal Board comes closest: daily surveillance PDFs that list every unsatisfactory sample with a house address, plus fortnightly sample-count summaries. They are scanned PDFs, about bacteriological and clarity failures, not chemical levels. Mumbai (BMC) publishes ward-level percent-unfit figures in an annual Environment Status Report. Chennai, Bengaluru, Hyderabad and Pune publish little or nothing systematic. The national Pey Jal Survekshan (485 AMRUT cities) results were **never published**. Ward boundaries exist (community datasets), but no utility service-area polygons were found.

### Cited Findings
**Delhi Jal Board (DJB)**
- "Daily Drinking Water Quality" page: PDF bundles titled "Water samples collection reports on [date range]". The latest listed covers 17–31 Aug 2026, posted 4 Sep 2026. — [DJB Daily Drinking Water Quality](https://delhijalboard.delhi.gov.in/daily-drinking-water-quality)
- Content: "Daily Water Quality Surveillance Report" by zonal lab (Wazirabad, Haiderpur, Bhagirathi/TYR, Greater Kailash, Okhla, Nangloi, Dwarka, Bawana) with total samples, satisfactory and unsatisfactory counts, and **the address of each unsatisfactory sample**, with clarity (clear/turbid/sewage) and residual chlorine. Daily unsatisfactory rates range from 0% to 10.64%. The documents are scanned, so OCR is noisy. — [DJB 17–31 Aug 2026 PDF](https://delhijalboard.delhi.gov.in/sites/default/files/Jalboard/universal-tab/17-31_august.pdf); [DJB 1–10 Jun 2026 PDF](https://delhijalboard.delhi.gov.in/sites/default/files/Jalboard/universal-tab/1-10_june_26.pdf)
- A separate fortnightly "Suo-Moto report" gives sample counts by source type (WTP plant lab, chemical lab, bacteriological lab, public hydrants, UGR/BPS, tube-wells, Ranney wells, domestic houses, complaints, tankers, schools) by water works. For example, 25,289 water samples on 1–15 Aug 2026, plus sewage samples. — [DJB Suo-Moto page](https://delhijalboard.delhi.gov.in/doit/tab-content/drinking-water-quality-suo-moto-report); [DJB 1–15 Aug 2026 PDF](https://delhijalboard.delhi.gov.in/sites/default/files/Jalboard/universal-tab/1-15_august_26.pdf)

**Mumbai (BMC/MCGM)**
- The BMC Environment Status Report 2025–26 describes 150–170 daily samples (200–250 in monsoon) from service reservoirs and distribution points across 24 wards, tested at the municipal lab. Treatment follows IS 10500:2012. — [BMC ESR 2025-26 PDF](https://portal.mcgm.gov.in/irj/go/km/docs/documents/MCGM%20Department%20List/Environment/Docs/BMC%20ENGLISH%20ESR%202025-26.pdf)
- Secondary reporting of the ESR: citywide unfit samples were 0.33% (2021–22), 0.99%, 0.46%, 0.46% and 0.28% (2025–26). Ward-level figures include B ward at 4.03% and H-East at 3.11% (2025–26). BMC logged 1,514 contaminated-water complaints in Jan–Aug 2026. — [RentoMojo blog citing FPJ/ESR](https://www.rentomojo.com/blog/is-mumbai-tap-water-safe-to-drink) (secondary, commercial source; verify against the ESR)

**Chennai (CMWSSB)**
- The Quality Assurance Wing tests about 300 distribution samples a day (doubled in monsoon), with monthly lake source samples. The page links a "Results of Bacteriological Examination" PDF and a "Daily Report of Residual Chlorine in City Water Supply". The lab is NABL-accredited. — [CMWSSB Quality Assurance](https://cmwssb.tn.gov.in/quality-assurance)
- Councillors cited 44 E. coli-positive informal samples (May–Aug 2026), 12 of them from one Nerkundram ward. — [The Hindu, Aug 2026](https://www.thehindu.com/news/cities/chennai/councillors-raise-concern-over-faecal-contamination-of-water/article71401087.ece)

**Bengaluru (BWSSB)**
- "BWSSB tests between 80 and 150 water samples daily, but does not publish ward-wise data on contamination and pipeline leakage" (from a water audit). — [The Hindu, 3 Nov 2026](https://www.thehindu.com/news/national/karnataka/audit-flags-3000-monthly-drinking-water-burden-on-poor-families-in-bengaluru/article71659652.ece)
- BWSSB's public real-time portal shows **treated sewage** (STP) quality, not drinking water. — [BWSSB real-time portal](https://tpro.telsys.in/tpportal/bwssb)

**Hyderabad (HMWSSB) and Pune (PMC)**
- HMWSSB planned 4.32 lakh third-party samples across the CURE region (Jun 2026). Publication of the results was not found. — [New Indian Express, 3 Jun 2026](https://www.newindianexpress.com/cities/hyderabad/2026/Jun/03/432-lakh-water-samples-to-be-tested-across-hyderabad)
- Pune Municipal Corporation's 30th Environment Status Report (2026) flagged excess chlorine in drinking water (Marathi press). — [Loksatta, 31 Jul 2026](https://www.loksatta.com/pune/pune-pmc-environment-report-water-chlorine-manual-scavenging-pune-print-news-rnb-99-6051184/)
- What appears online from PMC, PCMC and CMWSSB is mostly paid single-sample certificates for schools (IS 10500 format), not system data. — [PMC certificate example](https://abhinavcbse.org/wp-content/uploads/2026/09/20260921104756.pdf); [CMWSSB certificate example](https://velammalnexus.com/wp-content/uploads/2026/10/10.WATER-CERTIFICATE.pdf)

**Pey Jal Survekshan (AMRUT 2.0)**
- The survey launched in September 2022, with fieldwork December 2022 – November 2023, covering all 485 AMRUT cities. It captured over 5.21 lakh household responses and assessed 830 water treatment facilities, 941 water bodies and 1,044 used-water treatment facilities. Cities were scored on access/coverage, water quality "of samples at household & water treatment plants", and sustainability. 46 cities were to get "good Water Quality" certificates. — [PIB, 29 Feb 2024](https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2010358&reg=48&lang=2)
- The awards event (5 Mar 2024) was cancelled and "the details of the survey itself have never been published". An official said it is "unlikely" the 2022–23 results will be published and there are no plans to repeat the survey. — [Hindustan Times, 7 Jan 2026](https://www.hindustantimes.com/india-news/water-quality-rankings-sink-without-a-trace-101767726188519.html)
- About ₹16 crore was spent. Findings were "communicated to the states/UTs at the workshop held on Nov 22". — [Times of India, 29 Jul 2025](https://timesofindia.indiatimes.com/india/rs-16cr-spent-on-drinking-water-survey-in-2023-but-report-still-under-wraps/articleshowprint/122963182.cms)
- The pilot (Feb 2021, under JJM-Urban) covered 10 cities: Agra, Badlapur, Bhubaneswar, Churu, Kochi, Madurai, Patiala, Rohtak, Surat, Tumkur. — [Testbook summary](https://testbook.com/question-answer/the-pey-jal-survekshan-under-______-was-launched-b--63f73f176112868b31eb84c5) (secondary)
- Context: a 2026 Indore contamination crisis prompted NHRC involvement and renewed scrutiny of urban water governance. — [Civil Service Gurukul, Oct 2026](https://www.civilservicegurukul.com/daily-updates/daily-news-analysis/indore-water-contamination-crisis-why-indias-urban-water-governance-needs-a-public-health-reset) (secondary; details unverified)

**Ward and service-area boundaries**
- DataMeet Municipal_Spatial_Data: ward GeoJSON/KML for about 28 cities (Ahmedabad, Bangalore, Bhopal, Chennai, Delhi, Hyderabad, Kolkata, Mumbai, Pune and others). They are municipal wards, not census wards. The project licence is CC BY 4.0, but **individual folders differ**: Faridabad and Pune are CC BY-SA 2.5 India, and Pune 2022 traces are also MIT. — [GitHub datameet/Municipal_Spatial_Data](https://github.com/datameet/Municipal_Spatial_Data); [project page](http://projects.datameet.org/Municipal_Spatial_Data); [Faridabad readme](https://github.com/datameet/Municipal_Spatial_Data/tree/master/Faridabad); [Pune readme](https://github.com/datameet/Municipal_Spatial_Data/blob/master/Pune/Readme.md)
- OpenCity (Oorvani Foundation) ward layers are under **ODbL-1.0**. They include Greater Bengaluru (369 wards, notified Nov 2025), Chennai GCC (200), GHMC (145), BMC (24), Kolkata (141), Pune (58) and Ahmedabad (48). These are redistributed via bharatlas. — [bharatlas](https://bharatlas.com/)
- CMWSSB publishes a "Metrowater Operational Area" page (not inspected), but no utility service-area polygon dataset was found. — [CMWSSB](https://cmwssb.tn.gov.in/quality-assurance)

### Inferences
- A per-utility "act / watch / ok" report built like the US one is not feasible in India today. There is no national compliance or violation database for urban suppliers, and utilities publish counts of failed samples, not regulated-contaminant results.
- DJB's address-level unsatisfactory-sample lists could, with OCR and geocoding, support a Delhi-only "recent failed samples near you" feature. They contain household addresses, which is a privacy concern for republishing (see Q7).
- In urban India, municipal ward ≈ utility service unit (one utility per city). City boundary plus ward polygons are the practical stand-in for service areas. Most wards are licensed CC BY or ODbL, and ODbL's share-alike clashes with a single CC BY 4.0 bulk download.

### Gaps
- Kolkata Municipal Corporation and HMWSSB result publication were not checked directly.
- I did not verify the BMC ESR ward-level figures in the PDF itself (only via a secondary blog).
- Whether any Pey Jal Survekshan city-level data leaked or was released by RTI is unknown.
- AMRUT 2.0 GIS master plans (Survey of India lists an "AMRUT 2.0 Project" geodatabase, free only to government users) might contain network or service extents, but they are not public.

## 4. BIS IS 10500:2012: legal status and enforcement records

### Takeaway
IS 10500:2012 is the national drinking-water specification. It sets "acceptable" limits and "permissible limits in the absence of alternate source". It is **not legally mandatory** for urban civic water suppliers. Central guidance (CPHEEO manual, MoHUA answers) tells utilities to conform, but there is no regulator, no compliance reporting and no violation register comparable to SDWIS. I found no enforcement or violation records anywhere for piped supply.

### Cited Findings
- "BIS quality standards are not mandatory for civic agencies engaged in supplying drinking water to houses across the country. Water Supply is a State subject…" BIS also has IS 17482:2020 (Drinking Water Supply Management System). — [PIB, 16 Mar 2022](https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1806713&reg=3&lang=2)
- MoHUA (Jul 2026): "Drinking water supplied in urban areas is required to conform to BIS IS 10500 standards". It lists the causes of contamination (leaks, cross-connections, intermittent supply and negative pressure, and others). — [Rajya Sabha USQ 1644, Jul 2026](https://sansad.in/getFile/annex/271/AU1644_LslGKH.pdf?source=pqars)
- The CPHEEO "Drink from Tap" manual (Part C): utilities "are required to monitor the water quality as per BIS… IS 10500:2012". The 2008 Service Level Benchmarks include "Quality of water supplied 100%". "Regulation of the water sector is often weak"; "only eight states have a public health law/draft in place". — [MoHUA CPHEEO Manual Part C](https://mohua.gov.in/upload/uploadfiles/files/Manual-on-Water-SUpply-and-Treatment-Systems-Drink%20from-Tap-Part-C-Management.pdf)
- The standard itself: IS 10500:2012 (Second Revision), drawing on EU 98/83/EC, US EPA NPDWR and WHO 2008. Values above "acceptable" "render the water not suitable" but "may be tolerated in the absence of an alternative source". Sources above the permissible limit "will have to be rejected". — [IS 10500:2012 (public.resource.org copy)](https://law.resource.org/pub/in/bis/S06/is.10500.2012.pdf)
- The standard was reaffirmed in 2023 with four amendments, and is voluntary under the BIS Act 2016 unless notified. — [RTI Wiki](https://righttoinformation.wiki/rti-for-water-supply-quality) (secondary)
- CPCB has not set heavy-metal limits for river water. — [Rajya Sabha USQ 541, Jul 2026](https://sansad.in/getFile/annex/271/AU541_JcSCbB.pdf?source=pqars)

### Inferences
- The US site's "act" level depends on legal violations. In India the honest equivalent is "a measured result above the IS 10500 permissible limit", which is a finding, not a violation. That is closer to how the US site treats PFAS (`pfas_over`). Wording must avoid "illegal" or "violation".
- The BIS text is copyrighted. The limit values (facts) can be cited, but the standard document cannot be redistributed.

### Gaps
- No state-level enforcement data found (for example, state public-health acts or court/NGT orders against utilities as a dataset).
- Packaged drinking water (FSSAI / IS 14543) was not researched, as instructed.

## 5. Geography: boundaries, LGD codes, Census 2011/2027

### Takeaway
Official boundaries are freely downloadable. Survey of India offers state, district and sub-district boundaries and village boundary databases at ₹0. LGD codes are published monthly on data.gov.in with an API, and NWDP hosts state, district and village boundary files. Community re-packagings (DataMeet, ramSeraph, bharatlas) add LGD joins and modern formats. Licences vary between GODL, CC BY 4.0, CC0, CC BY-SA 2.5 IN and ODbL. Census 2027 enumeration finishes in March 2027, so no new population counts are expected before 2027–28 at the earliest. Census 2011 remains the population base for now.

### Cited Findings
- **Survey of India Online Maps Portal**: Administrative Boundary Database (country or state, up to district or taluk with HQ) and Village Boundary Database (shapefile or GDB) are free (₹0) to all users. The admin boundaries can be downloaded from "Quick Access" without registration. The 1:1M Digital Vector Database costs ₹68,750 for the whole country. — [SoI FAQ](https://onlinemaps.surveyofindia.gov.in/FAQs.aspx); [SoI Pricing](https://onlinemaps.surveyofindia.gov.in/PricingPolicy.aspx); [SoI About](https://onlinemaps.surveyofindia.gov.in/AboutPortal.aspx)
- The SoI website also links a direct "State/District/Sub District Boundary Data-Base of India" .rar and village boundary page, with metadata. — [SoI ABDB page (13 Nov 2026)](https://surveyofindia.gov.in/pages/administrative-boundary-data-base-abdb-)
- The online maps portal showed a notice that all services would be unavailable from 07/10/2025 for an unspecified period. — [SoI products page](https://onlinemaps.surveyofindia.gov.in/Digital_Product_Show.aspx) (current status unknown)
- 2021 Geospatial Guidelines: publicly funded geospatial data "shall be made easily accessible… to all Indian Entities and without any restrictions on their use". "For political Maps of India… SoI published maps or SoI digital boundary data are the standard to be used." — [SoI Geospatial Guidelines](https://onlinemaps.surveyofindia.gov.in/GeospatialGuidelines.aspx); [PIB, 30 Jul 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2150133)
- **LGD**: run by the Ministry of Panchayati Raj with ORGI. It gives unique codes for states, districts, sub-districts, villages, blocks, and rural/urban local bodies and their wards, keeps history, and maps to Census 2011 codes. It shows 5,050 urban local bodies and 24,379 urban villages. There are downloads (PDF/HTML/XLS/ODT, captcha) and a NAPIX API. — [LGD home](https://lgdirectory.gov.in/); [LGD demo stats](https://lgdirectory.gov.in/demo)
- LGD on data.gov.in: Villages, Villages with PIN Codes, Local Bodies, Local Bodies with PIN, Districts. CSV and Data API, "updated on 1st day of every month", released under NDSAP. — [data.gov.in LGD catalog](http://data.gov.in/catalog/local-government-directory-lgd)
- The LGD NAPIX API (for example `delhigw.napix.gov.in/nic/lgd/villages/v1/status/active/page/{page}`) returns `census2011Code`, version and active flags. — [LGD API doc](https://lgdirectory.gov.in/staging/downloadDraftGovernementOrder.do?filename=APIDocumentationforPFMSTeam_1773833265857.pdf)
- NWDP hosts State, District and **Village Boundary** datasets (KML/GeoJSON/SHP). Village Boundary is the top "trending" dataset. — [NWDP home](https://nwdp.nwic.gov.in/); [NWDP state boundary](https://nwdp.nwic.gov.in/dataset/state-boundary)
- DataMeet/maps (states, districts, constituencies) is listed as CC BY 4.0 in aggregators. The GitHub repo shows an MIT LICENSE file. — [GitHub datameet/maps](https://github.com/datameet/maps); [india-geodata source table](https://github.com/yashveeeeeeer/india-geodata)
- ramSeraph/indian_admin_boundaries (LGD, SoI, Bhuvan, PMGSY boundaries) is CC0 1.0 with a request to attribute DataMeet and the government source. — [india-geodata](https://github.com/yashveeeeeeer/india-geodata); [ramSeraph releases](https://github.com/ramSeraph/indian_admin_boundaries/releases)
- bharatlas: LGD 2024 snapshot with 785 districts, licence "CC0-1.0 / CC-BY-4.0". Its national outline is "India-correct by construction (Aksai Chin via J&K/Ladakh, full Arunachal claim)". — [bharatlas](https://bharatlas.com/)
- **Census 2027**: Houselisting (Phase 1) ran 1 Apr – 30 Sep 2026 and is complete in 35 states/UTs. Manipur is deferred. Population enumeration: UP, Punjab, Goa and Uttarakhand from 1 Dec 2026 to 4 Jan 2027 (reference 5 Jan 2027); the rest of India from 25 Jan to 28 Feb 2027 (reference 00:00, 1 Mar 2027). Snow-bound areas were done in Sep 2026. — [PIB, 16 Nov 2026](https://pib.gov.in/PressReleasepage.aspx?PRID=2337054&lang=1&reg=48); [PIB, 30 Mar 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2246847)
- Phase 1 collected "condition of houses, amenities available to the household and assets", which includes household amenities such as water. It was the first digital census; 24.25 lakh houselisting blocks were digitally mapped. — [PIB, 30 Mar 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2246847); [ET Government, 9 Nov 2026](http://government.economictimes.indiatimes.com/news/governance/census-2027-maps-24-25-lakh-houselisting-blocks-across-india-using-special-software/135685469)
- Provisional population totals are "expected" in 2027–2028 according to an independent tracker. **No official release date was found.** — [census2027india.com schedule](https://www.census2027india.com/schedule) (unofficial)

### Inferences
- A district map (the US "county map" equivalent) should use LGD district codes as the key. There are 785 districts per LGD 2024, versus 640 in Census 2011. Data published with Census 2011 codes, such as CGWB's district lists, will need a crosswalk.
- Map display of India's borders is legally sensitive. SoI-standard boundaries are expected for political maps of India, while OSM or other world basemaps may show disputed borders differently. Hosting outside India does not remove the reputational risk.

### Gaps
- The licence on SoI's free boundary downloads (terms of reuse and redistribution) was not confirmed; the Guidelines speak of "Indian Entities".
- No official release date for Census 2027 houselisting tables (which would update drinking-water source data) was found.
- Census 2011 shapefiles from ORGI itself (census GIS) were not checked.

## 6. Address and location lookup

### Takeaway
There is no free, licence-clean Indian address geocoder at street level. Practical options for a static site: (a) PIN-code lookup using the Department of Posts' official **PIN-code boundary GeoJSON** (19,312 polygons, GODL) and the PIN directory with post-office lat/long (data.gov.in API); (b) LGD village/town name search; (c) browser geolocation plus point-in-polygon against district or ward shapes, as the US site does with `lookup.ts`. Public OSM Nominatim is allowed only at 1 request/second for user-triggered searches, with no autocomplete. Mappls and Bhuvan are not suitable for open reuse.

### Cited Findings
- The Department of Posts geofenced all PIN-code boundaries and published "All India PIN Code Boundary geo-json" on data.gov.in (27 May 2025), alongside the "Know Your PIN Code" app and **DIGIPIN** (an open-source grid address code, GitHub CEPT-VZG/digipin, built with IIT Hyderabad and NRSC). — [PIB, 27 May 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2131707&reg=48&lang=2); [data.gov.in catalog](https://www.data.gov.in/catalog/all-india-pincode-boundary-geo-json)
- The data.gov.in PIN boundary file has 19,312 polygons, licensed GODL-India (as repackaged by bharatlas and ramSeraph). — [bharatlas pincodes](https://bharatlas.com/view/datagov_pincodes); [ramSeraph releases](https://github.com/ramSeraph/indian_admin_boundaries/releases)
- An older PostalGIS-derived pincode set has polygons without PIN values, coarse urban polygons, and is missing several NE and hill states. — [ramSeraph releases](https://github.com/ramSeraph/indian_admin_boundaries/releases)
- "All India Pincode directory with contact details along with Latitude and longitude": data.gov.in API (JSON/XML/CSV, sample key limited to 10 records, max 1,000 per call), GODL. — [data.gov.in API](https://data.gov.in/apis/04cbe4b1-2f2b-4c39-a1d5-1c2e28bc0e32); [Swagger](https://www.data.gov.in/backend/dataapi/v1/swagger/04cbe4b1-2f2b-4c39-a1d5-1c2e28bc0e32)
- The plain All India Pincode Directory API lists 155,570 post-office records. — [api.data.gov.in response](https://api.data.gov.in/resource/6176ee09-3d56-4a3b-8115-21841576b2f6?api-key=579b464db66ec23bdd000001b7c61799988d4f2d60cfa2215355205a&fields=districtname%2Cdeliverystatus%2Cstatename%2Cpincode%2Cofficename&format=json)
- Quality: Dataful's compiled version (175,537 rows, Nov 2026) warns that "the source itself has some errors and has a few latitude and longitude points which are plotted outside India's geographic borders". Many branch offices have blank coordinates. — [Dataful](https://dataful.in/datasets/19996)
- **OSM Nominatim** policy: max 1 request/second per application across all users; identifying User-Agent; attribution; ODbL. No client-side autocomplete; no systematic or bulk queries; apps should proxy and cache. — [OSMF Nominatim Usage Policy](https://operations.osmfoundation.org/policies/nominatim/)
- **Bhuvan** API offers village geocoding, village reverse geocoding and postal proximity (with a daily-expiring access token). Bhuvan's Terms of Service forbid redistribution, derivative works and "mass downloads or bulk feeds of any content, including… latitude or longitude coordinates" without written permission. — [Bhuvan API](https://bhuvan-app1.nrsc.gov.in/api/); [Bhuvan home and ToS](https://bhuvan-app1.nrsc.gov.in/)
- **Mappls (MapmyIndia)** offers a "start for free" geocoding API. Premium parameters are not available on signup, and responses depend "on the use-case agreed upon between Mappls & its API consumer". — [Mappls geocoding docs](https://developer.mappls.com/documentation/sdk/rest-apis/mappls-maps-geocoding-rest-api-example/Readme); [Mappls search](https://about.mappls.com/api/search-and-geocoding)
- Free tiers compared (July 2026, vendor blog): Ola Maps 500,000 calls/month free with no card; LocationIQ 5,000/day; Mapbox 100,000 geocodes; Google needs billing. — [maps.guru guide](https://maps.guru/blog/best-maps-api-for-india) (vendor-written, secondary)

### Inferences
- The simplest equivalent of the US flow: the user types a 6-digit PIN or allows geolocation; point-in-polygon against the PIN boundary GeoJSON, then district, then ward. This needs no third-party geocoder and no transmission of what the user typed. It matches the project rule against logging addresses.
- PIN polygons do not nest within districts or wards, so a PIN can straddle several. The UI needs the same "more than one match → show the list" pattern as the US county fallback.
- Bhuvan's ToS makes it unusable as a data source for republishing.

### Gaps
- No terms checked for Ola Maps or LocationIQ on storing results or display requirements.
- DIGIPIN's licence (GitHub repo) was not checked.

## 7. Licensing: GODL, NDSAP, CC BY 4.0 compatibility, DPDP Act

### Takeaway
GODL-India (gazetted 13 Feb 2017) is an attribution-style licence. It grants worldwide, royalty-free reuse, adaptation and commercial use, with a prescribed attribution format, non-endorsement, no warranty, and exemptions for personal data and logos. It has no share-alike clause, so GODL data can be redistributed inside a CC BY 4.0 bundle if each source's GODL attribution is kept. But it cannot be *relicensed* as CC BY. Other sources each have their own terms: NWDP's copyright policy, CC BY-SA 2.5 or ODbL ward files, Bhuvan's restrictive ToS, and the BIS copyright.

### Cited Findings
- GODL §3: "worldwide, royalty-free, non-exclusive license to use, adapt, publish (either in original, or in adapted and/or derivative forms), translate, display, add value, and create derivative works… for all lawful commercial and non-commercial purposes". It applies under the NDSAP mandate to "shareable non-sensitive data… generated using public funds". — [GODL (up.data.gov.in)](https://up.data.gov.in/godl)
- GODL §4 conditions: attribution with DOI/URL/URI (a separate page listing many sources is allowed); non-endorsement; no warranty; no guarantee of continued supply. §5 attribution template: "[Provider], [Year], [Name of Data], [Repository], [Version/Date], [URL]. Published under [Licence]: [URL]". §6 exemptions: personal information; non-shareable or sensitive data; logos and emblems; data under other IP rights; identity documents; RTI §8 data. §7: termination on breach, reinstated if cured within 30 days. — [GODL](https://up.data.gov.in/Godl); [GODL PDF](https://www.data.gov.in/sites/default/files/Government_Open_Data_Use_Licence_India.pdf)
- GODL was gazette-notified on 13 Feb 2017. NDSAP was notified 17 Mar 2012. — [MeitY OGD brochure](https://cdnbbsr.s3waas.gov.in/s3dcf6070a4ab7f3afbfd2809173e0824b/uploads/2025/09/202509011832176293.pdf); [GODL PDF](https://www.data.gov.in/sites/default/files/Government_Open_Data_Use_Licence_India.pdf)
- data.gov.in footer: content "is owned by the respective Ministry/State/Department/Organization and licensed under the Government Open Data License – India". — [data.gov.in API page](https://data.gov.in/apis/04cbe4b1-2f2b-4c39-a1d5-1c2e28bc0e32)
- The OSM wiki states that GODL-India is "ODbL compatible". Wikimedia Commons has a GODL-India template. — [OSM wiki](https://wiki.openstreetmap.org/wiki/Open_Geospatial_Data_from_Government_of_India); [Commons template](https://commons.wikimedia.org/wiki/Template:GODL-India/en)
- NWDP copyright policy: free reproduction with prominent acknowledgement, no misleading use. — [NWDP](https://nwdp.nwic.gov.in/footer/copyrightPolicy)
- DataMeet municipal wards: CC BY 4.0 by default, with CC BY-SA 2.5 India exceptions. OpenCity wards: ODbL. — [DataMeet](http://projects.datameet.org/Municipal_Spatial_Data); [Faridabad](https://github.com/datameet/Municipal_Spatial_Data/tree/master/Faridabad); [bharatlas](https://bharatlas.com/)

### Inferences
- A CC BY 4.0 bulk download is workable if the site's *own* derived tables are CC BY 4.0 and a source/attribution page lists each GODL dataset in the GODL template (GODL §4b allows a separate page). Raw GODL data mirrored as-is should be labelled GODL, not CC BY.
- ODbL (OpenCity wards, OSM) and BY-SA (some DataMeet wards) would force share-alike on a combined database. Prefer SoI, LGD or NWDP boundaries, or CC BY / CC0 DataMeet and ramSeraph files.
- DPDP Act 2023: aggregate water-quality statistics and boundaries are not personal data. The one real exposure is DJB's lists of unsatisfactory samples with **house addresses**. Addresses linked to a household can be personal data, and GODL §6 excludes personal information from its grant. So those addresses should be aggregated (to a ward or locality) before publication. The site's no-logging rule for typed addresses also fits DPDP data-minimisation.

### Gaps
- The DPDP Rules notification status and timeline could not be verified (the search failed). No primary DPDP source was consulted.
- No legal opinion found on GODL → CC BY 4.0 relicensing specifically.
- SoI boundary-data reuse terms are not confirmed (see Q5).

## 8. Health and household context: NFHS and Census drinking-water tables

### Takeaway
District-level household data on drinking-water *source* is available but not quality. **NFHS-6 (2023–24)** district fact sheets were released in Aug 2026 (PDF compendiums behind a guest login), superseding NFHS-5 (2019–21). NFHS-5 district data is on data.gov.in. Census 2011 table HL-06 gives households by main drinking-water source and location at state, district, sub-district and town level (XLS). "Improved source" is about 96% nationally, so it says little about safety.

### Cited Findings
- NFHS-6: fieldwork May 2023 – Dec 2024 across 715 districts (excluding Manipur). India and state fact sheets were released 29 May 2026; district compendiums on 20–21 Aug 2026; download via the publications page with "guest login". Results are "provisional". NFHS-6 is not designed for rural/urban estimates at district level. — [NFHS-6 release note](https://www.nfhsiips.in/nfhsuser/release-details.php); [Chandigarh compendium](https://www.nfhsiips.in/downloadFile.php?link=NFHS-6_StateFact_Chandigarh+%28UT%29__Chandigarh+Compendium.pdf&path=assets%2Fpublication%2FNFHS-6%2FStateFact%2FChandigarh+%28UT%29%2F)
- NFHS-6 India: "Population living in households with an improved drinking-water source" was 96.5% (urban 99.1%, rural 95.4%), against 95.9% in NFHS-5. "Improved" includes piped, tube well, protected well, tanker, bottled and community RO. — [NFHS-6 fact sheets PDF](https://nhm.gov.in/New-Update-2025-26/NFHS-6-factsheet.pdf)
- NFHS-5 district fact sheets: indicator 8 is the same "improved drinking-water source" measure. For example, Nagaur 96.9% and Ajmer 98.1%. District data is on data.gov.in ("national-family-health-survey-5-nfhs-5-india-districts-factsheet-data"). — [DHS Nagaur PDF](https://www.dhsprogram.com/pubs/pdf/OF43/RJ_Nagaur.pdf); [Mendeley derivative, CC BY 4.0](https://data.mendeley.com/datasets/t3s358sfzg/1)
- Census 2011 **HL-06**: "Households by main source of drinking water and location". Columns: tap water from treated source, tap water from untreated source, covered well, uncovered well, handpump, tubewell/borehole, spring, river/canal, tank/pond/lake, other. Location: within, near (100 m urban / 500 m rural) or away. Granularity is state, district, sub-district and town; one XLS per state on the Census NADA catalog. — [Census NADA HL-06 Delhi](https://censusindia.gov.in/nada/index.php/catalog/8454); [HL-06 Karnataka](https://censusindia.gov.in/nada/index.php/catalog/8461)
- Village-level amenities (tap water, wells, hand pumps, etc.) are in Census 2011 village directory data on data.gov.in. — [data.gov.in PINCODE keyword listing](https://www.data.gov.in/keywords/PINCODE)

### Inferences
- Census 2011 HL-06 "tap water from treated source" share by district or town is a reasonable 2011 baseline for "how many people rely on piped treated water", but it is 15 years old. Census 2027 Phase 1 data should replace it once tabulated.
- NFHS district estimates come from surveys of about 900 households per district, so confidence intervals matter. Use them only for context, never in a bottom line.

### Gaps
- Whether NFHS-6 district data is on data.gov.in in machine-readable form (beyond PDF) was not confirmed.
- NFHS licence terms for reuse were not checked. IIPS requires a download form or guest login.

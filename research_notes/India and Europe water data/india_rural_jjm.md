# India rural drinking water: Jal Jeevan Mission (JJM) data as a source for a Water Atlas–style site (as of 26–27 Nov 2026)

Scope: what Indian rural drinking-water data is public, at what level of detail, how it can be accessed, under what licence, and with what known quality problems. The aim is to judge which Water Atlas features (per-utility report, bottom line, contaminant cards, county map, address search, service-area outlines, quarterly changes, CC BY bulk downloads) it could support.

Method note: I loaded the WQMIS and JJM pages myself on 27 Nov 2026 (IST). "Confirmed" means I saw the page or response. data.gov.in returned HTTP 503 (Akamai error) on every direct fetch, so the data.gov.in details below come from search-result snippets only.

**Overall finding (summary for the report writer):** India has a large, near-real-time, sample-level rural water-quality system: **JJM-WQMIS**, with about 46 lakh (4.6 million) lab tests and about 85 lakh FTK (field test kit) tests logged so far in FY 2026-27. A village-level tap-coverage system, **JJM-IMIS / JJM Dashboard**, sits alongside it. However:
- the public side is dashboards only, built as ASP.NET/MVC pages with drop-down filters;
- there is no public bulk download, and the official API (`ejalshakti.gov.in/webapi`) needs a login;
- no explicit reuse licence covers the portal (GODL-India covers data.gov.in copies, which are sparse and old);
- the standard (IS 10500) does not bind suppliers legally, so there are no "violations" in the US SDWA sense;
- auditors (CAG) and a parliamentary committee have questioned the self-reported data.

A scheme register with unique IDs (RPWSS / Sujalam Bharat IDs, Sujal Gaon IDs) has been built in 2025–26, but I found no public listing of it.

---

## 1. JJM-WQMIS (Water Quality Management Information System): what test results are public, which parameters, at what level, bulk/API, quality issues

### Takeaway
WQMIS is public and very granular: State → District → Block → Gram Panchayat → Village, and in the Citizen Corner down to individual water sources, with per-parameter time series. Lab and FTK results are reported separately. Parameters include arsenic, fluoride, nitrate, iron, TDS, turbidity, pH, hardness, chloride, sulphate, alkalinity, residual chlorine, E. coli and total coliform. Uranium does not appear as a column in the public reports. Access is dashboard-only: per-report filter forms, plus undocumented JSON/WebMethod endpoints that can be scraped. No bulk download or open API was found. Contamination counts vary wildly between states, and remedial-action recording is incomplete, which suggests uneven reporting rather than a true difference in water quality.

### Cited Findings
**Portal and reports (confirmed by fetching)**
- WQMIS home is `https://ejalshakti.gov.in/WQMIS/Main/Index` (also `/WQMIS/`). The public "Report / Analytics" menu at `https://ejalshakti.gov.in/WQMIS/Main/report` lists six formats — [WQMIS report menu](https://ejalshakti.gov.in/WQMIS/Main/report):
  - WQ1 PWS Infra & Delivery Point
  - WQ2 Remedial Action
  - WQ3 Lab Management & Accreditation
  - WQ4 Parameter-wise Lab Testing
  - WQ5 FTK Testing
  - WQ6 Contaminant-wise details of villages
- Parliament replies cite this page as the place where WQMIS data is "made available in public domain" — [PIB, 30 Jul 2026 (LS Q1983)](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2291858&lang=1&reg=48).
- **WQ6 "Contaminant wise details of villages wherein water samples were found contaminated"** (`/WQMIS/Report/Contaminantwise`) — [WQ6](https://ejalshakti.gov.in/WQMIS/Report/Contaminantwise):
  - Filters: Source Type (PWS / Non-PWS), Scheme Type (All / Central / Other than Central), Sample Location (Sources / Delivery Points: School/AWC/Household), Financial Year, and State → District → Block → Gram Panchayat → Village.
  - Output: a count of *villages* with contamination for each parameter. Chemical: pH, TDS, Turbidity, Chloride, Total Alkalinity, Total Hardness, Sulphate, Iron, Total Arsenic, Fluoride, Nitrate, Residual Chlorine, Others. Bacteriological: E. coli, Total Coliform, Others.
- **WQ1** (`/WQMIS/Report/Report_L`) filters by FY, month and the same hierarchy, with "Type of Testing: All / Lab Testing / FTK Testing" — [WQ1](https://ejalshakti.gov.in/WQMIS/Report/Report_L).
- **Format L3 "Quality affected habitation reported (since 01/04/2016 & 01/04/2019)"** (`/WQMIS/Report/quality_affected_habitation`) — [L3](https://ejalshakti.gov.in/WQMIS/Report/quality_affected_habitation):
  - Hierarchy down to village.
  - Columns: habitations marked quality-affected, households, tap connections, and counts by Arsenic / Fluoride / Iron / Salinity / Nitrate / Heavy metal.
- **Hidden JSON endpoints that work without login (confirmed):**
  - `POST https://ejalshakti.gov.in/WQMIS/Main/GetMainDashboard` returned JSON on 27 Nov 2026. FY 2026-27 to date: `total_laboratories` 2,882 (2,197 rural/institutional, 685 WTP); `total_tested` 4,612,788; `total_village_test_complete` 423,419; `contaminated` 83,453; `ftk_testing` 8,485,940; `total_village_ftk_test_complete` 289,524; `contaminated_ftk` 60,850; `users_trained_ftk` 2,480,533; plus "yesterday" deltas — [GetMainDashboard](https://ejalshakti.gov.in/WQMIS/Main/GetMainDashboard).
  - `POST /WQMIS/Main/GetMainDashboard_samples_tested_laboratories` returns state rows with: totallaboratories, sample_received_lab, sample_tested, sample_contaminated, remedial_action_taken, NABL_accredited_laboratories, FTK villages, FTK tests, FTK contaminated and FTK remedial action — [state endpoint](https://ejalshakti.gov.in/WQMIS/Main/GetMainDashboard_samples_tested_laboratories).
- **Citizen Corner ("know water quality of your village")** at `https://ejalshakti.gov.in/jjm/Citizen_corner/villageinformation.aspx` — [Citizen Corner](https://ejalshakti.gov.in/jjm/Citizen_corner/villageinformation.aspx):
  - Choose State → District → village name.
  - Shows: number of samples tested in labs for the village since 15 Aug 2022; "Result of last water sample tested" for chemical and for bacteriological contamination, each with a testing date and a "Download report" link; fields for Fluoride, Nitrate and Total Arsenic; number of water-supply schemes; number of water sources; the Har Ghar Jal certificate (Gram Sabha resolution, PHED certificate).
  - The page's JavaScript calls ASP.NET WebMethods: `BindSampleTestedInfo`, `BindSourceInfo`, `BindSource_scheme_wiseInfo`, `BindHabitationInfo`, `LabInfo_List`, `Bind_HGJVillage_Certificate_open`, and `BindDevice_chart`.
  - `BindDevice_chart` draws per-source time-series charts for pH (parameter id 7), Turbidity (6), TDS (8), Nitrate (13), Arsenic (26) and Fluoride (11), keyed by StateId, VillageId, SourceId and HabitationId. Parameters pass through a client-side `encodeTxt()` function before sending (confirmed from page source).
- The government describes the Citizen Corner as "display of village level water quality test results in the public domain" — [PIB, 9 Feb 2026](https://www.pib.gov.in/PressReleasePage.aspx?lang=2&PRID=2225391&reg=48).
- **Official API:** `https://ejalshakti.gov.in/webapi` is titled "JJM APIs – Jal Jeevan Mission Real time data integration". It shows only Login / Registration / User manual, so it is not openly accessible — [JJM APIs](https://ejalshakti.gov.in/webapi).
- **Excel export:** the WQMIS user manual says "Any report can be downloaded or exported in MS Excel format", but in the context of logged-in users. It also describes sample-level remedial-action lists with village, GP, block, sample source, Sample ID, laboratory name, contamination detail and a test report — [WQMIS user manual PDF](https://ejalshakti.gov.in/WQMIS/Home/DownloadUserManualPDF).
- **States run their own portals.** Uttar Pradesh's `jjm.up.gov.in/WQMIS/Dashboard` shows 145 labs (118 NABL); 2,79,134 lab tests in 55,831 villages with 1,873 contaminated and 828 actioned; and 12,63,914 FTK tests with 8,664 contaminated — [UP WQMIS](https://jjm.up.gov.in/WQMIS/Dashboard).

**Parameters and testing regime**
- Labs test "physical and chemical parameters including region specific parameters such as Arsenic, Fluoride, Iron, Nitrate, Heavy Metals etc." Up to 2% of JJM funds may go to water-quality monitoring and surveillance — [PIB, 8 Dec 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2200342&lang=2&reg=3).
- In 2024-25, 82.68 lakh lab samples were tested: 62.19 lakh for chemical and 61.22 lakh for bacteriological parameters. So not every sample gets both — [PIB, 8 Dec 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2200342&lang=2&reg=3).
- States are advised to test sources once a year for chemical/physical parameters and twice a year for bacteriological ones. This is older (2022) guidance, reported via a secondary source — [Adda247 summarising a 2022 parliamentary reply](https://www.adda247.com/upsc-exam/indian-standards-for-drinking-water-bureau-of-indian-standards-bis/).
- A Dec 2024 "Concise Handbook for Monitoring Water Quality of Piped Drinking Water Supply to Rural Households" recommends testing at source, treatment plant, storage and distribution points. Its prescribed remedial actions: close chemically contaminated sources; give 8–10 lpcd of safe water within 24 hrs; disinfect within 24 hrs for bacteriological failures — [LS Starred Q278, 6 Aug 2026](https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AS278_aTCV68.pdf).
- **FTK results are "indicative screening"**: an adverse FTK result is supposed to go to a lab for confirmation. As of 12 Mar 2026, 24.80 lakh women had been trained; 47.59 lakh FTK tests were done in 2025-26 and 93.84 lakh in 2024-25 — [PIB, 16 Mar 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2240597&lang=1&reg=3).
- **Lab network:** 2,870 labs as on 04.02.2026 (40 state, 723 district/regional, 1,422 block/sub-division/mobile, 685 WTP), of which 1,707 are accredited or recognised (only 1 WTP lab) — [PIB, 9 Feb 2026](https://www.pib.gov.in/PressReleasePage.aspx?lang=2&PRID=2225391&reg=48).

**Volumes and contamination (official aggregates)**
- State-wise lab and FTK sample counts are given for FY23-24 to FY26-27. FY24-25: 82,68,247 lab and 93,84,186 FTK. FY25-26: 71,30,884 lab and 49,87,427 FTK — [LS Starred Q278 annex, 6 Aug 2026](https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AS278_aTCV68.pdf).
- 2025-26: 63.96 lakh lab samples (as on 2 Mar 2026), 1,61,062 contaminated (2.51%), remedial action in 42,384 cases. 2023-24: 59,09,306 tested, 7,22,322 contaminated. 2024-25: 82,68,247 tested, 3,39,548 contaminated — [The Tribune, 10 Mar 2026](https://www.tribuneindia.com/news/india/63-96-lakh-water-samples-tested-in-1-year-1-6-lakh-found-contaminated/); [PTI](https://www.ptinews.com/story/national/over-1-61-lakh-water-samples-found-contaminated-in-2025-26-govt-in-rs/3450771).
  - **Conflict:** LS Q278 gives 75,00,041 lab samples for 2023-24, while the Rajya Sabha reply (via the Tribune) gives 59,09,306. The cut-off dates differ, which shows the figures are revised after the fact.
- FY 2026-27 to 21 Nov 2026: 45,16,442 lab samples, 82,180 contaminated (1.82%), remedial action recorded in 26,576 — [TV9 Hindi analysing the WQMIS portal, 23 Nov 2026](https://www.tv9hindi.com/india/india-2-percent-water-samples-contaminated-west-bengal-kerala-state-wise-data-3972075.html). By state:
  - West Bengal: 18.35% contaminated (20,703 of 1,12,816), but lab remedial action recorded as zero.
  - Kerala: 9.30%.
  - Sikkim: 3,666 of 4,962 contaminated.
  - Tamil Nadu: 78 of 6,37,615.
  - Arunachal, Manipur, Nagaland: zero contaminated in labs.

**Data quality issues specific to WQMIS**
- A Lok Sabha question asked whether the government records the time between FTK detection and remedial action. The answer gave only sample counts — [LS Q278](https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AS278_aTCV68.pdf).
- The LS Q278 annex contains an obvious typo: Uttar Pradesh FY24-25 lab samples printed as "0,67,899" — [LS Q278](https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AS278_aTCV68.pdf).
- Several states report almost no FTK testing in some years (Telangana 1 in FY23-24; J&K 33 in FY25-26; Uttarakhand 33 in FY25-26) — [LS Q278](https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AS278_aTCV68.pdf).

### Inferences
- **What WQMIS could support:**
  - a village-level "what's in the water" view: the last chemical and bacteriological test, its date, and source-level history for six parameters;
  - district/block maps of share of samples contaminated or villages contaminated by contaminant (counts only).
- **Getting it would mean scraping**, either the WebMethod/JSON endpoints or the per-filter HTML tables. The `encodeTxt` step and roughly 6 lakh villages make that heavy. It is also legally unclear (see section 3) and fragile.
- **Measured values vs limits:** the Citizen Corner charts imply numeric values exist per source and date, but only six parameters are charted. I did not test whether `BindDevice_chart` returns values without the encoded parameters. This is unconfirmed.
- **"Contaminated" ≠ "violation":** a sample counts as "contaminated" when it exceeds IS 10500 limits. Which limit (acceptable or permissible) WQMIS uses is not stated on the public pages. A "bottom line" built on it would be a test-result finding, not a legal violation.
- **Bias:** huge differences between states (West Bengal 18% vs Tamil Nadu 0.01%), plus states reporting zero contamination, strongly suggest reporting and testing-strategy bias. Any map would need heavy caveats, much like the PFAS "tested vs not tested" distinction on Water Atlas.

### Gaps
- Whether lab test reports ("Download report") give numeric values for every parameter, and whether they include lab name and sample ID. I did not download one.
- Whether uranium, manganese, heavy metals (lead, cadmium, chromium), pesticides or other parameters appear in sample-level data. Public reports show only "Heavy metal" and "Others" buckets. I found no evidence on uranium in WQMIS.
- Whether WQMIS flags a sample against the acceptable or the permissible limit.
- Whether public (non-logged-in) users can use Excel export on the WQ reports. The manual implies it for logged-in users; I did not test the export buttons.
- Historical depth: the Citizen Corner counts samples "since 15 Aug 2022"; WQ reports filter by financial year. How far back sample-level history goes is unconfirmed.
- I found no journalistic or academic analysis based on systematically scraped WQMIS data. TV9 and Oquilia use dashboard snapshots.

---

## 2. JJM Dashboard / IMIS: household tap connections, Har Ghar Jal villages, functionality assessment

### Takeaway
The JJM Dashboard (`ejalshakti.gov.in/jjmreport/JJMIndia.aspx`) and JJM-IMIS reports give, for State → District → Block → Panchayat → Village (and habitation in some reports):
- total households and households with taps;
- schools and anganwadi centres (AWCs) with taps;
- Har Ghar Jal "reported" vs "certified" status.

They are dashboard and report pages, updated daily. All of it is self-reported by states, and CAG audits in several states found inflated or unreliable figures. Functionality Assessment 2024 is a separate, independent sample survey: national, state and district results in PDFs only.

### Cited Findings
- **Dashboard and coverage**
  - The dashboard covers tap water in households and in schools/AWCs, with State/District views, "Know your village" (State → District → Village), Har Ghar Jal status (Districts / Blocks / Panchayats / Villages, each "Reported" and "Certified"), monthly/yearly/cumulative progress, financial progress, a "GIS View", "Sensor based IoT pilots", "Performance Tracker" and "Jal Jeevan Survekshan 2023" — [JJM Dashboard](https://ejalshakti.gov.in/jjmreport/JJMIndia.aspx). Numbers load by JavaScript; the server HTML shows zeros.
  - A disclaimer on the dashboard: "Total households reduced due to village directory reconciliation of Uttar Pradesh and Andhra Pradesh" — [JJM Dashboard](https://ejalshakti.gov.in/jjmreport/JJMIndia.aspx).
  - Coverage: 15.84 crore households (81.81%) by Nov 2026, against 3.23 crore in Aug 2019 — [Citizen Corner](https://ejalshakti.gov.in/jjm/Citizen_corner/villageinformation.aspx).
  - **Conflict:** an LS answer gives 15.89 crore of 19.36 crore (82.09%) as on 18.07.2026 — [LS Q278](https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AS278_aTCV68.pdf). The November figure being lower than July's is consistent with the "reconciliation" disclaimer.
- **Har Ghar Jal stages** (definitions from the dashboard):
  1. A household is entered in IMIS after verification of the head of household's name and Aadhaar.
  2. "Reported": the state department confirms all households, schools and AWCs get tap water.
  3. "Certified": a Gram Sabha resolution confirms it.
  
  [JJM Dashboard](https://ejalshakti.gov.in/jjmreport/JJMIndia.aspx).
- On 25 Oct 2026 the dashboard counted 5,86,165 villages; 2,95,999 reported HGJ; 2,15,817 certified; 80,182 reported but not certified — [Oquilia data audit, 25 Oct 2026](https://www.oquilia.com/data-audit/har-ghar-jal-reported-certified-villages). This is a secondary analysis of the dashboard.
- **IMIS report catalogue** (via "JJM - Reports"), including:
  - J1 Details of PWS and FHTC Coverage
  - J5 Habitation-wise FHTC Coverage
  - J6/J6(A) beneficiary / Aadhaar verification
  - J7 Village-wise % FHTC coverage
  - J8 Har Ghar Jal details
  - J10 VWSC/VAP
  - J36 Monthly progress
  - "View Profile (District/Village/habitation)" and "View Profile – Scheme / Panchayat"
  
  [JJM Reports login/menu](https://ejalshakti.gov.in/JJM/Login.aspx?Ty=se); [Profiles](https://ejalshakti.gov.in/jjm/JJMReports/profiles/pr_selection.aspx).
- **Functionality Assessment 2024** (third round, after 2020 and 2022) — [National Report 2024 PDF](https://jaljeevanmission.gov.in/sites/default/files/2025-12/FHTC_National%20Report%202024.pdf):
  - Design: independent survey of 19,812 HGJ villages and 2,37,608 households in 761 districts, July–Oct 2024 (monsoon), run by Ipsos. Samples went to a third-party NABL lab (ITC Lab). Household samples were tested for E. coli and total coliform, plus on-site pH. Source samples were tested for 11 chemical parameters (turbidity, hardness, alkalinity, chloride, ammonia, sulphate, TDS, iron, nitrate, fluoride, arsenic in hotspots).
  - Results: 76.0% of household samples passed the microbiological test; 80.9% of source samples passed chemical tests. Gujarat was worst on both (47.3% and 47.0%), and Dadra & Nagar Haveli and Daman & Diu passed only 13.6% at households.
  - Overall functionality was 76%. Tap water was absent in 411 sampled "HGJ" villages (2.07%).
  - Not comparable with the 2022 round, which used state-owned labs and was run in the dry season.
- State and district reports are available as PDFs (national 21.54 MB; each state about 9 MB), with district-level "availability of potable water" percentages — [Functionality Assessment 2024 page](https://jaljeevanmission.gov.in/functionality-report-2024); for example [Rajasthan state report](https://jaljeevanmission.gov.in/sites/default/files/2025-12/FHTC_Rajasthan_State%20Report.pdf).
- PIB summary: 98.1% of surveyed households have tap connections, 86.5% working, 80.2% adequate quantity, 83.6% regular supply, 76% meet quality standards — [PIB, 29 Jan 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2220145&lang=1&reg=1).
- In Nov 2025 central ground checks by 287 officers of mega schemes found 68% of villages with regular supply, 6% irregular and 26% non-functional — [NDTV, 27 Nov 2025](https://www.ndtv.com/india-news/jal-jeevan-mission-finds-26-villages-without-water-centre-freezes-funds-9711803).

**Data quality: CAG and Parliament**
- **Chhattisgarh** (CAG Report No. 2 of 2026): 40.11 lakh tap connections were shown as functional in IMIS (Jan 2025), but 13.31 lakh were non-functional by the department's own figures. In joint inspections, 303 of 475 (64%) "functional" connections were non-functional. Villages were certified HGJ with incomplete works — [CAG Chhattisgarh JJM PA](https://d7i5wg8xwe4hf.cloudfront.net/uploads/download_audit_report/2026/Final-PDF-of-Report-No--2-of-2026__English-06a55ff1aa79c09.72753680.pdf).
  - Note: the report says "26.80 lakh (67 per cent) FHTCs were incorrectly reported". Its own table makes 26.80 lakh the *actually functional* number, so the wording is internally inconsistent.
- **Maharashtra** (CAG): reporting reliability "compromised due to mismatching of FHTC data between SWSM and district implementing agencies, incorrect certification of Har Ghar Jal villages, and duplication in geo-tagging of assets"; no mechanism to measure 55 lpcd — [CAG Maharashtra JJM executive summary](https://d7i5wg8xwe4hf.cloudfront.net/uploads/download_audit_report/2026/6.-Executive-Summary-06a50a878c80396.60451856.pdf).
- **Tamil Nadu** (CAG Report 10 of 2025): JJM household counts differ from the panchayat property-tax portal (e.g., Coimbatore 100% on JJM vs 72.49% on the tax portal). IMIS household data had been updated only to June 2022 — [CAG Tamil Nadu](https://saiindia.gov.in/uploads/download_audit_report/2025/Report-10-of-2025_English-PA-on-JJM-English-06a9fff912713d6.42781766.pdf).
- **Gujarat** (CAG, Sept 2026): 100% coverage was declared in Oct 2022, yet district plans showed 14.84 lakh households still waiting in Apr 2024. "Audit could not vouch for the reliability of the data" — [Hindustan Times, 11 Sep 2026](https://www.hindustantimes.com/india-news/cag-flags-data-discrepancies-in-gujarat-s-har-ghar-jal-claim-101789148659108.html).
- **Parliament:** the Standing Committee on Water Resources asked the department to ensure "the authenticity of the data being fed on the IMIS" — [Business Standard / PTI, 11 Aug 2025](https://www.business-standard.com/india-news/parliamentary-panel-questions-accuracy-of-data-in-jal-jeevan-mission-system-125081101373_1.html).

### Inferences
- Tap coverage and HGJ status could drive a **district or village choropleth** (Water Atlas's "county map"). The data would need scraping and should be labelled "as reported by state governments". Showing reported vs certified HGJ side by side is a natural, honest pairing, like "flag + what it does/does not mean".
- Functionality Assessment 2024 is the only independent quality measurement at household tap level. It is available at district level, as PDF tables only, once per round (2022 and 2024 rounds not comparable). It suits a "peer comparison" or context layer, not per-scheme reports.

### Gaps
- No machine-readable export of the Functionality Assessment district tables was found.
- Whether the IMIS J-series reports are reachable without login. The reports menu sits behind `Login.aspx?Ty=se`, though public "View profile" links exist. Not tested.
- Whether a 2025/2026 functionality round exists. None found.

---

## 3. data.gov.in datasets on drinking-water quality and quality-affected habitations; licence

### Takeaway
data.gov.in holds mostly **state-level tables copied from parliamentary answers**, plus an older NRDWP-era habitation-level list (2009–2012), under GODL-India. GODL-India is roughly an attribution licence, compatible with CC BY in spirit (worldwide, royalty-free, commercial use allowed, attribution required, non-endorsement). The live JJM/WQMIS portals carry no explicit open licence. A third-party aggregator (Dataful) republishes WQMIS district-level quality-affected data quarterly, last updated 29 Oct 2026.

### Cited Findings
- **GODL-India** (Gazette notification of 10 Feb 2017): "worldwide, royalty-free, non-exclusive license to use, adapt, publish … create derivative works … for all lawful commercial and non-commercial purposes".
  - Conditions: attribution with the URL/DOI, in a set template; non-endorsement; no warranty; no guarantee the data keeps being updated.
  - Rights end automatically on breach and come back if fixed within 30 days.
  - Disputes go to an arbitrator appointed by the Union law secretary; Indian law governs.
  
  [MeitY Gazette PDF](https://www.meity.gov.in/static/uploads/2024/02/Gazette-Notification_OpenDataLicense_13.02.2017.pdf); [OGD GODL page](https://odisha.data.gov.in/godl).
- The OpenStreetMap wiki states GODL-India is ODbL-compatible — [OSM wiki](https://wiki.openstreetmap.org/wiki/Open_Geospatial_Data_from_Government_of_India). This is a secondary claim.
- **data.gov.in JJM catalogues** (from search snippets; data.gov.in returned 503 to my direct fetches):
  - "Financial progress under Jal Jeevan Mission (JJM)": project data at district, block, GP and habitation level; published 25/05/2022, updated 14/05/2025; "Released Under: NDSAP"; offers Catalog API and Zip Download — [data.gov.in catalog](https://www.data.gov.in/catalog/financial-progress-under-jal-jeevan-mission-jjm).
  - "State/UT-wise Details of Rural Households Provided Tap Connections under JJM from 2019-20 to 2023-24", from a Rajya Sabha answer, published 04/04/2024 — [data.gov.in](https://www.data.gov.in/resource/stateut-wise-details-rural-households-provided-tap-connections-under-jal-jeevan-mission).
  - "State/UTs-wise Number of Partly Affected Districts with different Contaminants in Ground Water" (RS answer, 1 Aug 2022; published 22/02/2023). This is groundwater, not drinking supply — [data.gov.in](https://www.data.gov.in/resource/stateuts-wise-number-partly-affected-districts-different-contaminants-ground-water-india).
  - "State-wise Number of Arsenic and Fluoride affected Habitations with Population" (IMIS as on 01.02.2018): total 17,818 arsenic habitations (1.64 crore people) and 12,382 fluoride habitations (98 lakh) — [Fluoride Action Network mirror](https://fluoridealert.org/news/state-wise-number-of-arsenic-and-fluoride-affected-habitations-with-population/), citing data.gov.in. **Old (2018).**
  - A "Water Quality" dataset group exists at `data.gov.in/dataset-group-name/Water Quality`; contents not retrievable — [data.gov.in group](https://www.data.gov.in/dataset-group-name/Water%20Quality).
- **Old habitation-level lists:** "Water Quality Affected Habitations as on 1st April 2012" and 2009–2012 lists from the NRDWP site (indiawater.gov.in), with district, block, village, habitation, parameter (F, As, Fe, salinity, nitrate) and date — [Project W](https://www.projectwdata.net/dataset/3844); [Project W 2009–12](https://www.projectwdata.net/dataset/4034); [DataHub mirror](https://old.datahub.io/@india/water-quality-affected-habitations/). **Historical only.**
- **Dataful (third-party)** dataset "Water Pollution: Year, State, District-wise Number of Habitations with Water Quality Contamination":
  - Shape: 21,285 rows; 2019–2026; district with LGD codes; categories for quality-affected villages, households and tap connections, and contaminant-wise counts (Arsenic, Fluoride, Iron, Salinity, Nitrate, Heavy metal); "since 1 Apr 2019".
  - Freshness: updated quarterly, last 29 Oct 2026. Source credited as "EJalShakti: Contaminant wise details of villages…".
  - [Dataful](https://dataful.in/datasets/19353/). I did not check Dataful's own licence or terms.
- **Trend on fluoride habitations** (from IMIS, quoted in an RS reply): 7,996 (Apr 2019) → 248 (23 Jul 2025) still awaiting compliant piped supply, served meanwhile by community purification plants or household purifiers — [OneWorld South Asia, 29 Jul 2025](https://owsa.in/in-rajya-sabha-fluoride-affected-rural-habitations-drop-sharply-from-7996-to-248-thanks-to-jal-jeevan-mission/).

### Inferences
- **Bulk-download readiness is poor.** The official, current, sub-state data lives on ejalshakti.gov.in without a licence statement. The GODL-licensed copies on data.gov.in are state-level and lag by years.
- Republishing scraped ejalshakti data under CC BY 4.0 would rest on an unclear legal basis. Safer routes:
  - publish only derived aggregates, with attribution;
  - ask DDWS or NIC to publish the WQ6/L3 reports on data.gov.in under GODL;
  - use the API registration route (`/webapi`).
- GODL attribution requirements are compatible with a CC BY-style downloads page that carries an attribution statement. Re-licensing GODL data as CC BY 4.0 is not explicitly allowed, though. Distributing it "under GODL-India" alongside CC BY material is the cleaner path. This is my inference, not legal advice.

### Gaps
- The exact list and last-updated dates of data.gov.in drinking-water-quality resources (site unreachable during research).
- Whether ejalshakti.gov.in has a copyright or reuse policy page. Not found or checked; the footer says only "Website Content Managed by DDWS… Hosted by NIC".
- Whether the data.gov.in "Financial progress" catalogue's habitation-level files include scheme IDs or coordinates.

---

## 4. Scheme register (piped water supply schemes with IDs and locations): a US utility register equivalent?

### Takeaway
Yes, one is being built, but it is not public as a dataset. Since late 2025, DDWS's **RPWSS module** gives every rural piped scheme a unique **Sujalam Bharat ID** (combining an infrastructure ID and a service-area ID). Each service-area habitation gets a **Sujal Gaon ID**. Assets are geo-tagged and linked into the PM GatiShakti GIS platform built by BISAG-N. This is conceptually the closest match to a PWSID plus service-area polygons. I found no public download, API or listing. The PM GatiShakti platform is generally restricted to government users (not verified here).

### Cited Findings
- **RPWSS module:** "assign a unique ID to each integrated Piped Water Supply (PWS) scheme, covering all its geo-tagged components such as source, treatment, transmission, distribution and service area… unique RPWSS Infrastructure IDs and Service Area IDs to ensure traceability down to each habitation… linking every asset with its corresponding CAPEX scheme ID" — [PIB, 1 Dec 2025 (RS US Q86)](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2196969&lang=1&reg=3).
- The upgraded module was demonstrated on 10 Oct 2025. States were urged to finish creating RPWSS IDs by Nov 2025. Assets are linked spatially through PM GatiShakti — [PIB, 10 Oct 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2177526&lang=2&reg=3).
- On 6 Oct 2025 DDWS signed an agreement with BISAG-N for a GIS decision-support platform for the JJM and SBM(G) portals, including RPWSS mapping and scheme-level IDs, aligned with the PM GatiShakti National Master Plan — [PIB, 6 Oct 2025](https://pib.gov.in/PressReleasePage.aspx?PRID=2175369); [Indian Express, 7 Oct 2025](https://indianexpress.com/article/india/jal-jeevan-mission-pipelines-pm-gati-shakti-portal-management-drinking-water-infrastructure-10290670/).
- Sujal Gaon ID was launched on 13 Mar 2026, with 1.64 lakh IDs in 31 states/UTs linked to 67,000 Sujalam Bharat IDs. Creating the IDs is one of four conditions for central funds under **JJM 2.0** — [PIB, 13 Mar 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2239620&lang=1&reg=1).
- As on 10.08.2026, Sujal Gaon IDs covered 12,67,808 of 16,96,213 habitations (75%). The ID is issued to service areas "meeting the prescribed standards and criteria", so it doubles as a compliance badge rather than a neutral identifier — [PIB, 13 Aug 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2298959&lang=1&reg=3).
- DDWS asked states in Dec 2022 to GIS-map pipe networks from as-built drawings — [DDWS letter W-11011/31/2022](https://master-jalshakti-ddws.digifootprint.gov.in/static/uploads/2024/02/GIS_mapping_of_pipe_networks_under_JJM_schemes.pdf).
- The Citizen Corner already shows, per village, "Number(s) of Pipe Water Supply Schemes in village", "Total number of water supply schemes" and "Total number of water sources", with WebMethods `BindSource_scheme_wiseInfo` and `BindSourceInfo` and source IDs in the chart pop-ups — [Citizen Corner](https://ejalshakti.gov.in/jjm/Citizen_corner/villageinformation.aspx).
- IMIS has "View Profile – Scheme" — [JJM Reports](https://ejalshakti.gov.in/JJM/Login.aspx?Ty=se).
- CAG Maharashtra found "duplication in geo-tagging of assets" — [CAG Maharashtra](https://d7i5wg8xwe4hf.cloudfront.net/uploads/download_audit_report/2026/6.-Executive-Summary-06a50a878c80396.60451856.pdf).

### Inferences
- A per-scheme "utility report" is conceptually possible: scheme ID → villages/habitations served → sources → test results. Today, though, the join would have to be scraped from the Citizen Corner (village → schemes → sources → tests), with no public scheme polygons.
- **Address search** would need two steps: geocode to a village (LGD village code / Census village boundaries from other sources), then village → schemes. The Sujal Gaon/service-area layer, if ever opened, would fill the role of Water Atlas's service-area outlines.
- Many rural schemes are tiny, single-village systems, so "scheme" is closer to a US very-small system than a utility. "Village" is the more natural reporting unit.

### Gaps
- Whether any part of the RPWSS / Sujalam Bharat registry, or the JJM "GIS View", is publicly browsable or downloadable. The dashboard link was not explored.
- Whether "jjmbrain.in" exists. I found no evidence of it; I could not confirm it is a real JJM portal.
- Whether multi-village scheme (MVS) to village mapping is public.

---

## 5. IS 10500:2012: acceptable vs permissible limits; legal status; violations or enforcement

### Takeaway
IS 10500:2012 sets an "acceptable limit" and a "permissible limit in the absence of alternate source". It is a **voluntary BIS standard**. JJM adopts it as the benchmark, and the BIS management-system standard for utilities (IS 17482:2020) is voluntary too. No national law makes it binding on public water suppliers, and there is no SDWA-style violation or enforcement record for piped supply. The nearest substitutes are WQMIS "contaminated sample" flags and "remedial action taken" fields. Binding, prosecutable standards exist only for **packaged** water, under FSSAI.

### Cited Findings
- From the standard itself: "acceptable limit is to be implemented as values in excess … render the water not suitable. Such a value may, however, be tolerated in the absence of an alternative source. However, if the value exceeds the limits indicated under 'permissible limit in the absence of alternate source', the sources will have to be rejected" — [IS 10500:2012 (BIS PDF)](https://bis.gov.in/other/DrinWatIS10500.pdf).
- Example limits as used by JJM (acceptable / permissible):

  | Parameter | Acceptable | Permissible |
  | --- | --- | --- |
  | Fluoride | 1.0 mg/L | 1.5 mg/L |
  | Arsenic | 0.01 mg/L | no relaxation |
  | Nitrate | 45 mg/L | no relaxation |
  | Iron | 1 mg/L | no relaxation (as given in the JJM table; I did not check this against the current IS 10500 text and its amendments) |
  | TDS | 500 mg/L | 2,000 mg/L |
  | Turbidity | 1 NTU | 5 NTU |
  | Total coliform / E. coli | not detectable in 100 mL | not detectable in 100 mL |

  Source: [Functionality Assessment 2024 national report](https://jaljeevanmission.gov.in/sites/default/files/2025-12/FHTC_National%20Report%202024.pdf).
- Voluntary status:
  - "At present, the 'IS 10500: 2012 Drinking Water Specification' is a voluntary standard. It has to be notified to make it mandatory" (BIS official) — [New Indian Express, Oct 2019](https://www.newindianexpress.com/nation/2019/Oct/05/how-safe-is-our-tap-water-and-can-it-be-made-bis-grade-worthy-2043787.html). **Older**, but no later source says it was made mandatory.
  - In 2019 the Department of Consumer Affairs wrote to DDWS asking to make IS 10500 mandatory for tap water — [PIB, 13 Dec 2019](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1596397).
  - "BIS quality standards are not mandatory for civic agencies engaged in supplying drinking water" (2022 parliamentary reply, via a secondary source) — [Adda247](https://www.adda247.com/upsc-exam/indian-standards-for-drinking-water-bureau-of-indian-standards-bis/).
  - A 2026 industry guide: IS 10500 "takes effect through the bodies that adopt it" (JJM) — [Tanush LIMS guide, Oct 2026](https://tanushlims.tanushdigital.com/guides/is-10500-drinking-water-standards/). Secondary.
- JJM uses BIS:10500 "as benchmark for quality of water being supplied through the piped water supply schemes" — [PIB, 30 Jul 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2291858&lang=1&reg=48).
- IS 17482:2020 is a certification scheme for piped-supply management systems. BWSSB (Bengaluru, urban) was the first certified — [BIS newsletter, Apr 2026](https://www.bis.gov.in/wp-content/uploads/2026/04/April-Newsletter-.pdf); [BIS newsletter, Apr 2025](https://www.bis.gov.in/wp-content/uploads/2025/04/BIS-NEWSLETTER-APRIL-2025.pdf).
- **Packaged water is different:** it is regulated under the FSS Act with penalties. Mandatory BIS certification was dropped in Oct 2024, and an FSSAI testing scheme took effect on 01.01.2026. FSSAI sanctioned prosecution of Bisleri in Nov 2026 — [FSSAI order, 17 Dec 2025](https://www.fssai.gov.in/docs/food-law/advisory/6944f19f64122Scheme%20of%20Testing%20PDW%20MW.pdf); [Hindu BusinessLine, 25 Nov 2026](https://www.thehindubusinessline.com/news/national/fssai-directs-states-to-step-up-inspections-of-packaged-drinking-water-brands/article71743630.ece).
- **Enforcement:** the closest thing is the remedial-action record. WQMIS shows "Remedial action taken" against "Samples found contaminated" — [GetMainDashboard_samples_tested_laboratories](https://ejalshakti.gov.in/WQMIS/Main/GetMainDashboard_samples_tested_laboratories). Recorded action is low: 42,384 of 1,61,062 contaminated lab samples in 2025-26 — [Tribune](https://www.tribuneindia.com/news/india/63-96-lakh-water-samples-tested-in-1-year-1-6-lakh-found-contaminated/).
- Drinking water is a "State subject", so planning, operation and maintenance of schemes rest with states — [LS Q278](https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AS278_aTCV68.pdf).

### Inferences
- A Water Atlas "act / watch / ok" bottom line cannot rest on legal violations in India. A defensible equivalent would be a **result-based** rule, applied consistently:
  - most recent lab test above the IS 10500 *permissible* limit for a health-based parameter (arsenic, fluoride, nitrate, E. coli) → "act";
  - above *acceptable* only, or FTK-only positive → "watch";
  - no tests on record → "no data" (never "ok").
  
  This changes the meaning of the levels and would need clear wording ("a test result, not a legal violation"). The site's content rules already require that kind of distinction.
- Unresolved remedial action ("contaminated, no remedial action recorded") is the nearest analogue to an "open" violation. But West Bengal recording zero lab remedial actions suggests the field is not filled in consistently.
- State-level laws or rules on drinking-water quality may exist (state Water Supply Acts, Public Health Acts). I did not check them.

### Gaps
- Whether any state has notified IS 10500 as binding for rural supply, and any court rulings treating it as binding (e.g., under Article 21 right-to-water cases).
- The current IS 10500 amendment status (amendments through 2018–2024?). Not verified.

---

## 6. Jal Jeevan Survekshan, Functionality Assessment and other district/village-level quality material

### Takeaway
Jal Jeevan Survekshan (JJS) 2023 was a monthly district ranking (Oct 2022 – about Aug 2023). 30 of its 100 marks were for "water quality monitoring & surveillance" process indicators (testing coverage, women trained), not measured quality. It is published as PDF bulletins and a dashboard tab, and has not been updated since 2023. For district-level *measured* quality, the 2024 Functionality Assessment state reports (PDF) are the main independent source. A 2022–23 "Swachh Jal se Suraksha" campaign report gives one-off national coverage figures.

### Cited Findings
- JJS was launched in Oct 2022. Indicators: physical progress (50), water-quality monitoring & surveillance (30), institutional arrangements (20). Five coverage categories (Aspirants → Front Runners). Monthly district marks are published in bulletins; "Ranking and scores for all districts are readily available … under 'Jal Jeevan Survekshan 2023' on JJM dashboard" — [JJS August 2023 bulletin](https://jaljeevanmission.gov.in/sites/default/files/2023-09/JJS-2023-august-2023-bulletin.pdf).
- The JJS listing page shows July and August 2023 bulletins (26 MB and 14 MB PDFs) — [JJS page](https://jaljeevanmission.gov.in/jal-jeevan-survekshan). The water-quality KPI includes "% of villages where tap water samples tested using FTKs or in labs" and "% of villages having women trained" — [MP PHED note on Burhanpur](https://www.phed.mp.gov.in/uploads/pdfScheme/1719567643_3ed7c0f21cfea0416260.pdf).
- Swachh Jal se Suraksha campaign (2 Oct 2022 – 31 Mar 2023): chemical testing reported in 5.39 lakh villages (89.69%), bacteriological in 4.47 lakh (74.46%); 6.58 lakh schools and 7.16 lakh AWCs tested — [PIB, 1 Jun 2023](https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=1929129). **Older.**
- Functionality Assessment 2024 state reports give district-level "availability of potable water" (for example Rajasthan: Ajmer 63.0%, Sikar 43.4%, Sirohi 100%) — [Rajasthan state report](https://jaljeevanmission.gov.in/sites/default/files/2025-12/FHTC_Rajasthan_State%20Report.pdf); [Functionality Assessment page](https://jaljeevanmission.gov.in/functionality-report-2024).
- A Feb 2026 review notes that while over 92% of households report satisfaction with water quality, only 76% of samples pass lab tests — [India Water Portal, 19 Feb 2026](https://www.indiawaterportal.org/drinking-water/from-coverage-to-functionality-reviewing-indias-national-assessment-of-rural-tap-water-services).

### Inferences
- JJS is unsuitable for a quality site: its quality scores measure process, and it is stale.
- Functionality Assessment district figures (one round, 2024) could become a context layer ("independent spot-check: X% of tap samples in this district passed bacteriological tests in Jul–Oct 2024"). They would have to be transcribed from 34 PDFs and are sample-based, so with small district samples they carry uncertainty.

### Gaps
- Whether JJS continued after 2023, or a JJS 2024/2025 exists. Nothing found.
- Whether Functionality Assessment microdata (village-level results for the 19,812 villages) is released. Not found.

---

## Feature-by-feature fit (synthesis for the report writer; inference, based on the findings above)

| Water Atlas feature | Indian rural data that could feed it | Feasibility |
| --- | --- | --- |
| Per-utility report | Village (or scheme) profile from the Citizen Corner: schemes, sources, last chemical and bacteriological test with date, HGJ certificate | Possible only by scraping. The unit would be the *village*; scheme IDs exist but are not public. |
| Three-level bottom line | WQMIS contaminated flags plus remedial-action status | No legal violations exist. Would need a result-based rule with heavy caveats; self-reported data. |
| Contaminant cards (value vs limit) | Source-level series for pH, turbidity, TDS, nitrate, arsenic, fluoride (Citizen Corner charts); IS 10500 acceptable/permissible limits | Partially. Six parameters are charted; full lab reports may hold more (unverified). |
| County (district) map | WQ6/L3 counts by district or block; Dataful district file (quarterly); tap coverage and HGJ; Functionality Assessment 2024 district % | Yes for counts and coverage. Values are reported counts, not rates of people affected; reporting bias between states. |
| Address search | No public scheme service areas. Would need village boundaries plus LGD codes from other sources | Only to village level. |
| Service-area outlines | RPWSS / Sujal Gaon service areas in PM GatiShakti | Not public (as far as found). |
| Quarterly "what changed" | WQMIS is updated daily (has "yesterday" fields); FY-based reports; HGJ reported/certified counts | Yes, if snapshots are scraped regularly. Figures are revised after the fact (e.g., the 2023-24 conflicts). |
| Bulk downloads under CC BY 4.0 | GODL-India data.gov.in tables (state-level, old). The ejalshakti portal has no licence statement | Re-licensing as CC BY 4.0 is not clearly permitted. Distribute under GODL with attribution, or derived aggregates only. |

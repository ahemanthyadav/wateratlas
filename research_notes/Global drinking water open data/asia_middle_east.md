# Open drinking-water quality data: South Asia (ex-India), Southeast Asia, Middle East / Central Asia (as of 27 Nov 2026)

Research done 27 Nov 2026. "Confirmed" means I fetched the URL or API and saw the content myself. "Inferred" means it comes from search snippets or is a judgement. I went deep on Israel, Bangladesh, Malaysia and Thailand, and was brief elsewhere, as the brief asked.

**Verdicts in one line each**
| Country | Verdict | Why |
|---|---|---|
| Israel | **Strong (data) / Partial (licence)** | The Health Ministry's "My Water" app has a public JSON API giving tap-sampling compliance per locality, sampling point and parameter, updated daily, but there is no stated open licence. The Water Authority's per-borehole quality CSVs on data.gov.il are open (CC BY / "Other (Open)"), go back to before 1950 and cover 2020 to 2026. |
| Bangladesh | **Partial (context map)** | The BGS/DPHE 1998–99 arsenic survey (3,534 wells, 61 districts) is a free CSV with an acknowledgement licence. It is historic, so it can only be a groundwater context map. The MICS 2019 E. coli/arsenic microdata need registration and cannot be redistributed. |
| Thailand | **Partial / Weak** | The Bangkok utility MWA publishes daily online-sensor data (62 stations, 6 parameters) as CSV/API on its own CKAN. Detailed chemistry is in monthly PDFs. The licence is "อื่นๆ" ("Other", unspecified). It covers Bangkok only. |
| Malaysia | **Weak** | data.gov.my has nothing on drinking-water quality, only water access, consumption, production and river-basin pollution. |
| Pakistan | **Weak** | PCRWR publishes PDF reports only. |
| Nepal | **Weak** | NWASH MIS is a dashboard with a quality module. I found no bulk download. |
| Sri Lanka | **Weak** | NWSDB data are not public. Researchers say they had to get permission. |
| Turkey | **Weak** | Utility PDFs (İSKİ monthly treatment-plant averages) and per-address report forms on e-Devlet. |
| Saudi Arabia | **Weak / unverified** | SWA and SIO open-data pages exist. The SIO water-quality files are counts of tests (2021–22), not results. |
| UAE, Qatar, Jordan | **Weak** | Their portals carry water volumes and coastal or marine water quality, not tap-water quality. |
| Others (Bhutan, Maldives, Vietnam, Philippines, Indonesia, Cambodia, Laos, Myanmar, Iran, Kazakhstan) | **Weak (not verified in depth)** | I found no machine-readable per-supplier or per-district drinking-water results. |

---

## Israel: is there machine-readable, reusable tap-water quality data per supplier or locality?

### Takeaway
Yes, but it comes in two parts. (1) The Health Ministry's "המים שלי / My Water" system (mywater.health.gov.il) is an Angular app over an unauthenticated JSON API. It covers 1,266 localities. For each locality and sampling point it gives the supplier and, per parameter per year, the percentage of required tests done and the percentage that failed. Data is transferred daily. The catch is that it is undocumented and has no stated licence. (2) The Water Authority's borehole quality datasets on data.gov.il are true open data (CKAN datastore API and CSV), with sample-level results against the drinking-water standard. They cover source wells, not tap water. Israel is the only country in this scope where a France-style supplier or locality bottom line is technically feasible.

### Cited Findings
**A. Ministry of Health, "My Water" (המים שלי): tap/network sampling (confirmed by direct API calls)**
- Public site: https://mywater.health.gov.il. The user picks a locality and a sampling point and sees microbial and chemical results from MoH-recognised labs — [mywater.health.gov.il](https://mywater.health.gov.il) and the gov.il service page ["המים שלי - מערכת נתונים מקוונת להצגת איכות מי השתייה בישראל"](https://www.gov.il/he/service/water-quality-monitoring-system) (the gov.il page returned 403 to my fetcher, so it was seen only as a search snippet).
- These API endpoints are in the app bundle (`main.*.js`), all relative to `https://mywater.health.gov.il/`: `api/WaterNetwork/GetCities` (GET), `GetSamplePoints`, `GetCityStats`, `GetSpResults`, `GetPointSupplier` (POST with JSON `{cityId, samplePointId, sampleTypeId}`), `api/NationalFacility/GetNationalFacilities`, `GetNfResults`, and `api/MyWaterGeneral/GetTransferDate` — [main.cee7d90b9895ec0c.js](https://mywater.health.gov.il/main.cee7d90b9895ec0c.js)
- `GetTransferDate` returned `{"lastTransferDate":"2026-11-24T23:00:02"}`, which suggests the data loads daily or near-daily — [API](https://mywater.health.gov.il/api/MyWaterGeneral/GetTransferDate)
- `GetCities` returned 1,266 localities. Each has `cityId`, `cityTitle` (Hebrew) and `districtId` (for example `{"cityId":1,"cityTitle":"רמת טראמפ","districtId":72120}`). `districtId` looks like a CBS sub-district code — [API](https://mywater.health.gov.il/api/WaterNetwork/GetCities)
- `GetSamplePoints` for `cityId 3560` (Elkana) returned 10 network sampling points. Each has `pointId` (for example `NW00012249`), a descriptive title with street names, and `typeId` — [API](https://mywater.health.gov.il/api/WaterNetwork/GetSamplePoints)
- `GetCityStats` returned one row per parameter: coliform MF, turbidity, free chlorine, lead, iron, copper, fluoride, trihalomethanes, chlorite+chlorate. Each row has `execution` (% of required tests carried out), `deviation` (% of tests over the limit) and `year` (2025). For example, coliforms had execution 100.0 and deviation 0.8 in 2025. Parameters with no data come back null — [API](https://mywater.health.gov.il/api/WaterNetwork/GetCityStats)
- `GetPointSupplier` returned the supplier, for example `{"supplierId":80291,"supplierTitle":"מ.מ. אלקנה"}` (Elkana local council). This links each sampling point to a licensed supplier — [API](https://mywater.health.gov.il/api/WaterNetwork/GetPointSupplier)
- National facilities (the desalination plants at Ashdod, Ashkelon, Hadera, Palmachim and Sorek, and the central filtration plant) are listed with their own results endpoint — [API](https://mywater.health.gov.il/api/NationalFacility/GetNationalFacilities)
- MoH also says results are compiled by supplier (private suppliers and Mekorot) into four reports, by stage (supply system vs production and treatment) and test type — [gov.il drinking_water_guide ch.7](https://www.gov.il/he/pages/drinking_water_guide?chapterIndex=7) (search snippet only; I did not check the format of these reports).
- No MoH drinking-water quality dataset exists on data.gov.il. The ministry-health organisation lists 53 datasets, and the only water-related one is "רשימת מעבדות מים" (list of water labs) — [data.gov.il CKAN API](https://data.gov.il/api/3/action/package_search?fq=organization:ministry-health&rows=300)

**B. Water Authority (רשות המים), borehole water quality on data.gov.il (confirmed)**
- `borehole_wq_params` ("נתון אחרון - איכות מים בקידוחים"): the latest concentration per parameter per borehole since 2007. It covers chloride and nitrate, pesticides, metals and organics. The data come from production-well tests done under MoH directives, plus Water Authority surveys and monitoring wells. Licence: **Creative Commons Attribution**. CSV plus datastore API, 59,981 rows. Fields: id, name, reporting cell (תא דיווח), use (פרטי / private, Mekorot, etc.), parameter, drinking-standard type, standard value, last sample date, last concentration, % of drinking standard. Metadata modified 2026-08-01 — [package_show](https://data.gov.il/api/3/action/package_show?id=borehole_wq_params), [datastore sample](https://data.gov.il/api/3/action/datastore_search?resource_id=61dd012f-0523-41b3-9c0e-ad4de7b3ce8c&limit=3)
- `borehole_quality_history`: all historical results for production and monitoring boreholes (industrial monitoring wells excluded). It comes as CSVs by decade, from before 1950 up to "2020 onward". The 2020+ file has 342,497 rows with fields name, basin (אגן), reporting cell, use, sample date, parameter, unit, result, drinking standard, `<`/`>` qualifier, % of standard (for example Mekorot well "מק עין יהב 13", chloride 851 mg/L against a standard of 400, 212.75%). Licence: **"Other (Open)"**. Modified 2026-06-07 — [package_show](https://data.gov.il/api/3/action/package_show?id=borehole_quality_history), [datastore sample](https://data.gov.il/api/3/action/datastore_search?resource_id=37a31ad9-34d8-4d70-b4d7-3035fd8be09c&limit=3)
- Related open datasets from the same publisher: `water_factory` (water plants, CC BY), `lic_consumers` (Water Authority licence holders, CC BY), `boreholes` (borehole list), `spring_quality`, `desalination` volumes — [data.gov.il search "מים"](https://data.gov.il/api/3/action/package_search?q=%D7%9E%D7%99%D7%9D&rows=50)

### Inferences
- The My Water API can drive a locality-level bottom line: `deviation > 0` on coliforms or a chemical in the current year = act or watch, `execution < 100` = incomplete testing, no data = "no recent tests". That is close to the France/Denmark model. Geography would be locality → CBS locality or municipal polygons (needs a join on Hebrew names or codes, effort not checked). Whether `districtId` is a CBS code is inferred.
- Per-sample detail (`GetSpResults`) returned `[]` for `{cityId, samplePointId}`. Adding a `year` field triggered a WAF error page. Sample-level access may need `sampleTypeId` or other fields, so I have not confirmed it. The annual summary stats are confirmed.
- **Licence risk:** My Water is not published as open data. It has no licence statement, and gov.il has general terms of use that I did not read. Scraping a ministry API without permission is fragile and its legal status is unclear. Before building on it, ask MoH (or the data.gov.il team) to publish it as a dataset. The borehole data are clearly reusable (CC BY or "Other (Open)"), but they measure raw source water, so they would be a context layer, as with India.
- Mixing CC BY and "Other (Open)" across the borehole datasets needs a per-dataset attribution note.

### Gaps
- Exact terms of use for mywater.health.gov.il and whether bulk reuse is allowed.
- The format of MoH's four annual per-supplier reports (PDF or Excel?).
- How far back the My Water API's history goes (only 2025 was seen).
- The `GetSpResults` payload schema.

---

## Bangladesh: arsenic and household water-quality data

### Takeaway
The only openly downloadable national dataset is the DPHE/BGS National Hydrochemical Survey (1998–99): 3,534 tubewells in 61 of 64 districts, published as CSV with an acknowledgement-only reuse licence. It would support a district arsenic context map like the India CGWB layer, labelled as a 1998–99 snapshot. The much larger BAMWSP screening (about 4.3–5 million wells, 2000–2005) and current DPHE data are not openly published as far as I could find. MICS 2019 tested E. coli and arsenic in households, but the microdata are controlled-access and cannot be redistributed.

### Cited Findings
- BGS "Bangladesh reports and data" page offers these CSVs: the DPHE/BGS National Hydrochemical Survey (850 KB, **3,534 boreholes from 61 of the 64 districts**), extra ICP-MS trace elements (9 KB), the BWDB monitoring network (113 boreholes), special study areas (271 wells), the village survey (236 wells), coastline and district boundaries (213 KB CSV, lat/long), and a surface geology classification. Phase 2 report volumes 1–4 are PDFs (volume 4 is the data compilation) — [BGS](https://bgs.ac.uk/groundwater/quality/groundwater-and-health/arsenic-contamination-of-groundwater/bangladesh-reports); download page [dphe-bgs-national-hydrochemical-survey](https://www.bgs.ac.uk/groundwater/download/dphe-bgs-national-hydrochemical-survey/) (confirmed to exist; I did not open the CSV). There is also a "year of well construction" companion file — same page links.
- Licence wording: "Permission for reproduction of materials contained in these web pages is granted subject to the inclusion of the following acknowledgement: This material was produced by the British Geological Survey and the Department of Public Health Engineering (Bangladesh) undertaking a project funded by the UK Department for International Development (DFID)…" A full citation may replace it when only data is used: BGS and DPHE 2001, *Arsenic contamination of groundwater in Bangladesh*, BGS Technical Report WC/00/19 — [BGS](https://bgs.ac.uk/groundwater/quality/groundwater-and-health/arsenic-contamination-of-groundwater/bangladesh-reports)
- The survey was carried out in 1998–1999 by DPHE and BGS — [Springer, Env Geol 2003](https://doi.org/10.1007/s00254-003-0837-7)
- BAMWSP national screening, 2000–2005, tested about 4.3 million wells — [ACS ES&T 2025, Khan et al.](https://pubs.acs.org/esthag/article/59/41/21812/3670013/Well-Water-Arsenic-Mitigation-in-Bangladesh). Another source says "nearly 5 million wells" since 2000 — [ResearchGate](https://www.researchgate.net/publication/5892503_Arsenic_mitigation_in_Bangladesh_National_screening_data_and_case_studies_in_three_upazilas). A World Bank ICR describes a BAMWSP database of well screening results — [World Bank ICR](https://documents1.worldbank.org/curated/en/309151468002142598/text/ICR28.txt). A 2026 DPHE document cites BAMWSP 2003: arsenic found in 271 upazilas, with 29% of tubewells above 50 ppb — [DPHE PDF](https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-dphe/2026/5/d0fe311f-24ba-494d-aa41-fd266014e68f.pdf)
- MICS 2019 Bangladesh ran a water-quality module: household and source E. coli tests plus arsenic tests at the source, with a 98.5% response rate for arsenic and 6,069 households tested for E. coli — [UNICEF MICS 2019 report](https://unicef.org/bangladesh/media/3281/file/Bangladesh%202019%20MICS%20Report_English.pdf). It is listed on the World Bank microdata catalogue — [microdata.worldbank.org/catalog/4147](https://microdata.worldbank.org/catalog/4147/study-description)
- A 2025/26 paper says the "MICS 2019 household microdata are third-party controlled-access data provided by UNICEF and cannot be redistributed" — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0343606). The MICS water-quality method page: [mics.unicef.org](https://mics.unicef.org/methodological-work/water-quality)

### Inferences
- BGS CSV plus the district boundaries are enough for a district arsenic map: share of wells above 10 µg/L (WHO) and above 50 µg/L (Bangladesh standard). The obvious caveat is that the data are 27 years old. Point coordinates are reportedly included (inferred from how the BGS atlas maps were produced; not checked in the CSV).
- MICS: the published report tables (by division, urban/rural) could be quoted as aggregates with citation. The microdata cannot be republished. The same applies to DHS (registration, no redistribution). These are useful only as a national or divisional context sentence, not a dataset.

### Gaps
- Whether the BAMWSP or DPHE upazila/union screening database is downloadable anywhere (data.gov.bd was not checked; the DPHE arsenic database is believed restricted).
- How the BGS CSV is laid out (I did not fetch the file itself).

---

## Malaysia: data.gov.my

### Takeaway
Weak. The data.gov.my catalogue (mirrored in the `data-gov-my/datagovmy-meta` GitHub repo) has no drinking-water quality dataset. The water entries are access, consumption, production and river-basin pollution. The Health Ministry's drinking-water surveillance programme (KMAM) does not appear on the portal.

### Cited Findings
- Water-related catalogue files in the metadata repo are `water_access.json`, `water_consumption.json`, `water_pollution_basin.json`, `water_production.json`, `sanitation_access.json` and `air_pollution.json`. None covers drinking-water quality — [GitHub tree](https://api.github.com/repos/data-gov-my/datagovmy-meta/git/trees/main?recursive=1)
- `water_pollution_basin`: "River Basin Pollution Monitoring", from JAS (Department of Environment), yearly 2000–2024, national level, CSV at storage.data.gov.my — [meta JSON](https://raw.githubusercontent.com/data-gov-my/datagovmy-meta/main/data-catalogue/water_pollution_basin.json)
- `water_access`: "Access to Treated Water by State & Strata", from SPAN/NRES, yearly 2000–2025 — [meta JSON](https://raw.githubusercontent.com/data-gov-my/datagovmy-meta/main/data-catalogue/water_access.json)
- The API returned 404 for ids `water_quality` and `water_quality_monitoring` — [api.data.gov.my](https://api.data.gov.my/data-catalogue?id=water_quality&limit=3)

### Inferences
- KKM's drinking-water compliance figures by state probably exist only in annual reports or Health Facts PDFs (not checked). data.gov.my datasets are generally CC BY 4.0, but I did not confirm this in this session.

### Gaps
- Whether KKM's KMAM data can be obtained in any machine-readable form.

---

## Thailand: MWA / PWA / data.go.th

### Takeaway
Partial for Bangkok only. MWA (Bangkok, Nonthaburi, Samut Prakan) runs its own CKAN (opendata.mwa.co.th). The `twq` dataset has daily online-sensor data from 62 tap-water stations (free chlorine, turbidity, conductivity, pH, chloride, salinity) as CSV per Thai year plus an API. The detailed chemistry (`twq_chem`) is monthly PDFs. The licence is "อื่นๆ" ("Other"), with no terms stated. None of these are compliance-test results the way the bottom line needs them. PWA (provincial) was not found as machine-readable data. data.go.th blocked my requests (403).

### Cited Findings
- `twq` "คุณภาพน้ำประปาออนไลน์": daily data from 62 online tap-water quality stations, 6 parameters, displayed at twqonline.mwa.co.th. Resources: a token API, `water_quality_online_2568.csv` and `…2569.csv`. Licence "อื่นๆ". Modified 2026-11-10 — [CKAN package_show](https://opendata.mwa.co.th/api/3/action/package_show?id=twq)
- `twq_chem` "คุณภาพน้ำประปาเคมีละเอียด": monthly detailed field and lab chemistry, **PDF only**, from Aug 2568 (2025) to Aug 2569 (2026). An aggregator notes "This dataset carries no explicit licence" — [ThaiGovData](https://thaigovdata.com/en/datasets/twq-chem), [CKAN search](https://opendata.mwa.co.th/api/3/action/package_search?q=twq)
- MWA also publishes an annual Consumer Confidence Report (2025, PDF) — [MWA CCR 2025](https://mwa.co.th/wp-content/uploads/2026/02/CCR-2025-2568-TH.pdf) — and monthly quality reports — [MWA](https://mwa.co.th/knowledge/water-quality-information/water-supply-quality/quality-report-monthly)
- data.go.th CKAN API returned "Access Denied" (403) to my request — [data.go.th](https://data.go.th/)

### Inferences
- The sensor data (chlorine residual and turbidity at 62 points) could support a Bangkok "operational" view, but not a legal-compliance bottom line. Without a stated licence, republishing is risky.

### Gaps
- PWA open data. data.go.th holdings beyond MWA (the portal was blocked).

---

## Pakistan, Nepal, Sri Lanka, Bhutan, Maldives

### Takeaway
All Weak. Pakistan's PCRWR publishes city-level monitoring and bottled-water findings as PDFs. Nepal's NWASH MIS holds scheme-level data, including an optional water-quality upload module, but shows it on dashboards with no bulk export found. Sri Lanka's NWSDB data are not public. I found nothing for Bhutan or the Maldives.

### Cited Findings
- **Pakistan:** PCRWR runs the National Water Quality Monitoring Programme. Results are published as PDFs: annual reports (2023-24: 66% of tested sources safe and 34% unsafe in one series), city reports (e.g. the ICT October 2024 report, which cites "61% of water supplies… unsafe" for 2002–2022), and quarterly bottled-water reports (e.g. Oct–Dec 2024, 20 cities) — [PCRWR Annual Report 2023-24](https://pcrwr.gov.pk/wp-content/uploads/2024/09/Annual-Report-2023-24.pdf), [Annual Report 2024-25](https://pcrwr.gov.pk/wp-content/uploads/2025/12/Annual-Report-2024-25.pdf), [WQM ICT Oct 2024](https://pcrwr.gov.pk/wp-content/uploads/2025/10/WQM-Report-ICT-October-2024.pdf), [water-quality page](https://www.pcrwr.gov.pk/water-quality/). In November 2026 PCRWR declared 27 bottled brands unsafe (223 samples, 20 cities) — [Profit](https://profit.pakistantoday.com.pk/2026/11/07/pcrwr-declares-27-bottled-water-brands-unsafe-for-consumption-due-to-contamination)
- **Nepal:** NWASH MIS is DWSSM's central WASH platform. Utilities that can test may upload results to its quality module — [NWASH calculation guideline PDF](https://nwash.gov.np/documents/3Calculation%20Guideline.pdf), [About](https://nwash.gov.np/AboutUs). The national standard NDWQS 2079 is a PDF on the documents page — [NWASH Documents](https://nwash.gov.np/Documents)
- **Sri Lanka:** a 2025 Scientific Reports paper used NWSDB and Water Resources Board groundwater data and noted that permission is needed — [Sci Rep 2025](https://doi.org/10.1038/s41598-025-93845-1) / [Exeter repository](https://ore.exeter.ac.uk/articles/journal_contribution/Assessing_the_water_quality_hazard_and_challenges_to_achieving_the_freshwater_goal_in_Sri_Lanka/29813597)

### Inferences
- Pakistan could only be done by extracting tables from PDFs (city-level "% unsafe"). That breaks the "machine-readable" criterion and is fragile. Nepal is worth a follow-up request to DWSSM. Its quality module coverage is likely thin, since uploading is optional.

### Gaps
- Whether NWASH has an export or API (not tested). Bhutan and Maldives were not searched in depth.

---

## Philippines, Indonesia, Vietnam, Cambodia, Laos, Myanmar

### Takeaway
Weak. I found no national open dataset of drinking-water test results per water district, utility or district. Indonesia's Health Ministry compiles provincial surveillance results and publishes them on the Environmental Health directorate website (2018 description), apparently as summaries. Only MICS/DHS-style household surveys (restricted microdata) and UNEP GEMStat (ambient freshwater, CC BY 4.0, not tap water) exist across the region.

### Cited Findings
- Indonesia: surveillance results are "compiled at the provincial and then the national level and the results are published on the website of the Directorate of Environmental Health" — [WHO/DFAT meeting report 2018](https://washinhcf.org/wp-content/uploads/2021/07/DFAT-WHO-Inception-meeting_BaliSep2018_final-report-1.pdf)
- GEMStat global freshwater archive: data policy equivalent to CC BY 4.0. It holds ambient river, lake and groundwater data, not drinking water — [gemstat.org](https://gemstat.org/update-gfqa)

### Inferences
- These countries are not candidates without primary-source requests. Philippine Water Districts (LWUA) and Vietnamese provincial CDC results are not public in bulk as far as these searches show (inferred, low confidence).

### Gaps
- No targeted checks of open.gov.vn, data.gov.ph or satudata.kemkes.go.id.

---

## Turkey, Saudi Arabia, UAE, Qatar, Jordan, Iran, Kazakhstan

### Takeaway
Weak. Turkey: utilities publish PDFs (İSKİ monthly treatment-plant average reports, up to September 2026), and İSKİ offers a per-address water-analysis report through e-Devlet, which is a lookup, not bulk data. Saudi Arabia: SWA has an open-data library, and SIO publishes counts of water-quality tests for 2021–22 rather than results. UAE (Bayanat), Qatar (data.gov.qa) and Jordan (opendata.gov.jo) carry water volumes or coastal and marine quality only. I found nothing machine-readable for Iran or Kazakhstan.

### Cited Findings
- İSKİ "İçme suyu arıtma tesisleri aylık ortalama analiz raporu – Eylül 2026" (PDF) — [iskiapi.iski.gov.tr](https://iskiapi.iski.gov.tr/uploads/EYL_Ue_L_2026_SU_KALITE_RAPORU_4fcfa51024.pdf). Per-address report on e-Devlet — [turkiye.gov.tr](https://turkiye.gov.tr/istanbul-su-ve-kanalizasyon-idaresi-su-analiz-raporu). ASAT (Antalya) samples 264 points in 19 districts (press release, no data) — [ASAT](https://asat.gov.tr/tr/1/antalya%E2%80%99nin-suyu-asat-denetimiyle-guvende/Details/685e8565eb39a652102f34d4/63eb835c712027db9d018ae1/News/Detail)
- Saudi SIO "Water quality tests": "total number of samples and the number of laboratory tests conducted for 2021 and 2022" — [sio.gov.sa](https://sio.gov.sa/OpenData/Water_Quality_en). SWA open data library — [swa.gov.sa](https://swa.gov.sa/en/open-data)
- Qatar portal search for "water quality" returned 9 datasets, all coastal or marine (e.g. "quality-of-coastal-waters-in-qatar-by-location") — [data.gov.qa API](https://www.data.gov.qa/api/explore/v2.1/catalog/datasets?where=search(%22water%20quality%22)&limit=10&select=dataset_id)
- Jordan: Miyahuna datasets such as "Imported Water" under the Jordanian Open Government Data License — [opendata.gov.jo](https://opendata.gov.jo/en/dataset/groups/imported-water-3433-2023). My CKAN search for "water quality" timed out.
- UAE Bayanat water datasets are consumption by sector and region — [bayanat.ae](https://bayanat.ae/en/Datasets?subtopic=fs08Ww3CKLzuXbYheUvfqeWQ43yDM9vlMPtZUtvRHJ4)

### Inferences
- Gulf supply is mostly desalinated and supplied by a single utility per emirate or country, so per-supplier variation would be small even if data existed. Low value for the site.

### Gaps
- Jordan's portal could not be searched (timeout). Iran and Kazakhstan were only touched briefly. SWA dataset contents were not opened.

---

## Cross-cutting: household survey water-quality modules (MICS / DHS)

### Takeaway
MICS6 water-quality testing (E. coli at household and source, plus arsenic in Bangladesh) is available for several countries in scope, but the microdata are controlled-access and cannot be redistributed. The site could cite published regional percentages from the PDF reports, not host the data.

### Cited Findings
- MICS water-quality method (Nissui plates, 100 mL household and source tests), first piloted in Bogra, Bangladesh in 2012 — [mics.unicef.org](https://mics.unicef.org/methodological-work/water-quality)
- MICS 2019 Bangladesh microdata are "third-party controlled-access data provided by UNICEF and cannot be redistributed" — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0343606)
- DHS: the brief says it requires registration and is not redistributable. I did not re-verify that this session.

### Inferences
- These are fit only for a national or divisional context sentence with citation, never for a per-place status.

### Gaps
- Which in-scope countries ran the MICS6 water-quality module (likely Bangladesh, Nepal, Pakistan provinces and Lao PDR; I did not check each).

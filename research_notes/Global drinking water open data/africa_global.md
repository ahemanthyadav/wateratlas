# Open drinking-water quality data: Africa and global/multi-country datasets (as of Nov 2026)

Scope: what could feed Water Atlas (static site; per-supply bottom line act / watch / ok / no recent tests from failed tests vs legal limit; otherwise a context map). Tests for addability: machine-readable (bulk/API), per supplier/municipality/district, open licence, geography, current.

Method note: research done 27 Nov 2026 with ~16 tool calls. "Confirmed" = fetched or queried directly by me. "Reported" = from a search-result extract of the primary page (not fully fetched). DWS IRIS (`ws.dws.gov.za`) **timed out on every fetch attempt** from this environment (4 URLs, two tools, http and https), and `www.dws.gov.za` returned **HTTP 403**; IRIS findings below therefore rest on search extracts and third-party descriptions, not a direct look.

## Q1. South Africa: Blue Drop / Green Drop / IRIS — what exists, in what form, under what licence?

### Takeaway
South Africa has the richest per-supply-system drinking-water-quality record in Africa: ~1,000 water supply systems (WSS) across 144 water services authorities (WSAs), each with microbiological and chemical compliance % against SANS 241 and a Blue Drop Risk Rating. But the public outputs are **PDF reports** (national + nine provincial) and **interactive IRIS web pages** (ASP.NET, monthly municipal results, map) with no documented bulk download, API or open licence that I could find. Verdict: **Partial** — the best candidate in Africa for a supply-level report, but it would need either PDF table extraction (audit-cycle snapshots, ~2 years old at release) or scraping/a data request to DWS; licence must be asked for.

### Cited Findings
**Programme cycle and latest results**
- 2025 Green Drop report (full) plus 2025 Blue Drop and No Drop *Progress Assessment* (PAT) reports were publicly released on 31 March 2026 — [PMG, 9 June 2026](https://pmg.org.za/committee-meeting/43264); [Mail & Guardian, 31 Mar 2026](https://mg.co.za/the-green-guardian/2026-03-31-sa-s-water-crisis-deepens-nearly-half-of-wastewater-systems-critical)
- 2025 Blue Drop PAT audit year = 1 Jul 2023 – 30 Jun 2024. Full Blue Drop was published Dec 2023 (audit period 1 Jul 2021 – 30 Jun 2022). "The next full Blue Drop report is planned to be published in March 2027." PAT is done in alternate years and covers fewer indicators: design capacity, capacity utilisation, **microbiological and chemical quality and monitoring compliance**, qualified staff, water safety plan completeness; results are a risk rating per WSA/system — [DWS presentation to Portfolio Committee, 9 Jun 2026](https://static.pmg.org.za/260609_GD_BD_ND_overall_findings_PC_9_June_26.pdf)
- 2025 Blue Drop risk results: 1,006 water supply systems; 61.9% (623) low risk, 19.7% (198) medium, 10.5% (106) high, 7.9% (79) critical — [DWS 2026/27 APP overview, PMG](https://static.pmg.org.za/260519Overview_of_DWS2026-27APP.pdf); low-risk up from 60.2%, critical down from 9.9% — [Mail & Guardian](https://mg.co.za/the-green-guardian/2026-03-31-sa-s-water-crisis-deepens-nearly-half-of-wastewater-systems-critical)
- DWS's own caveat: "due to the audit time-period neither the full Blue Drop or Blue Drop PAT report provide an indication of the current status of water quality in municipalities" — [Mail & Guardian quoting DG Sean Phillips](https://mg.co.za/the-green-guardian/2026-03-31-sa-s-water-crisis-deepens-nearly-half-of-wastewater-systems-critical)
- 2025 Green Drop: 848 wastewater systems across 144 WSAs, 47% (396) critical — [Engineering News, 1 Apr 2026](https://www.engineeringnews.co.za/article/new-drop-reports-shows-more-deterioration-of-south-africas-wastewater-systems-2026-04-01) (wastewater — context only, not drinking water)
- Provincial 2025 BD PAT reports are hosted as PDFs under the IRIS releases folder, e.g. Free State: `ws.dws.gov.za/IRIS/releases/FIN_FS_2025 BD PAT report_rev04 RM_SMM.pdf` (dated 17 Jun 2026 in index); it notes 465 systems improved their BDRR score vs 2023 and 432 regressed, and a transition from Regulation 2834 to Regulation 3630 — [search extract of the PDF](https://ws.dws.gov.za/IRIS/releases/FIN_FS_2025%20BD%20PAT%20report_rev04%20RM_SMM.pdf) (reported; not fetched)
- 2023 full Blue Drop provincial PDFs follow the pattern `ws.dws.gov.za/IRIS/releases/BD_2023_<PROV>_Report.pdf` (e.g. [KZN](https://ws.dws.gov.za/IRIS/releases/BD_2023_KZN_Report.pdf), [NW](https://ws.dws.gov.za/IRIS/releases/BD_2023_NW_Report.pdf)); national report copy at [ugu.gov.za](https://ugu.gov.za/wp-content/uploads/2024/09/BDN_2023_Report.pdf)

**What the reports contain per system**
- Drinking water quality is reported against SANS 241:2015 as "Institutional Water Quality Compliance (% Microbiological and % Chemical Qualities) for all the water supply systems assessed"; systems with no monitoring information are marked NI and allocated zero compliance. Chemical compliance distinguishes acute-health and chronic-health determinands — [2023 Blue Drop KZN report glossary](https://ws.dws.gov.za/IRIS/releases/BD_2023_KZN_Report.pdf)
- Blue Drop penalty 7b "Non-notification of DWQ Failure" applies if a WSI fails to present evidence of an Adverse Water Quality Alert Notice (incl. Boil Water Notice) for significant failures — same source. (So boil-water notices are assessed, but I found **no published national register/feed of boil water notices**.)
- 2023 Blue Drop findings on 2021/22 municipal self-monitoring: 54% of systems excellent/good and 46% poor/bad microbiological compliance; 76% excellent/good and 24% unacceptable chemical compliance; 14 WSAs did not report water quality data at all. DWS: "it is not safe to drink water if less than 97% of tests for microbiological contaminants and chemical compliance conducted over a year comply" (SANS 241) — [DWS DG presentation, Dec 2023 (WISA copy)](https://wisa.org.za/wp-content/uploads/2023/12/BDGDPATND_DGPresenta.pdf)

**IRIS (Integrated Regulatory Information System)**
- IRIS home `ws.dws.gov.za/IRIS` lists programmes (Blue Drop, Green Drop, Dispute Resolution, Bulk Tariff), menus "Programmes / News / Documents / Releases / Contacts / Dashboards", user "Guest"; footer "based on summaries calculated on 2026-10-20" — [IRIS home (search extract)](https://ws.dws.gov.za/IRIS)
- IRIS is "a web-based application… Information is uploaded by the Water Services Institution onto IRIS… IRIS contains an inventory of information on all registered water supply systems, tracks historic system performance" — [2023 BD KZN report](https://ws.dws.gov.za/IRIS/releases/BD_2023_KZN_Report.pdf). Water boards' lab results are submitted monthly to IRIS — [2023 BD NW report](https://ws.dws.gov.za/IRIS/releases/BD_2023_NW_Report.pdf)
- DWS: "The department provides monthly water quality data received from municipalities on its Integrated Regulatory Information System webpage… ws.dws.gov.za/iris/mywater.aspx" — [DWS DG presentation Dec 2023](https://wisa.org.za/wp-content/uploads/2023/12/BDGDPATND_DGPresenta.pdf)
- Public pages: `mywater.aspx` (search by town → municipality, supply system, sampling sites; map rates systems excellent/acceptable/poor/bad using microbiological results from the past 3 months and other results from the past year vs SANS 241:2015); `dashboard_status.aspx` "Potable Overview" (this year's compliance split microbiological / chemical / operational / disinfectant; micro rated excellent >99%, good 97–99%, poor 95–97%, bad <95%); `latestresults.aspx` "Drinking Water Quality in South Africa" with "detect my location"; `bluedropreport.aspx` — [EcoHub explainer, 9 Nov 2026](https://www.ecohub.co.za/blog/is-tap-water-safe-to-drink-in-south-africa) (secondary source; it reports the map panel did not load in early Nov 2026); [IRIS latestresults (search extract)](https://ws.dws.gov.za/iris/latestresults.aspx)
- DWS's systems menu lists IRIS-Water, IRIS-Wastewater, WSKS (National Water Services Knowledge System: national/provincial/WSA demography, backlogs, finances), No Drop, and a "Water Services Issue Tracker (WSIT)… for user requests for data" — [ws.dws.gov.za systems menu](https://ws.dws.gov.za/). WSIT suggests a formal data-request route exists.
- NGO OUTA publishes a self-help guide to reading IRIS for your area (i.e. no simpler public data product exists) — [OUTA](https://www.outa.co.za/projects/water-and-environment/drinking-water)
- SANS 241 edition 7 went out as a draft in July 2024; IRIS dashboards still measure against the 2015 edition — [EcoHub](https://www.ecohub.co.za/blog/is-tap-water-safe-to-drink-in-south-africa) (secondary)

### Inferences
- Unit of analysis maps well to Water Atlas: "water supply system" within a WSA (municipality/district/metro) ≈ a French UDI or Irish supply zone. Microbiological % and chemical % compliance vs SANS 241 (97% threshold) could drive act/watch/ok, and "NI" maps directly to "no recent tests".
- Two possible feeds: (a) PDF report-card tables per WSS (2023 full BD; 2025 PAT) — reproducible but 2–3 years stale and needs PDF parsing of ~10 large PDFs; (b) IRIS monthly results — current but only via scraping ASP.NET pages (viewstate/postbacks), which is fragile and licence-unclear. Neither has service-area polygons; geography would be WSA (municipal boundaries from Municipal Demarcation Board / Stats SA) plus treatment-works points if any are exposed.
- Licence: no open licence statement found for IRIS or the Blue Drop reports. SA government works are under Crown-style state copyright (Copyright Act 98 of 1978) unless released — treat as "ask DWS (bluedrop@dws.gov.za / WSIT)". This is inferred, not verified on a DWS page.
- The intermittent/blocked availability of `ws.dws.gov.za` from outside SA (timeouts here; EcoHub saw the map fail) is itself a pipeline risk.

### Gaps
- Could not open any IRIS page directly, so I cannot confirm whether `latestresults.aspx` or dashboards offer CSV/Excel export, how far back monthly results go, or whether per-determinand results (vs only % compliance) are public.
- No licence/terms-of-use page found for IRIS or dws.gov.za content.
- No national boil-water-notice register found; notices appear to be issued by individual municipalities.
- Did not check city open-data portals (e.g. City of Cape Town, which EcoHub says reports ≥99% SANS 241 compliance quarterly) for machine-readable per-zone results.

## Q2. Other African countries (brief)

### Takeaway
Across East/Southern Africa the pattern is the same: national regulators publish **annual PDF benchmarking reports** with a water-quality-compliance KPI **per utility** (Kenya WASREB ~95 WSPs, Tanzania EWURA 83 WSSAs, Zambia NWASCO 11 commercial utilities, Uganda WURD for NWSC + umbrella authorities). These are utility-level, roughly annual, and current to FY2024/25, but PDF-only, utility-scale (one figure for a whole city/region), mostly residual-chlorine + bacteriological composites, and all-rights-reserved or unlicensed. Verdict for all: **Weak–Partial** (usable as a hand-transcribed context layer, not a test-result feed). Nigeria, Ghana, Ethiopia, Egypt, Morocco, Tunisia: no machine-readable per-supply quality data found.

### Cited Findings
**Kenya — WASREB (Water Services Regulatory Board)**
- IMPACT report is WASREB's main public reporting tool; tracks nine KPIs incl. Drinking Water Quality; issues 1–18, latest Issue 18 covering 2024-2025 — [WASREB Impact Reports](https://wasreb.go.ke/impact-reports); [Impact 18 PDF](https://wasreb.go.ke/wp-content/uploads/2026/06/Impact-18-Report.pdf)
- DWQ indicator includes compliance with planned number of residual chlorine tests (tests conducted ÷ planned × 100) — [Impact 18 definitions](https://wasreb.go.ke/wp-content/uploads/2026/06/Impact-18-Report.pdf). Impact 16 assessed 92 WSPs (88 public, 4 private) — [Impact 16](https://wasreb.go.ke/wp-content/uploads/2024/06/Impact-Report-16.pdf); 95 WSPs submitted data in 2023/24 — [Impact 17 Highlights](https://wasreb.go.ke/wp-content/uploads/2025/06/Impact-17-Highlights.pdf)
- 41% of Kenyans live outside regulated WSP coverage — [Impact 17 Highlights](https://wasreb.go.ke/wp-content/uploads/2025/06/Impact-17-Highlights.pdf)
- WASREB systems: WARIS (utility reporting), MajiData (`majidata.go.ke`, national georeferenced WSS information system incl. WSP service areas, networks and SSSP locations, v3 in 2023) — [WASREB MajiData page](https://wasreb.go.ke/wasreb-systems/majidata-system). `majidata.go.ke` is a JavaScript app (confirmed: returns only "You need to enable JavaScript") — no documented download/API found.
- Verdict: **Partial** for a utility-level context map (WSP service-area geography exists in MajiData if obtainable); report data are PDF. No licence statement found.

**Tanzania — EWURA**
- Water Utilities Performance Review Report FY2024/25 (published ~Mar 2026): 83 WSSAs; compliance vs TZS 789:2018 for E. coli, turbidity, residual chlorine, pH; overall 97% E. coli, 77% turbidity, 27% residual chlorine, 85% pH; per-WSSA compliance in Appendix 2, Table A2.5 — [EWURA report FY2024/25](https://www.ewura.go.tz/uploads/documents/en-1774358609-EWURA%20-%20Water%20Utilities%20Performance%20Review%20Report%20for%20FY%202024-25.pdf)
- Compliance defined as samples passed ÷ samples tested × 100 — [EWURA DT report FY2020/21](https://www.ewura.go.tz/uploads/documents/en-1747288525-2020-21-District-and-Township-WSSA-Peformance-Review-Report-for-FY-2020_21.pdf). Series runs since 2008.
- National Audit Office: monitoring limited to max 8 parameters; e.g. Mwanza WSSA tested 4 of 21 parameters in 2024/25; heavy metals and inorganic ions untested — [NAOT performance audit 2025](https://nao.go.tz/uploads/Performance_Audit_Report_on_the_Regulation_of_Water_Utilities_in_Tanzania.pdf)
- Verdict: **Partial/Weak** — per-utility pass rates per parameter (closest in East Africa to a test-result basis), but PDF appendix only; no licence.

**Zambia — NWASCO**
- Annual Water Supply and Sanitation Sector Report; 2025 edition (calendar 2025, released Apr 2026) covers all 11 Commercial Utilities; water quality is the top-weighted KPI (20 points); reports back to at least 2015 listed for download — [NWASCO reports list](https://www.nwasco.org.zm/index.php/media-center/publications/water-supply-and-sanitation-sector-reports); [2025 report (ESAWAS copy)](https://www.esawas.org/wp-content/uploads/2026/07/NWASCO-SECTOR-REPORT-2025-FINAL.pdf)
- Licence: "All rights reserved. No part of this publication may be reproduced… without prior permission" — [NWASCO 2024 report](https://esawas.org/wp-content/uploads/2025/04/NWASCO-SECTOR-REPORT-2024-FINAL.pdf)
- Verdict: **Weak** (11 large utilities, PDF, all rights reserved).

**Uganda — NWSC and Ministry of Water & Environment (WURD)**
- NWSC posts weekly PDF "Website Report" lab tables for Kampala Water (≈10 monitoring points; EC, pH, turbidity, colour, E. coli, faecal/total coliforms, residual chlorine vs national standard), stamped "No any copy should be made of it or figures altered without the permission of the Managing Director" — [NWSC weekly report, 12–18 May 2025](https://www.nwsc.co.ug/wp-content/uploads/2025/05/Website-Report-12th-May-18th-May-2025.pdf). NWSC operates 277 gazetted water supply areas — [WURD report FY2023/24](https://www.esawas.org/wp-content/uploads/2025/04/WURD-Ministry-of-Water-Annual-Regulators-Report.pdf)
- WURD Annual Regulator's Report FY2024/25 (Dec 2025) gives water-quality compliance per utility/umbrella authority (5-year KPI table) — [WURD FY2024/25](https://www.esawas.org/wp-content/uploads/2025/12/WURD-Annual-Regulators-Report-FY-2024-25.pdf)
- NWSC strategic plan baseline: 63% compliance to potable water standards (target 85%) — [NWSC Strategic Plan 2025–2030](https://www.nwsc.co.ug/wp-content/uploads/2026/06/NWSC-Five-5-Year-Strategic-Plan-2025-2030-Web-Version.pdf)
- Verdict: **Weak** (actual test results exist but only for Kampala, weekly PDFs, explicitly no-copy).

**Regional — ESAWAS benchmarking**
- 10th ESAWAS multi-country benchmarking (2023/24): ten large utilities (Nairobi, Lusaka, DAWASA, Maputo, WASCO Lesotho, WASAC Rwanda, ZAWA Zanzibar, NWSC Uganda, Lilongwe, Ekiti State Nigeria); water quality is a composite of residual chlorine (40%) and bacteriological (60%) compliance; average fell from 96.9% to 93.1% — [ESAWAS report](https://www.esawas.org/wp-content/uploads/2025/09/10th-ESAWAS-WSS-Utilities-Benchmarking-Report_final.pdf). Verdict: **Weak** (10 utilities, PDF).

**Ghana**
- Urban supply by Ghana Water Limited (GWL), regulated by PURC, whose Water Quality Inspectorate audits compliance; rural/small towns by CWSA — [PURC Regulatory Brief 16, May 2025](https://purc.com.gh/attachment/282848-20250526090523.pdf); [J. Water & Health 2024 review](https://iwaponline.com/jwh/article/22/12/2370/106143/Ghana-s-water-safety-journey-A-review-of-efforts)
- PURC publishes audit findings (e.g. GWL Western and Central regions, June 2025) as narrative press releases — [MyJoyOnline, Oct 2025](https://www.myjoyonline.com/purc-audit-reveals-significant-improvements-in-water-treatment-facilities). Verdict: **Weak**.

**Rwanda / Nigeria** — only appear here via ESAWAS (WASAC; Ekiti State) and WPdx (below). **Ethiopia, Egypt, Morocco, Tunisia** — not researched in depth within the tool budget (see Gaps).

### Inferences
- None of these can support the per-supply act/watch/ok rule as built for FR/IE/DK: the unit is a whole utility (often a city or region), the measure is an annual % pass rate (frequently of residual-chlorine tests, which measures operations rather than contamination), and data are in PDFs without open licences.
- Most plausible use: a hand-curated "regulator-reported compliance by utility" context layer for Kenya + Tanzania (largest utility counts, annual, recent), with explicit caveats. Licensing would need permission requests.

### Gaps
- Ethiopia (MoWE / regulators), Nigeria (no national drinking-water regulator; NBS/UNICEF WASH NORM surveys), Rwanda (RURA annual reports), Egypt (EWRA/HCWW), Morocco (ONEE), Tunisia (SONEDE annual reports): not checked; I found nothing machine-readable incidentally, but this is absence of search, not evidence of absence.
- Did not verify whether WASREB WARIS or MajiData expose any public export.

## Q3. Global / multi-country datasets usable as context maps

### Takeaway
Three global sources are genuinely machine-readable and openly licensed enough to build context maps across Africa: **WPdx** (838k water points with GPS, functionality, and — for ~25k points — faecal coliform results; CC BY 4.0 per its submission policy; Socrata API), **GEMStat GFQA on Zenodo** (CC BY 4.0, 50M ambient freshwater measurements — not drinking water, thin in Africa), and **Eawag Podgorski & Berg arsenic/fluoride prediction rasters** (GeoTIFF, open research data). **JMP** has a new free API (national/subnational "safely managed" estimates) but its licence is non-commercial share-alike in the reports. **IBNET** is in transition and dashboard-gated. **GGIS** is a GeoNode catalogue with an API but mostly groundwater-level/hydrogeology layers.

### Cited Findings
**WPdx — Water Point Data Exchange (Global Water Challenge)** — verdict **Strong (as a context map), Weak (as a quality feed)**
- Two datasets, WPdx-Basic and WPdx+, "fully free and open to explore and download"; Basic includes all shared data with cleaning steps (GADM-based adm1–adm3, JMP improved/unimproved classification) — [WPdx Access Data](https://www.waterpointdata.org/access-data/) (confirmed)
- "Data is fully open and free to access. Data is machine readable via an API." — [WPdx About](https://www.waterpointdata.org/about)
- Licence: data providers license data "to the Water Point Data Exchange under the Creative Commons Attribution 4.0 license" — [WPdx Data Submission Policy](https://www.waterpointdata.org/data-submission-policy/); **conflict:** WPdx's own country extracts on HDX are labelled "Creative Commons Attribution Share-Alike" — [HDX WPdx Haiti](https://data.humdata.org/dataset/wpdx_hti). The Socrata view metadata has no licence field set (confirmed via `data.waterpointdata.org/api/views/jfkt-jmqa.json`).
- Confirmed via the Socrata API (`data.waterpointdata.org/resource/jfkt-jmqa.json`) on 27 Nov 2026: 838,209 rows; report_date range up to 2025-12-07. Columns include `lat_deg`, `lon_deg`, `report_date`, `status_id` (water present when assessed), `water_source`, `water_tech`, `clean_adm1..4`, `install_year`, `management`, `pay`, **`fecal_coliform_presence`, `fecal_coliform_value`**, `subjective_quality`. WPdx+ (`eqje-vguj`) adds `served_population`, `local_population`, `crucialness`, `rehab_priority`, `is_urban`, `staleness_score`, `is_latest`.
- Row counts by country (confirmed query): Uganda 142,600; Nigeria 119,484; Sierra Leone 102,778; Ghana 68,250; Liberia 48,697; Kenya 39,959; Ethiopia 31,050; Tanzania 28,256; Zimbabwe 24,357; Eswatini 23,995; Zambia 19,770; Rwanda 13,439; South Africa 24; Egypt few (Egypt not in top 60). Latest report_date: Uganda, Zambia, Ghana Dec 2025; Nigeria Jun 2025; Kenya Dec 2024; Tanzania May 2024; Ethiopia and Rwanda Dec 2022; Egypt Jan 2021; South Africa Dec 2020. Morocco and Tunisia: no rows returned.
- Rows with a faecal coliform field (confirmed query): Haiti 7,816; Ghana 5,137; Rwanda 5,076; Uganda 2,664; Sierra Leone 2,285; Zambia 1,878; Ethiopia 427; Malawi 50; others small.

**GEMStat (UNEP GEMS/Water, hosted by ICWRGC/BfG)** — verdict **Partial (ambient water only)**
- GFQA v3 on Zenodo (published 2 Feb 2026): all GEMStat data under open policy (CC BY 4.0 or equivalent); >50M measurements, 622 parameters, 22,982 stations, 42 countries, 1906–2024; one 201 MB zip of 80 CSVs plus station/parameter/method metadata; data under CC BY-NC 4.0 available separately via portal — [Zenodo record 18459694](https://zenodo.org/records/18459694); [GEMStat news, Feb 2026](https://gemstat.org/update-gfqa); updated annually — [GEMStat data portal](https://gemstat.org/data/data-portal/) (confirmed)
- Full database (Aug 2026): >60M entries, 91 countries, >31,000 stations, 1906–2025; portal downloads capped at 675 stations; data remain property of providers and must be attributed — [GEMStat About](https://gemstat.org/about); [GEMStat Data](https://gemstat.org/data-gemstat)
- The open (Zenodo) subset is concentrated in North America, Europe, India, Argentina, Mexico — [GEMStat news](https://gemstat.org/update-gfqa)

**Eawag groundwater arsenic & fluoride models (Podgorski & Berg)** — verdict **Strong (context raster)**
- Fluoride: global probability of groundwater F > 1.5 mg/L (WHO guideline) and population-at-risk maps "deposited as GeoTIFF rasters in the ERIC/open database (doi.org/10.25678/0006GQ)"; trained on 402,452 points; raw data not available — [Nature Communications 2022](https://www.nature.com/articles/s41467-022-31940-x). Africa holds 37–46% of the ~180M potentially affected and 14 of the top 20 countries — [Eawag risk maps page](https://www.eawag.ch/en/department/wut/projects/water-resource-quality/risk-maps)
- Arsenic: global probability of groundwater As > 10 µg/L at ~1 km; "Datasets from this study are available as Open Research Data: doi.org/10.25678/0001ZT" — [Eawag news 2020](https://www.eawag.ch/en/info/portal/news/news-detail/millions-of-people-drink-groundwater-contaminated-with-arsenic); 94–220M exposed, 94% in Asia — [Science 2020](https://www.science.org/doi/10.1126/science.aba1510)
- National model for Ghana fluoride (Araya et al. 2022) also exists — [GAP maps gallery](https://www.gapmaps.info/resources/our-maps)
- Viewable on GAP (gapmaps.org) — confirmed page loads; "Terms of Use © Eawag".

**WHO/UNICEF JMP** — verdict **Partial (national/subnational access context)**
- New JMP WASH data API: "free, programmatic access" to household, school and health-care estimates; endpoints `/{source}/estimates/country`, `/region`, `/subnational`, `/household/estimates/quintile`; CSV output — [JMP API docs](https://washdata.org/data/api). Confirmed live: `api.washdata.org/v1/household/estimates/subnational?country[]=KEN&format=csv` returned CSV (columns country, region_name, year, survey_code, latest_survey, service_type, service_level, value) — but in my sample the descriptor columns were blank, so usability needs testing.
- Downloads index offers World, Regions, Country and Inequalities Excel files — [JMP downloads](https://washdata.org/data/downloads) (confirmed)
- Licence: JMP reports carry **CC BY-NC-SA 3.0 IGO** — [JMP 2025 household report](https://cdn.who.int/media/docs/default-source/wash-documents/wash-coverage/jmp/jmp-2025-wash-households-lowres-launch.pdf?download=true.&sfvrsn=12ccab42_3); a third-party repackaging (openwashdata/jmpdata) labels the data CC BY — [GitHub openwashdata/jmpdata](https://github.com/openwashdata/jmpdata). No licence statement found on the API or downloads pages themselves.
- Biennial household updates; nearly 9,000 national datasets; 237 countries/areas — [washdata.org](https://washdata.org/data)

**IBNET (World Bank)** — verdict **Weak (now)**
- Moved to "New IBNET" (`newibnet.org` / `ib-net.org`); IBNET 1.0 numbers: 2,792 utilities, 152 countries; 15 KPIs; dashboards; utility data view needs free sign-up — [newibnet.org](https://newibnet.org/); [FAQ](https://newibnet.org/frequently-asked-questions). `newibnet.org/use-data` is behind a Cloudflare JS challenge (confirmed 403).
- Terms: "All key performance indicators (KPIs) will be publicly available on the IBNET 2.0 website and be available for download"; uploaders license aggregate KPI data to IBNET under CC BY 4.0 — [New IBNET terms](https://newibnet.org/new-ibnet-data-privacy-policy)
- A World Bank reproducibility package (2025) lists historical IBNET 1994–2022 and New IBNET 2022–2024 utility datasets as "forthcoming in the World Bank Development Data Hub" — [WB reproducibility catalog 484](https://reproducibility.worldbank.org/catalog/484)
- Old IBNET 1.0 database link: `database.ib-net.org/DefaultNew.aspx` — [wbwaterdata.org/ibnet](https://wbwaterdata.org/ibnet) (not tested). Note `ibnet.org` is an unrelated Baptist site (confirmed).

**IGRAC GGIS** — verdict **Weak–Partial**
- GeoNode 4.4.4 portal "for sharing data and information on groundwater resources", with map layers, documents, well and monitoring data — [ggis.un-igrac.org](https://ggis.un-igrac.org/) (confirmed). Public REST API works: `/api/v2/resources?search=fluoride` returned 1,058 matches (confirmed), but the top hit was a groundwater-level layer, i.e. search is broad; per-layer licences vary.

### Inferences
- Best context-map stack for Africa: Eawag fluoride (and arsenic) probability raster summarised to admin units + WPdx water-point functionality/source-type density + JMP subnational "safely managed" share. This mirrors the India groundwater context map approach and should carry the international "no health claims beyond linking the authority" rule.
- WPdx faecal coliform fields are too sparse and too heterogeneous (one-off NGO surveys of varying dates) to drive an act/watch/ok status; at most a "points tested / points with E. coli detected" count per district with dates shown.
- Licence caution: WPdx CC BY vs HDX CC BY-SA conflict, and JMP's NC-SA report licence, should be resolved (email info@waterpointdata.org; JMP via washdata.org contact) before publishing derived files.

### Gaps
- Could not read the ERIC/open (opendata.eawag.ch) records — blocked by an Anubis bot challenge — so the exact licence of the arsenic/fluoride GeoTIFFs (likely CC BY 4.0, typical for ERIC/open) is **unverified**.
- WHO GLAAS: not researched (it is a national-level survey of policy/finance, not quality data; low relevance).
- JMP data-file licence not stated on the API/downloads pages I saw.
- IBNET 1.0 database export availability and whether New IBNET KPI downloads include a water-quality compliance KPI not confirmed.

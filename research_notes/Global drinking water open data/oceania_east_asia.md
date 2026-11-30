# Open drinking-water quality data: Oceania and East Asia (as of 27 Nov 2026)

Scope: Australia (states and major utilities), New Zealand, Japan, South Korea, Taiwan, Hong Kong, Singapore, Macau, mainland China. Judged against what Water Atlas needs outside the US: machine-readable results or compliance per supplier, supply zone or municipality; lead/PFAS if possible; an open licence; some geography; reasonably current updates.

Method: CKAN APIs were queried directly (data.gov.au, data.nsw, data.qld, data.vic, data.sa, data.wa, data.gov.hk, e-Gov Japan, data.gov.sg), plus live calls to Taiwan's MOENV API and page fetches. "Confirmed" means I fetched the API or page this session. "Inferred" means it comes from search snippets or reasoning. catalogue.data.govt.nz (Incapsula) and pub.gov.sg (Cloudflare) blocked automated fetches, so their details come from search-result snapshots.

## Summary ranking

### Takeaway
**Taiwan** is the clear Strong candidate. It has national, sample-level, monthly results with county + township + sampling address + treatment plant, the legal limit on every row and a pass/fail flag, all under the Open Government Data License v1.0. **South Korea** is Strong but needs work: there is a national, monthly, per-plant API with lead, keyed by province and city, under "no restriction" terms, but it needs a free API key. **New Zealand** is Partial-to-Strong: annual supply-level compliance data (rules performance, advisories, notifications) from the regulator, CC BY. **South Australia (SA Water)** is the best Australian source: monthly per-system results plus a suburb-to-system lookup, CC BY 4.0. The rest of Australia, Japan nationally, Hong Kong, Singapore, Macau and mainland China are Weak for a per-supply bottom line.

| Jurisdiction | Best source | Unit | Format | Licence | Verdict |
|---|---|---|---|---|---|
| Taiwan | MOENV 每月自來水水質抽驗資料 (DWS_P_28) | sample × parameter, with county/township/address/plant | CSV/JSON/XML API | Open Government Data License, version 1.0 | **Strong** |
| South Korea | K-water 상수도법정수질정보 API (qltWtrSvc) + file datasets | treatment plant × month, with province/city/supplier | REST JSON/XML (key), CSV | data.go.kr "이용허락범위 제한 없음" (no restriction on use) | **Strong** (API key, plant-level not zone-level) |
| New Zealand | Taumata Arowai DWRR unit-record data + Hinekōrako register | registered supply × year | XLSX/CSV | Creative Commons Attribution 3.0 New Zealand (DWRR 2024) | **Partial → Strong** |
| Australia – SA | SA Water "Water Quality" (data.sa.gov.au) | supply system × month (12-month rolling vs ADWG) + suburb lookup | XLSX + CSV | CC BY (4.0 URL) | **Partial → Strong** for SA only |
| Australia – WA | Water Corporation annual report tables | locality × year (incl. PFAS) | PDF only | not stated | Weak (Partial if scraped) |
| Australia – NSW | NSW Health Drinking Water Database | sample | login-only; councils publish PDFs | n/a | Weak |
| Australia – VIC | DH Safe Drinking Water Act annual report | state/agency narrative | PDF | n/a | Weak (fluoridation-by-postcode CSV only) |
| Australia – QLD | Service provider KPI data | provider × year | XLSX | CC BY 4.0 | Weak/Partial (KPIs, not results) |
| Japan | JWWA 水道水質データベース; municipal CC BY CSVs | plant × year (max/min/mean/count) | web tables; scattered municipal CSV/XLSX | JWWA: unclear; municipal: CC BY | Weak nationally |
| Hong Kong | WSD Drinking Water Quality (data.gov.hk) | whole territory, 12-month min/max/mean vs standard | CSV/XLSX (UTF-16) | DATA.GOV.HK Terms and Conditions of Use | Weak (no geography) |
| Singapore | PUB Drinking water quality datasets | whole country × year | CSV/API | Singapore Open Data Licence | Weak (no geography) |
| Macau | Macao Water website | territory | web/PDF | not found | Weak |
| Mainland China | city/district health and utilities bureaus (HTML notices) | city/district/quarter | HTML/PDF | none | Weak |

## Taiwan

### Takeaway
**Strong.** The Ministry of Environment (環境部, MOENV) publishes national, sample-level tap-water compliance testing every month through an open API. Each row has county, township, sampling address, treatment plant, sample date, parameter, value, the legal standard and a per-sample pass/fail record. Lead is included. The licence is the Open Government Data License v1.0 (from background knowledge, not checked this session: it is stated to be compatible with CC BY 4.0). It is the closest analogue in this region to France's sample-level ministry data.

### Cited Findings
- Dataset 每月自來水水質抽驗資料 (monthly tap-water sampling data), publisher 環境部 (MOENV). Description: "環保機關每月自來水水質抽驗檢驗結果，包括：抽驗點、淨水場、採樣日期、檢測項目、檢測值及飲用水水質標準" (monthly results of local environmental agencies' tap-water sampling: sampling point, treatment plant, sample date, parameter, value and drinking-water standard). Fields: ckid, county, township, address, plant, ckdate, itemid, item, itemval, standards. CSV/JSON/XML. Updated every month. Licence 政府資料開放授權條款-第1版 (Open Government Data License, version 1). First listed 2021-05-17; metadata updated 2026-10-29. — [data.gov.tw/dataset/139648](https://data.gov.tw/dataset/139648)
- The same dataset on the MOENV platform has code DWS_P_28, owner 環境部水質保護司, "最後更新時間 2026-11-15". — [data.moenv.gov.tw DWS_P_28](https://data.moenv.gov.tw/dataset/detail/DWS_P_28)
- **Confirmed by live API call** (`https://data.moenv.gov.tw/api/v2/dws_p_28?api_key=…&format=JSON`). Example row: `{"ckid":"09981150200654","county":"宜蘭縣","township":"三星鄉","address":"天福村東興路60號","plant":"天送埤淨水場","ckdate":"1150223","itemid":"FREECL","item":"自由有效餘氯","itemval":"0.54","standards":"0.2~1"}`. Each sample also carries an `itemid=PASS` (合格) row with itemval 1 (pass) or 0 (fail). Filtering `PASS=0` returned failed samples, e.g. Kaohsiung 燕巢區, 大崗山給水廠嶺口淨水場, 2026-02-04. The API key is the public one embedded in data.gov.tw download links. — [data.gov.tw/dataset/6355 (shows key pattern)](https://data.gov.tw/dataset/6355)
- **Lead confirmed**: `itemid=PB` rows, e.g. Kinmen 金沙鎮 擎天水塔 2026-02-02, "ND", standard "0.01" (mg/L). — live API call, same endpoint.
- **History depth caveat (confirmed)**: an ascending sort on ckdate returned 2023-07-03 (ROC 112.07.03) as the earliest record. The descending sort returned 2026-02-25. The API therefore appears to hold a rolling window of about 2.5 years. Date formats are mixed ("1150223" vs "112.07.03", both ROC calendar). The newest record (Feb 2026) lags the metadata date (Nov 2026), so the publication lag may be several months, or the sort is lexical because of the mixed formats. — live API calls
- Aggregate companions under the same licence: 自來水水質抽驗結果(依件數) (dws_p_01: month × county, tests, passes, failures), since 2013, monthly — [data.gov.tw/dataset/6355](https://data.gov.tw/dataset/6355); 自來水水質抽驗檢驗結果 (STAT_P_122: county-level failure rate), monthly — [data.gov.tw/dataset/89035](https://data.gov.tw/dataset/89035); a "by parameter" version (依項目) is also listed as related.
- Scale: national tap-water tests run about 10,000–12,000 samples a year with roughly 3–18 failures a year from 2014 to 2025 (failure rate 0.03–0.15%), per the MOENV monthly statistics release for Aug 2026. — [MOENV 飲用水水質檢驗結果 11508 (PDF)](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/jkrRR3dNXJWrbXt)
- Monthly PDF bulletins and yearly by-region and by-parameter tables back to at least 107 (2018) are on the MOENV drinking-water site. — [dwsiot.moenv.gov.tw](https://dwsiot.moenv.gov.tw/waterquality_article_list)
- City-level extras: Tainan EPB publishes wide-format monthly results per supply system, plant and township with about 70 parameters, including lead and dioxin, one dataset per year 110–115 (2021–2026), Open Government Data License v1 — [data.gov.tw/dataset/161382](https://data.gov.tw/dataset/161382); Taichung EPB results from Taiwan Water Corp district 4, Open Government Data License v1.0 — [data.gov.tw/en/datasets/83553](https://data.gov.tw/en/datasets/83553); a Taipei City dataset (臺北市飲用水水質檢驗資料) is listed as related.

### Inferences
- Bottom line per township or per treatment plant is feasible: "act" if any PASS=0 sample on a health parameter in the window, "watch" for aesthetic-only failures, "ok" otherwise, and "no recent tests" for townships with no samples. The `standards` field lets the pipeline classify the exceedance without a separate limits table.
- Geography: county + township names join cleanly to Taiwan's official township boundaries (MOI, also open data). Plant names allow a plant-level view, but I did not find official supply-zone outlines.
- The roughly 2.5-year API window means the pipeline should snapshot each month to build history. That matches Water Atlas's existing `data/snapshots/` pattern.
- These are regulator spot checks (about 1,000 samples a month nationally), not the utility's own monitoring. Many townships may go months without a sample, so the "no recent tests" state will matter.

### Gaps
- PFAS: not seen in the parameter list sampled. Taiwan has no PFAS tap-water standard that I could confirm this session.
- I did not confirm whether a bulk full-history download exists beyond the API's rolling window, or the API's maximum `limit`.
- Taiwan Water Corporation's and Taipei Water Department's own monitoring datasets were not inspected.

## South Korea

### Takeaway
**Strong but heavier to build.** K-water runs the national waterworks information system (국가상수도정보시스템, waternow.go.kr). Through data.go.kr it exposes a REST API of the legally mandated monthly tests at every treatment plant run by local and regional water suppliers. Each record carries the plant name, supplier, province (시도) and city/county (시군구), with about 60 parameters including lead. Terms are free with no restriction on use. A free data.go.kr service key is required.

### Cited Findings
- OpenAPI 한국수자원공사_상수도법정수질정보 조회 서비스 (K-water legal water-quality information). Endpoint `apis.data.go.kr/B500001/qltWtrSvc/MonPurification` (monthly treatment-plant water). Sister operations cover monthly lake (호소) and river-bed (하천복류수) source water. Request parameters: year, month, BSI (province), SIGUN (city). Response fields include FCLT_NAM (plant), REGN_CTY (supplier, e.g. "경기도 의정부시"), BRTC_NM (province), SIGNGU_NM (city/county), COLL_DAT (sample date), INORG_NAM (testing lab), TC/EFC (coliforms, E. coli: detected / not detected), PB (lead), AS, NON (nitrate), BRO (bromate), aesthetic items, and ODOR/TW pass/fail ("적합/부적합"). JSON+XML. Updates listed as 실시간 (real time). Free, auto-approved, 10,000 calls/day on a development account. 이용허락범위: "이용허락범위 제한 없음" (no restriction on permitted use). Registered 2021-09-28, modified 2025-08-27. — [data.go.kr/data/15090339/openapi.do](https://www.data.go.kr/data/15090339/openapi.do)
- The same service is a national standard dataset, 전국상수도수질검사표준데이터: "지방자치단체와 한국수자원공사에서 실시한 수돗물 수질검사 결과 정보" (tap-water test results from local governments and K-water). Responsible ministry 기후에너지환경부 (Ministry of Climate, Energy and Environment); provider K-water; source system waternow.go.kr. — [data.go.kr/data/15013114/standard.do](https://www.data.go.kr/data/15013114/standard.do)
- **Confirmed** that the API needs a key: an unauthenticated call returned HTTP 401 `SERVICE_KEY_IS_NULL`. — live call to apis.data.go.kr
- File dataset 한국수자원공사_법정수질검사결과_먹는물_정수장 (legal test results, drinking water, treatment plants): CSV with month, supplier, facility, location (소재지), source, capacity, sample date and parameters incl. lead, uranium, VOCs and pesticides. Covers Jan–Dec 2025. Annual. Registered 2026-08-24. No restriction on use. — [data.go.kr/data/15093930/fileData.do](https://www.data.go.kr/data/15093930/fileData.do)
- 한국수자원공사_상수도 정수 수질검사 정보: API of treated-water tests covering "전국 160개 지자체" (160 local governments nationwide). Registered 2024-08-28. No restriction on use. — [data.go.kr/data/15134145/openapi.do](https://www.data.go.kr/data/15134145/openapi.do)
- Other K-water APIs: daily/weekly/monthly water quality at K-water regional plants (`apis.data.go.kr/B500001/waterways/wdr/...`) — [data.go.kr/data/15099100](https://www.data.go.kr/data/15099100/openapi.do); hourly residual chlorine, pH and turbidity at plants — [data.go.kr/data/15057290](https://www.data.go.kr/data/15057290/openapi.do).
- waternow.go.kr/web/tapWaterData timed out from this environment.

### Inferences
- A per-city (시군구) bottom line is feasible: join SIGNGU_NM to official 시군구 boundaries, which are openly published by Statistics Korea and the MOIS administrative code list. Results are at the treatment-plant outlet, though. Tap-level (수도꼭지) and distribution results may sit on waternow and not in this API, so lead at the tap is not covered.
- data.go.kr's "이용허락범위 제한 없음" generally corresponds to KOGL Type 1 (attribution only). The dataset pages show the plain "no restriction" wording, not a KOGL badge, so cite it as such.
- Treatment plants rarely fail Korea's legal standards, so most cities would show "ok". The value is mainly measured levels (lead, nitrate, uranium).

### Gaps
- PFAS: Korea has no legal PFAS standard in these field lists. Not found.
- History depth of the API (the sample shows 2018 parameters) was not verified without a key. The CSV file covers 2025 only.
- Supply-zone outlines (급수구역) were not found as open data.
- Tap-water (수도꼭지) sampling results: probably on waternow.go.kr. Not verified.

## New Zealand

### Takeaway
**Partial, leaning Strong.** The Water Services Authority – Taumata Arowai publishes annual unit-record data behind its Drinking Water Regulation Report (DWRR). It covers every registered supply: safety plans, laboratory and supplier notifications, short- and long-term consumer advisories (boil-water notices), bacteria and protozoa barriers, rules performance and source monitoring. Licence: CC BY 3.0 NZ for 2024. It gives compliance status per supply, not raw sample results. The public supplies register gives region and territorial authority, which serves as the geography.

### Cited Findings
- data.govt.nz dataset "Drinking Water Regulation Report 2024" (The Water Services Authority). Licence **Creative Commons Attribution 3.0 New Zealand**. "The unit record data for the DWRR 2024 is now available for download below in excel and .csv format." Includes aggregated data for **1,528 publicly registered** council, government, private and community supplies (Part I) and detailed self-reported performance against the Drinking Water Quality Assurance Rules for 995 council and government supplies (Parts II–III). Resources: DWRR 2024 Supply Summary.xlsx, DWRR2024 Detailed Data.xlsx, DWRR 2024 CSV files (zip). Annual. Created 28 July 2025. — [catalogue.data.govt.nz/dataset/drinking-water-regulation-report-2024](https://catalogue.data.govt.nz/dataset/drinking-water-regulation-report-2024) (via search snapshot; direct fetch was blocked by Incapsula)
- DWRR 2025 (calendar 2025) is published with a "Unit level data" outbound link. Older years: DWRR 2023 Supply Summary XLSX and Detailed Data XLSX; DWRR 2021 and 2022 as PDF. Page last updated 21 September 2026. — [taumataarowai.govt.nz water services insights](https://www.taumataarowai.govt.nz/about-us/reports-and-publications/water-services-insights-and-performance) (fetched)
- The DWRR 2024 says the published supply-level list covers "Drinking water safety plans (DWSPs); Supplier and laboratory notifications; Short-term and long-term consumer advisories; Bacteria and protozoa barriers; Rules performance; Source water monitoring". — [DWRR 2024 PDF](https://www.waterservicesauthority.govt.nz/assets/Uploads/Network-Performance/Drinking-Water-Regulation-Report-2024.pdf)
- DWRR 2025: 575 suppliers own 1,595 registered supplies serving 84% of the population (about 4.5 million). Supplies registered as at 31 Dec 2025. — [DWRR 2025 PDF](https://www.taumataarowai.govt.nz/assets/Uploads/Network-Performance/Drinking-Water-Regulation-Report-2025.pdf?esid=606a37e7-3fb5-f111-aaac-6045bde4c9c9&recipientid=contact-701f615e7125f0118c4e0022480fe1ea-7d9f7d278e00487c8d6c9b9d275988c0)
- The public register of drinking-water supplies on Hinekōrako can be filtered by region, territorial authority, public health unit and supply type. "Some drinking water supplies are not required to register until 2028". It is a JavaScript portal and I saw no bulk export. — [hinekorako.taumataarowai.govt.nz/publicregister/supplies](https://hinekorako.taumataarowai.govt.nz/publicregister/supplies)
- Suppliers report rules compliance through Lutra, WaterOutlook or an Excel template. The data is self-reported and the regulator flags data-quality limits. — [DWRR 2024 PDF](https://www.waterservicesauthority.govt.nz/assets/Uploads/Network-Performance/Drinking-Water-Regulation-Report-2024.pdf)
- The Network Environmental Performance Report 2024/25 also has unit-level data (559 public drinking-water networks). Its PDF says the information "may be reproduced without permission… the Water Services Authority – Taumata Arowai must be acknowledged". — [NEPR 2024/25 PDF](https://www.taumataarowai.govt.nz/assets/Uploads/Network-Performance/Network-Environmental-Performance-Report-2024-25.pdf)

### Inferences
- A NZ bottom line would be built on regulatory compliance records, not failed samples: "act" = E. coli notification or long-term advisory such as a boil-water notice, "watch" = rules partly met, "ok" = rules met. That departs from the "failed tests vs legal limit" rule used for other countries and would need its own definition. Water Atlas's US model (violations) is a closer fit than the EU one.
- The geography join would be supply → territorial authority (67 TAs, Stats NZ boundaries CC BY 4.0). Supply-zone polygons are not published.
- Data is one year per release, so currency lags 6–9 months after the calendar year ends.

### Gaps
- Exact DWRR 2025 licence and column list: data.govt.nz blocked fetches. Assume CC BY (3.0 NZ or 4.0) but confirm before use.
- No sample-level lead or PFAS data found. Raw lab results stay in Hinekōrako and are not public.
- Whether the supply register has a stable public supply ID that is also in the DWRR CSVs was not verified.
- Historic per-supply compliance from before 2021 (Ministry of Health / ESR annual reports, drinkingwater.org.nz) was not checked.

## Australia

### Takeaway
There is no national dataset. Drinking water is regulated by each state's health department against the (non-binding) Australian Drinking Water Guidelines (ADWG). **South Australia (SA Water)** is the only state found with a machine-readable, regularly updated, per-system open dataset (monthly, CC BY 4.0, with a suburb-to-system lookup): **Partial-to-Strong for SA**. Water Corporation (WA) publishes a detailed per-locality annual table including PFAS, but only as PDF. NSW keeps sample results in a login-only Health database. Victoria and Queensland publish PDF annual reports or KPIs. Australia overall: **Weak/Partial**. A national site would cover SA only, unless the WA PDF tables are scraped.

### Cited Findings
- **SA Water – "Water Quality"** (data.sa.gov.au, mirrored on data.gov.au). About 350,000 analytical results a year. "The following water quality performance results sheet compares the quality of your tap water over the last 12 months to the Australian Drinking Water Guidelines (2011)". Licence "Creative Commons Attribution" with licence URL http://creativecommons.org/licenses/by/4.0. 102 resources: monthly XLSX "Water quality performance results" from **May 2018 to end of Sept 2026** (latest uploaded 2026-10-29), plus "Water Quality Systems and Suburbs" CSV and a metadata XLSX. — [data.sa.gov.au package_show water-quality](https://data.sa.gov.au/data/api/3/action/package_show?id=water-quality) (fetched); data.gov.au mirror lists "Creative Commons Attribution 3.0 Australia" — [data.gov.au search](https://data.gov.au/data/api/3/action/package_search?q=drinking%20water%20quality) (**licence version conflict: 4.0 on the state portal, 3.0 AU on the federal mirror; the state portal is the primary source**)
- **Confirmed** SA "Systems and Suburbs" CSV (dated 29-9-2025): about 905 rows mapping town/suburb → supply system, e.g. "Aldgate,Summit", "Amata,Amata", "Aldinga Beach,Myponga metro (supplying outer southern Adelaide)". Suburbs can map to more than one system. — [CSV](https://data.sa.gov.au/data/dataset/996ec2ae-d52c-4d7e-be9c-d4dab1c1aa45/resource/097c6b91-40a3-43cc-9ef1-e9e48b7b7f07/download/water-quality-systems-and-suburbs-29-9-2025.csv)
- SA Health also published "South Australian Monitoring and Surveillance System" indicator XLSX (last modified 2019, CC BY). Stale. — [data.sa.gov.au search](https://data.sa.gov.au/data/api/3/action/package_search?q=drinking%20water)
- **NSW**: "The Database holds treated drinking water verification monitoring results on behalf of local water utilities, that own the data. Access is restricted to water utilities, laboratories and agencies involved in regulation". — [NSW Health drinking water database](https://www.health.nsw.gov.au/environment/water/Pages/drinking-water-database.aspx). Councils re-publish extracts as PDFs, e.g. Oberon (sample site, date, E. coli, chlorine, turbidity) — [Oberon PDF](https://www.oberon.nsw.gov.au/files/sharedassets/public/v/1/documents/ts-documents/microbiology-april-july-2026.pdf); Wingecarribee annual report with supply-system compliance % and PFAS (n=2) — [WSC PDF](https://www.wsc.nsw.gov.au/files/assets/public/v/1/residents/water-and-sewer/drinking-water-quality/nsw-health-annual-water-quality-report-2025.pdf).
- Sydney Water's entries on data.nsw/data.gov.au ("Daily Drinking Water Quality Report", "Water Analysis Report") are HTML links only (format "HTML"), licensed CC BY (3.0 AU on data.gov.au). — [data.nsw daily DWQ report](https://data.nsw.gov.au/data/en/dataset/daily-drinking-water-quality-report)
- **Victoria**: Department of Health Safe Drinking Water Act 2003 annual report 2024–25 (PDF). It regulated 20 water agencies and 478 water sampling localities, with 11 E. coli detection reports, 3 non-compliant, and 4 boil-water advisories. Standards: E. coli none per 100 mL, THM ≤0.25 mg/L, turbidity 95th percentile ≤5 NTU. — [Vic DH annual report 2024–25](https://www.health.vic.gov.au/sites/default/files/2026-04/safe-drinking-water-act-2003-annual-report-2024-25.pdf); report archive back to 2017–18, PDF/Word only — [health.vic.gov.au annual reports](https://www.health.vic.gov.au/water/drinking-water-quality-annual-reports). Each agency publishes its own PDF report, e.g. East Gippsland Water per-locality E. coli table — [EGW PDF](https://egwater.vic.gov.au/images/publications/Drinking_Water_Quality_Annual_Report_2024-25.pdf). The only machine-readable DH item found: "Victorian water fluoridation status by postcode" CSV, CC BY 4.0 — [discover.data.vic.gov.au search](https://discover.data.vic.gov.au/api/3/action/package_search?q=drinking%20water%20quality).
- **Queensland**: "Queensland water and sewerage service provider key performance indicator data" XLSX (customer service, water security, finance KPIs; annual under s578A of the Water Supply (Safety and Reliability) Act 2008), CC BY 4.0, updated 2026-05-15; plus a "Service providers register". — [data.qld.gov.au](https://www.data.qld.gov.au/api/3/action/package_show?id=water-and-sewerage-service-provider-qld-key-performance-indicator-data). Gladstone Area Water Board treatment plant CSV, last updated 2020. — same portal search.
- **Western Australia – Water Corporation**: Drinking Water Quality Annual Report 2024–25 with per-locality "Health related variables" tables. E. coli samples taken, samples >0 cfu/100 mL, max, requirement met; Naegleria; fluoride; nitrate; pesticides; **PFAS**; radiological; THMs; metals. Separate PDFs by region (Perth, Mid West, Goldfields & Agricultural, South West, Great Southern, North West). Separate report for Aboriginal Communities Water Services. — [Perth health tables PDF](https://pw-cdn.watercorporation.com.au/-/media/watercorp/documents/about-us/our-performance/drinking-water-quality/dwq-annual-report-perth-health-tables.pdf); [Water Corporation DWQ page](http://www.watercorporation.com.au/about-us/our-performance/drinking-water-quality). States "All scheme drinking water we supply is fully compliant with new draft guidelines for… PFAS". — same page. WA's catalogue has source-protection areas (DWER-033, "Custom (Active Acceptance)" licence) but no results. — [catalogue.data.wa.gov.au search](https://catalogue.data.wa.gov.au/api/3/action/package_search?q=drinking%20water)
- data.gov.au search for "drinking water PFAS" returned 0 datasets. — [data.gov.au API](https://data.gov.au/data/api/3/action/package_search?q=drinking%20water%20PFAS)

### Inferences
- SA Water could support a per-system bottom line (12-month rolling health-parameter compliance → act/watch/ok), with suburbs as the search/geography key (join to ABS suburb/locality boundaries, CC BY 4.0). I did not open the XLSX to confirm its columns (per-system × parameter with compliance flag is inferred from the description).
- WA Water Corporation's tables are well structured and include PFAS per locality. Parsing the PDF tables (e.g. with pdfplumber) once a year would give a Partial source. The licence is unclear, though, which is a blocker for republishing.
- Bureau of Meteorology's National Performance Report (urban water utilities, CC BY) has utility-level water-quality compliance indicators. Not checked this session, so treat it as a lead only.
- Australia's ADWG are guidelines, not legal limits, so "failed vs legal limit" maps to "did not meet ADWG health guideline" or state-regulation standards (Vic Schedule 2).

### Gaps
- Tasmania (TasWater), ACT (Icon Water), Northern Territory (Power and Water) and Queensland's big utilities (Seqwater/Urban Utilities, Unitywater) were not searched. They probably publish PDF annual reports only.
- National PFAS: no open per-supply dataset found. The NHMRC revised PFAS guideline values (2025) were not re-checked.
- SA XLSX column structure was not opened.

## Japan

### Takeaway
**Weak nationally.** The Japan Water Works Association (JWWA) runs the national 水道水質データベース: per utility and per treatment plant, annual max/min/mean/test count for every standard item, FY2022 onward. It is web tables or PDF with no stated open licence. Many municipalities publish monthly results as CC BY open data (Matsuyama, BODIK-hosted cities), but coverage is patchy and formats differ. Tokyo publishes quarterly results and has an address → supply-zone lookup on its website. National PFAS results are on utility pages, not in a single dataset.

### Cited Findings
- JWWA 水道水質データベース: "全国の水道事業者等が実施した水道水の水質検査結果の概要を掲載" (summary of test results by all waterworks). Target years 令和4年度以降 (FY2022 onward). Items: legal standard items, management target items, pesticides. Individual data: "全国の水道事業者・用水供給事業者の各浄水場における検査状況（最高値・最小値・平均値・検査回数）" (per-plant max, min, mean and test count for each utility), split into raw, plant-outlet and tap water. Page footer "Copyright(c)2006 Database of Water Quality of Aqueduct." No licence statement. — [jwwa.or.jp/mizu](http://www.jwwa.or.jp/mizu/index.html) (fetched; Shift-JIS)
- The National Diet Library guide says the database covers "令和2年度以降" (FY2020 onward), which conflicts with the JWWA homepage's "令和4年度以降". Older years appear only in the printed 『水道統計 水質編』 (to FY2023). — [NDL リサーチ・ナビ](https://ndlsearch.ndl.go.jp/rnavi/stm/post_400132)
- The e-Gov data portal (data.e-gov.go.jp) CKAN search for 水道水質 returned 977 hits, mostly MHLW/MOE reports and PDFs, with no national results dataset. — [e-Gov CKAN API](https://data.e-gov.go.jp/data/api/3/action/package_search?q=%E6%B0%B4%E9%81%93%E6%B0%B4%E8%B3%AA)
- Municipal examples: Matsuyama City 水質検査結果（上水道）, monthly Excel 2018-04 to 2026-08, licence CC-BY, updated monthly — [Matsuyama open data](https://www.city.matsuyama.ehime.jp/shisei/opendata/metadata/suisitujousui.html); BODIK-hosted municipal 水質検査結果 CSVs harvested into e-Gov with licence "CC BY 4.0", quarterly updates — [e-Gov resource](https://data.e-gov.go.jp/data/en/dataset/04d7144d-f975-4104-981f-ff4b3885a5c6/resource/8b2bd5e3-8c56-4fe6-aa96-26e4390804af).
- Tokyo Metropolitan Waterworks Bureau: quarterly test results per FY (R5–R8), daily residual chlorine, annual 水質年報, PFOS etc. results via FAQ page, and a 配水系統 address search (which plant serves an address). — [waterworks.metro.tokyo.lg.jp/suigen/data](https://www.waterworks.metro.tokyo.lg.jp/suigen/data). Sapporo: monthly PDFs and annual PDFs. — [Sapporo](https://www.city.sapporo.jp/suido/overview/suishitu/result/suishitsunenpou.html)
- Drinking-water standards are now under the Ministry of the Environment (環境省 "水道水質基準について"), per the NDL guide. — [NDL リサーチ・ナビ](https://ndlsearch.ndl.go.jp/rnavi/stm/post_400132)

### Inferences
- JWWA's per-plant max values vs the standard could yield an annual per-utility bottom line, but scraping a copyrighted association database without a licence is risky. It would need JWWA's permission. Treat it as Weak until a licence is confirmed.
- Japan's PFOS+PFOA was reportedly being raised from a management target to a legal standard (50 ng/L) from April 2026. I did not verify this in this session; re-check before relying on it.

### Gaps
- JWWA database file format (HTML vs PDF vs Excel) and terms of use: the list page URL returned 404 and the about page lists PDFs.
- No national per-utility PFAS dataset found (MOE/MHLW national surveys were not checked).
- Utility service-area polygons: the MLIT 国土数値情報 has water-supply facility data (上水道関連施設), not checked.

## Hong Kong

### Takeaway
**Weak.** The Water Supplies Department (WSD) publishes territory-wide 12-month min/max/mean statistics against the HK Drinking Water Standards on DATA.GOV.HK. The data is clean and current, but there is no geographic breakdown, so there is nothing to map. The licence is DATA.GOV.HK's own Terms and Conditions of Use, which allow free commercial and non-commercial reuse.

### Cited Findings
- WSD datasets on DATA.GOV.HK: Drinking Water Quality Full Report (XLSX), Part A microbiological, Part B chemicals, Part C radiological, Part D other (CSV, English and Traditional Chinese). Update frequency "Every 6 months" (rolling 12-month periods Apr–Mar and Oct–Sep). History back to Oct 2016–Sep 2017. Latest: Oct 2024–Sep 2025, Part C modified 2026-10-05. — [data.gov.hk package_show Part B](https://data.gov.hk/en-data/api/3/action/package_show?id=hk-wsd-wsd1-water-quality-data-part-b) (fetched)
- **Confirmed** file content (UTF-16 tab-separated despite the .csv extension): columns Parameter, Unit, "Monitoring Data (10/2024 – 09/2025) Minimum/Maximum/Average", Guideline Value, Compliance (e.g. "Aluminium mg/L <0.01 0.12 0.02 ≤0.2 Yes"). — [WSD CSV](https://www.wsd.gov.hk/datagovhk/en-data/drinking_water_quality_Oct2024-Sep2025_full_report_e-Part_B.csv)
- CKAN metadata has `license_title: null`. The portal terms read: "You are allowed to browse, download, distribute, reproduce, hyperlink to, and print the Data for both commercial and non-commercial purposes on a free-of-charge basis on condi[tions]…" — [DATA.GOV.HK Terms and Conditions](https://data.gov.hk/en/terms-and-conditions) (fetched, truncated)

### Inferences
- Usable only as a single "Hong Kong" card (all parameters compliant, with measured levels). WSD's lead-in-water programme (post-2015 lead crisis) results by building are published on WSD web pages, not as open data (not verified this session).

### Gaps
- The full conditions of the DATA.GOV.HK terms (attribution wording) were truncated.
- Per-zone or per-treatment-works data were not found.

## Singapore

### Takeaway
**Weak.** PUB publishes one national annual table (parameter, unit, average, range, 2023–2025) under the Singapore Open Data Licence. There is no sub-national breakdown, so the most it could support is a single country card.

### Cited Findings
- data.gov.sg "Drinking water quality datasets", publisher PUB. CSV of 384 rows, columns Year, Parameter, Units, Average, Range, data Jan 2023 – Dec 2025, last updated 18 Jun 2026. Licence "Free forever for personal or commercial use, under the Open Data Licence". API via datastore_search. — [data.gov.sg](https://data.gov.sg/datasets/d_f397c39929978d3047e0e32430c6763b/view)
- PUB's 2025 PDF shows all parameters meet WHO/regulatory values. Regulation moved from the EPH (Water Suitable for Drinking) (No. 2) Regulations 2019 to the Food Safety and Security (Non-Packaged Drinking Water) Regulations 2025 on 28 Nov 2025. — [PUB PDF](https://www.pub.gov.sg/-/media/PUB/PDF/SG-Drinking-Water-Quality.pdf)

### Gaps
- PFAS: not in the snippet. Unknown whether PUB reports it.

## Macau

### Takeaway
**Weak / not found.** Macao Water (澳門自來水股份有限公司) publishes water-quality information on a JavaScript-rendered website. No open dataset or licence was found. Macau's DSPA monitoring reports cover environmental (not drinking) water.

### Cited Findings
- macaowater.com water-quality pages returned only the site title to a non-JS fetch. — [macaowater.com](https://www.macaowater.com/water-quality)
- DSPA 2024 water monitoring report covers 3 automatic environmental water-quality stations (北灣, 路氹城生態保護區, 內港), not drinking water. — [DSPA PDF](https://www.dspa.gov.mo/Publications/MonitorReport/2024-WaterMonitorReport_SC.pdf)
- Hengqin (the adjacent mainland zone, Macau supplied) publishes quarterly tap-water monitoring tables in HTML: sampling site, supplier plant, date, parameters, pass/fail and health advice. — [hengqin.gov.cn](https://www.hengqin.gov.cn/livelihood/tzgg/yl/content/post_3937147.html)

### Gaps
- Macau's data.gov.mo portal was not searched.

## Mainland China

### Takeaway
**Weak.** Disclosure is mandated: cities publish monthly or quarterly drinking-water notices against GB 5749-2022. They come as scattered HTML or PDF notices by city water bureaus, district health commissions and CDCs, with no national dataset, no API and no open licence. Collecting nationally would mean scraping thousands of government pages with inconsistent formats. Not viable for Water Atlas.

### Cited Findings
- Example: Shanghai Putuo district health commission publishes quarterly secondary-supply tap-water results (max/min/mean, compliance % per indicator, GB 5749-2022). — [shpt.gov.cn](https://shpt.gov.cn/zhengwu/ggwsjd-wjwzhjd/2026/306/206952.html)
- Example: Wuxi municipal bureau monthly "饮用水水质安全状况报告" (source, plant outlet and network water; 100% compliance), sampled by the 国家城市供水水质监测网 Wuxi station. — [wuxi.gov.cn](https://www.wuxi.gov.cn/doc/2026/07/06/4804063.shtml)
- Example: Shanghai Ecology & Environment Bureau monthly source-water (not tap) reports for 4 municipal sources. — [sthj.sh.gov.cn](https://sthj.sh.gov.cn/hbzhywpt1143/hbzhywpt1150/20250407/ca0330b7ecf2465196768ecbd5a4108f.html)
- Hengqin quarterly tap-water table, HTML. — [hengqin.gov.cn](https://www.hengqin.gov.cn/livelihood/tzgg/yl/content/post_3937147.html)

### Inferences
- Notices almost always report 100% compliance and carry no reuse licence. Even a scraped dataset would be legally and editorially weak.

### Gaps
- Provincial open-data portals (e.g. 上海市公共数据开放平台, 开放广东) were not searched for structured tap-water datasets. Some cities may have CSVs.

## Cross-cutting notes for the report writer

### Takeaway
Priority for a Water Atlas build: **Taiwan first** (sample-level, open licence, township geography, monthly; near drop-in for the France-style pipeline), then **South Korea** (plant-level monthly API with lead, city geography; register for a key). Then **New Zealand** (annual supply-level compliance; needs a compliance-based bottom-line definition like the US one). **SA Water** works as an Australian state-level pilot. Everything else in the region is aggregate-only, PDF-only or closed.

### Cited Findings
- Taiwan licence: Open Government Data License, version 1.0 — [data.gov.tw/dataset/139648](https://data.gov.tw/dataset/139648)
- Korea terms: "이용허락범위 제한 없음", free, auto-approved API key — [data.go.kr/data/15090339](https://www.data.go.kr/data/15090339/openapi.do)
- NZ licence: Creative Commons Attribution 3.0 New Zealand (DWRR 2024) — [catalogue.data.govt.nz](https://catalogue.data.govt.nz/dataset/drinking-water-regulation-report-2024)
- SA Water licence: CC BY 4.0 (state portal URL) — [data.sa.gov.au](https://data.sa.gov.au/data/api/3/action/package_show?id=water-quality)

### Inferences
- Lead: Taiwan (PB per sample) and Korea (PB per plant-month) have it, but at plant or network points, not first-draw at homes. PFAS: only WA Water Corporation (PDF) and Japanese utility pages had per-supply PFAS. None of the strong candidates has PFAS in machine-readable form.

### Gaps
- Several hosts blocked automated fetches (data.govt.nz, pub.gov.sg, waternow.go.kr timed out), so some details rest on search-engine snapshots dated 2025–2026.

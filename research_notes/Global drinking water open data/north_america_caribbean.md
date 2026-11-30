# Open drinking-water quality data: Canada, Mexico and the Caribbean (as of 27 Nov 2026)

How this was checked: catalogue entries were read straight from the CKAN APIs (open.canada.ca, data.ontario.ca, open.alberta.ca, catalogue.data.gov.bc.ca, donneesquebec.ca, datos.gob.mx, datos.gob.do) and Socrata APIs (data.novascotia.ca), not from search snippets. The Ontario 2024-25 zip was downloaded and opened. "Confirmed" means I fetched the URL or file myself. "Inferred" means it comes from a search snippet or my own reasoning.

Rating scale (fit with Water Atlas's non-US model: per-supply act / watch / ok / no recent tests, based on failed tests against the legal limit):
- **Strong**: could be built now.
- **Partial**: has some of the needed features.
- **Weak/No**: not usable for this.

## Canada: federal level and each province and territory

### Takeaway
There is no national per-system drinking-water dataset in Canada. Federal data stops at guidelines, aggregate indicators and HTML lists of First Nations advisories. **Ontario is the only Strong candidate.** It publishes yearly bulk files with every test result for every regulated system (about 658k results, 8,387 systems in 2024-25), each with the limit and an exceedance Y/N flag. Lead is included and PFAS is not. The licence is the Open Government Licence – Ontario. Nova Scotia and Manitoba have open machine-readable **boil-water advisory** data, which supports an advisory layer only. Saskatchewan, New Brunswick, BC (Island Health) and Alberta have per-system results only in web lookup apps, with no bulk download and no stated open licence. That makes them Partial at best and only by scraping.

### Cited Findings

**Federal (Health Canada / ECCC / ISC / StatCan): Weak for per-supply data**
- Health Canada's open.canada.ca entries are HTML guideline pages ("Guidelines for Canadian Drinking Water Quality – Summary Table", Water Talk fact sheets), licensed under Open Government Licence – Canada. They contain no system-level results. — [open.canada.ca API search "drinking water quality"](https://open.canada.ca/data/api/3/action/package_search?q=drinking%20water%20quality&rows=15)
- ECCC's "Boil water advisories" indicator (Open Government Licence – Canada, modified 2025-02-26) offers national aggregate CSVs such as "Causes of boil water advisories, Canada". Nothing is per system. — [open.canada.ca dataset eeaf1efa…](https://open.canada.ca/data/en/dataset/eeaf1efa-d124-4ddc-b1fc-66ae8fd52482); [CSV](https://www.canada.ca/content/dam/eccc/documents/csv/cesindicators/boil-water-advisories/2025/1-causes-boil-water-advisories.csv)
- Statistics Canada tables 34-10-0204 to 34-10-0209 count advisories by type of owner and by population size. They are aggregate (CSV/SDMX) under OGL–Canada. — [open.canada.ca search](https://open.canada.ca/data/api/3/action/package_search?q=drinking%20water%20advisories&rows=15)
- First Nations: ECCC's only open CSV on long-term advisories is "Progress on the 78 long-term drinking water advisories… as of April 2016" (1.1 kB, last modified 2019). — [open.canada.ca dataset 57b86ac5…](https://open.canada.ca/data/en/dataset/57b86ac5-e127-41bc-94b8-14b2d89aed0b)
- ISC publishes HTML pages for active long-term advisories, short-term advisories (active and recently lifted) and a map of long-term advisories. Each entry gives community, advisory type and system name (e.g. "Neskantaga Public Water System – Boil water advisory"). The hub page was modified 2026-10-05. — [ISC hub](https://www.sac-isc.gc.ca/eng/1753726778326/1753726886986); [active LTDWA list](https://www.sac-isc.gc.ca/eng/1614387410146/1614387435325)
- The only ISC organisation dataset on open.canada.ca matching "water" is "Indigenous Community Infrastructure" (GPKG/WMS, OGL–Canada, modified 2026-03-24). It is an infrastructure inventory, not quality data. — [open.canada.ca search org:isc-sac](https://open.canada.ca/data/api/3/action/package_search?q=organization:isc-sac%20water&rows=10)
- Secondary sources put the totals at 38 long-term advisories in 36 First Nations communities as of a Sept 2026 update. — [Indigenous Watchdog](https://www.indigenouswatchdog.org/subcategory/drinking-water-advisories/) (secondary source; not checked against ISC)
- BC's First Nations Health Authority publishes a monthly PDF summary: as of 30 Sep 2026, 12 water quality advisories, 13 boil water advisories and 9 do-not-consume advisories (34 in total). — [FNHA PDF](https://fnha.ca/wp-content/uploads/Drinking-Water-Advisory-Monthly-Summary.pdf)

**Ontario: STRONG (confirmed by downloading and parsing the 2024-25 file)**
- Dataset "Drinking Water Quality and Enforcement", published by the Ministry of the Environment, Conservation and Parks under the **Open Government Licence – Ontario**, updated yearly, last modified 2026-08-12. It has one ZIP per fiscal year from 2014-15 to **2024-25**, in English and French. — [data.ontario.ca package_show](https://data.ontario.ca/api/3/action/package_show?id=drinking-water-quality-and-enforcement); [dataset page](https://data.ontario.ca/dataset/drinking-water-quality-and-enforcement); [2024-25 ZIP](https://files.ontario.ca/moe_mapping/downloads/2Water/DWMD/DW_2024-25-EN.zip)
- The metadata PDF says the dataset covers "drinking water quality test results, adverse water quality incidents (AWQIs), activities to support reduced lead in drinking water, enforcement activities related to inspections, orders and convictions, and system operator certification", and is "Shared under the Open Government Licence". — [metadata PDF](https://files.ontario.ca/moe_mapping/downloads/metadata/opendata/Drinking_Water_Quality_and_Enforcement_metadata_EN.pdf)
- What the 2024-25 ZIP contains (43.7 MB; I opened it): 15 XLSX files.
  - `Test Results 2024-25 EN.xlsx` has 658,043 rows covering 8,387 systems, with sample dates 2024-04-01 to 2025-03-31. Columns: DWS #, DWS Name, Owner Legal Name, Regulation (O. Reg 170/03 or 243/07), DWS Category, PHU (public health unit) Legal Name, Sample Date, Sample Type Name, Sample Location, Parameter Name, Result, Result Units, **Parameter Limit**, **Exceedance (Y/N)**, Parameter Group, DWIS Result Record Id, Qualifier. 1,642 rows are flagged Y. There are 76 parameters, including E. coli and total coliform (about 262k each), lead (31,480 results, of which 21,685 are school and child-care plumbing samples under Reg 243/07), nitrate, THMs, HAAs, arsenic and uranium. **No PFAS parameter appears.** By category, municipal residential systems (LMRS) account for 514,729 rows; other categories are small and non-municipal systems, schools and child-care centres. — [2024-25 ZIP](https://files.ontario.ca/moe_mapping/downloads/2Water/DWMD/DW_2024-25-EN.zip)
  - `AWQI Data 2024-25 EN.xlsx` has 2,882 adverse-incident rows. It adds **Municipality Name**, notification number, incident and resolution dates, and parameter.
  - Other files: `DWS Inspections` (with Final Inspection Rating and number of deficiencies), `DWS Orders`, `Convictions`, `LeadControlStrategy` (by municipality: corrosion control or lead service line replacement status), `MRS Inspection Rating`, and `Test Results Summary` (e.g. municipal residential systems: 228,641 E. coli tests, 53 adverse results, 33 systems with an adverse result, 99.98% meeting standards).
- Ontario also publishes the Drinking Water Surveillance Program, a ministry monitoring programme at selected plants, as sample-level ZIPs in 5-year bundles from 1998 onward. The last bundle I saw was 2018–2022. Same licence (OGL–Ontario), modified 2026-08-14. — [data.ontario.ca search](https://data.ontario.ca/api/3/action/package_search?q=drinking%20water&rows=15)
- The provincial advisory system DWARS (Ministry of Health) is listed in the catalogue only as an inventory entry, marked "Licence Not Specified" with no resources. — same search.

**Quebec: PARTIAL (advisories only, as HTML)**
- The ministry (MELCCFP) lists current boil-water and do-not-consume advisories issued under the Règlement sur la qualité de l'eau potable. The list is HTML by administrative region and gives municipality, installation name, **installation number** (e.g. X2003033) and start date. It covers municipal and non-municipal systems. — [liste_avis.asp](https://www.environnement.gouv.qc.ca/eau/potable/avisebullition/liste_avis.asp?tag=1)
- Données Québec has a standard GeoJSON schema for boil-water notices (fields MUNICIPALITE, AVIS_NO, DEBUT_DATE, FIN_DATE, TYPE, status, and so on). Only some cities publish to it (e.g. Repentigny). There is no provincial file. — [schema avis_ebullition_v1](https://www.donneesquebec.ca/normalisation-des-donnees/avis_ebullition_v1/)
- Searching Données Québec for "eau potable" returns 17 datasets, all CC-BY 4.0: pipes, water-saving strategy, protection areas, groundwater network, and a list of accredited labs. **None contains drinking-water test results.** — [donneesquebec API search](https://www.donneesquebec.ca/recherche/api/3/action/package_search?q=eau%20potable&rows=15)

**British Columbia: WEAK/PARTIAL**
- The BC Data Catalogue has drinking-water *source* layers (protection zones, source areas, intakes and wellheads) under the Open Government Licence – British Columbia, but no quality results. — [catalogue search](https://catalogue.data.gov.bc.ca/api/3/action/package_search?q=drinking%20water&rows=12)
- Notices are split across the five health authorities. The province links to each authority's current notices. — [gov.bc.ca notices](https://www2.gov.bc.ca/gov/content/environment/air-land-water/water/drinking-water/drinking-water-quality/notices-boil-water-advisories)
- Island Health publishes per-system bacteriological sample history on the HealthSpace / myhealthdepartment portal, searchable by city and system (HTML). Interior Health has a map of advisories. — [Island Health results](https://inspections.myhealthdepartment.com/island-health/program-drinking-water-sample); [Interior Health](https://drinkingwaterforeveryone.ca/)

**Alberta: WEAK/PARTIAL**
- The "Regulated Drinking Water" web app from Environment and Protected Areas shows information per facility through a community finder and an alphabetical list of municipal systems. The site says the data is "30 to 60 days previous, and older". I found no bulk download. — [regulateddwq](https://environment.alberta.ca/apps/regulateddwq/)
- On open.alberta.ca (Open Government Licence – Alberta), drinking-water data covers only **private domestic wells**: "Domestic Well Water Quality in Alberta – Routine Chemistry / Trace Elements", XLSX files in 3-year bundles up to 2019–2021, modified 2026-10-08. These are not public supplies. — [open.alberta.ca search](https://open.alberta.ca/api/3/action/package_search?q=drinking%20water&rows=15)

**Saskatchewan: PARTIAL (lookup app with sample-level history, no bulk)**
- The Water Security Agency's "Drinking Water Quality Search" covers every waterworks (hundreds, listed by name) and offers Contact, Inspections, **Sample Tests** and Quarterly Bacti Report views. Pages give sample date and value per parameter, back to 2004 (e.g. Assiniboia sulphate, 24 Feb 2004). Pages are HTML with URL patterns like `/DrinkingWater/Samples/SearchResults/2022?parameterIds=…`. I found no CSV export or licence statement. — [waterquality.saskatchewan.ca](https://waterquality.saskatchewan.ca/DrinkingWater); [example results page](https://waterquality.saskatchewan.ca/DrinkingWater/Samples/SearchResults/2022?parameterIds=10465)
- The yearly "State of Drinking Water Quality" report is a PDF (2025-26 edition). — [WSA PDF](https://wsask.ca/wp-content/uploads/2026/07/2025-26-Drinking-Water-Report-FINAL-for-website.pdf)

**Manitoba: PARTIAL (current advisories via API)**
- The ArcGIS feature service "Current_BWAPWS" lists current boil-water advisories for public water systems. Fields: Lat, Long, System_Name, Issue_Date, Population_Range, Regional_Health_Authority, Timeframe_to_Resolve (e.g. "Long-term"), Advisory_Category, Operating_Period. Licence: **Manitoba Open Data Licence**. It holds current advisories only; I found no history or test results. — [FeatureServer](https://services.arcgis.com/mMUesHYPkXjaFGfS/arcgis/rest/services/Current_BWAPWS/FeatureServer); [query example](https://services.arcgis.com/mMUesHYPkXjaFGfS/arcgis/rest/services/Current_BWAPWS/FeatureServer/0/query?where=1%3D1&outFields=*&resultRecordCount=2&f=json); [geoportal search](https://geoportal.gov.mb.ca/api/search/v1/collections/all/items?q=drinking%20water&limit=10)

**Nova Scotia: PARTIAL (advisory history)**
- The "Boil Water Advisories" dataset (Socrata ID 7t68-9xmm, **Nova Scotia Open Government Licence**, updated 2026-06-16) has 2,649 records, with issue dates from 2008-06-27 to 2026-06-26. Fields: site_name, county, dates issued and removed, facility_type (Registered / Municipal), duration in days, and reason (e.g. "E. Coli Present", "Lack of Disinfection"). It has a SODA API. There are no supplier IDs or coordinates, so places can only be matched by county. — [data.novascotia.ca/d/7t68-9xmm](https://data.novascotia.ca/d/7t68-9xmm); [API sample](https://data.novascotia.ca/resource/7t68-9xmm.json?$limit=3)

**New Brunswick: PARTIAL (new sample-level portal, scrape only)**
- The "New Brunswick Drinking Water Quality Data Portal" (Clean Water Act data) lists about 49 municipal water systems, from Bathurst to Woodstock, and more than 100 analytes, including lead, arsenic, uranium, HAA5 and THMs. It offers sample search and charts. It is an HTML app, and the page source shows no CSV export link and no licence statement. — [portal](https://www.elgegl.gnb.ca/EnvPublicData-DonneesEnvPublique/Dwrnb/en-CA); [sample search example](https://www.elgegl.gnb.ca/EnvPublicData-DonneesEnvPublique/Dwrnb/en-CA/Sample?SiteId=2103)
- A GNB social-media post announced "Updated Drinking Water Quality Guidelines and a new public data portal". — [GovNB Facebook](https://www.facebook.com/GovNB/posts/updated-drinking-water-quality-guidelines-and-a-new-public-data-portal-are-now-a/1305815314914081/)

**Newfoundland and Labrador: PARTIAL (chemistry per community, but in PDFs)**
- ECCC-NL publishes seasonal chemistry for public water supplies as **PDF tables per community**: source and tap water; ions, metals and additional parameters; THM and HAA summaries. The latest is Winter 2026. Historical data is in the Water Resources Portal. — [Drinking Water Quality Data page](https://www.gov.nl.ca/eccc/waterres/drinkingwater/chemical/); [Tap metals Winter 2026 PDF](https://www.gov.nl.ca/eccc/files/Tap_Metals_Winter2026_updated.pdf); [Water Resources Portal](https://maps.gov.nl.ca/water/)
- Bacteriological results go to municipal councils. — [NL HCS](https://www.gov.nl.ca/hcs/publichealth/envhealth/drinkingwater/)

**Prince Edward Island, Yukon, Nunavut: WEAK/NO (nothing found)**
- PEI: I found only surface-water monitoring data, through the provincial portal and DataStream. — [PEI surface water](https://www.princeedwardisland.ca/en/service/view-surface-water-quality)
- Yukon's open data portal blocked API access (Cloudflare 403). The only Yukon item I found was a news release on testing in schools: 32 schools or programmes tested in 2024. — [Yukon news](https://yukon.ca/en/news/government-yukon-provides-update-about-drinking-water-testing-public-schools)

**Northwest Territories: WEAK**
- Health and Social Services has an HTML page with community results from extra testing after the 2023 wildfire season, including PFAS. The GNWT page says "Water quality data for 2018-2025 can be found here", but I did not check that data's format. — [HSS page](https://www.hss.gov.nt.ca/en/services/drinking-water-quality/community-drinking-water-results-additional-drinking-water-testing); [GNWT drinking water](https://gnwt.ca/environment-and-energy/land-water-and-air/drinking-water-nwt)

### Inferences
- Ontario fits the existing non-US model (France and Ireland) almost exactly. The exceedance flag gives "act/watch" directly, DWS # is a stable supplier ID, history runs back to 2014-15, and the licence is OGL–Ontario (attribution). Lead is well covered. The main build costs are:
  1. **Geography.** The test results have no municipality or coordinates. The AWQI file adds Municipality Name, and PHU names give a coarse fallback. Matching systems to municipalities (or to service-area polygons, which I did not find) is a separate task.
  2. **Format.** The files are XLSX of about 50 MB per year, released once a year, roughly 8 months after the fiscal year ends (2024-25 was released in Nov 2025).
  3. **Splitting categories.** Results for schools and child-care centres (Reg 243/07 plumbing lead) should be kept apart from the community supply.
- A Canada page would realistically be **"Ontario (full) + advisory layers"**: NS history, Manitoba current advisories, Quebec current advisories as HTML, and ISC First Nations long-term advisories as HTML. That sits awkwardly with the per-country model. Ontario could stand alone as a sub-national page, the way India is handled per district.
- Saskatchewan and New Brunswick have the right content (sample-level results per waterworks), but would need scraping with unclear reuse terms. Asking each agency for a bulk export or licence would be the route.

### Gaps
- I did not find whether Ontario publishes system locations or service areas (e.g. a DWS-to-municipality crosswalk with coordinates) as open data.
- The Ontario DWSP resource list may go past 2018–2022; I only saw the first six resources.
- I found no PFAS monitoring data for public supplies in any province's open data. I did not check Health Canada's current PFAS objective, or whether any province has started routine PFAS monitoring under it.
- Licence terms for the Saskatchewan WSA portal, New Brunswick portal, Island Health portal and Alberta regulateddwq app were not found on their pages.
- I did not check whether ISC's long-term advisory map reads a JSON/CSV feed that could be reused; the page source showed only bare ".csv" strings.
- PEI, Yukon and Nunavut drinking-water results: no sources found.

## Mexico

### Takeaway
**Weak/No for a per-supply site.** The only national drinking-water dataset is COFEPRIS's "Vigilancia de la calidad microbiológica del agua para uso y consumo humano" on datos.gob.mx (CC BY 4.0). Its single listed resource is `calidad_agua_2019.csv`, which I could not download (Akamai returned 403). Judging by the programme description, it measures **free residual chlorine** coverage, aggregated, not per supplier. CONAGUA's monitoring data is about surface and groundwater, not tap water. Mexico City's water utility (SACMEX) has a water-quality reporting site that may have open data, but I could not verify it.

### Cited Findings
- Dataset `vigilancia_microbiologica_agua_consumo_humano`, published by COFEPRIS under **Creative Commons Attribution 4.0** and modified 2026-11-20. Its only resource is `calidad_agua_2019.csv`. The notes say the programme (formalised in 2003 as "Agua de Calidad Bacteriológica") checks disinfection in formal supply systems. It was renamed in 2023 after NOM-127-SSA1-2021, which requires free residual chlorine between 0.2 and 1.5 mg/L. — [datos.gob.mx package_show](https://www.datos.gob.mx/api/3/action/package_show?id=vigilancia_microbiologica_agua_consumo_humano)
- The CSV at repodatos.atdt.gob.mx returned HTTP 403 "Access Denied" (Akamai) both to a default client and to a browser user-agent from this host. I could not check its contents. — [CSV URL](https://repodatos.atdt.gob.mx/api_update/cofepris/vigilancia_microbiologica_agua_consumo_humano/calidad_agua_2019.csv)
- A datos.gob.mx search for "calidad agua" returned only 8 datasets. Besides the COFEPRIS one, CONAGUA's is "Aguas subterráneas" (aquifer boundaries and availability, CC BY 4.0). — [datos.gob.mx search](https://www.datos.gob.mx/api/3/action/package_search?q=calidad%20agua&rows=15)
- CONAGUA's "Indicadores de calidad del agua" are tools of its Gerencia de Calidad del Agua for water bodies. — [gob.mx/conagua](https://www.gob.mx/conagua/articulos/indicadores-de-calidad-del-agua)
- SACMEX (Mexico City) runs a "Calidad del Agua" reporting site; a search snippet mentions "Datos abiertos". The page returned only a JavaScript shell when fetched. — [sca.sacmex.cdmx.gob.mx](https://sca.sacmex.cdmx.gob.mx:8447/)
- datos.cdmx.gob.mx has "Reportes de agua", a daily table of citizen complaints about leaks, no water and poor quality. These are complaints, not test results. — [datos.cdmx.gob.mx](https://datos.cdmx.gob.mx/dataset/reportes-de-agua)

### Inferences
- Even if the COFEPRIS CSV loads from another network, it is most likely state- or municipality-level chlorine-compliance percentages for one year (2019). That gives no supplier unit, no contaminant results against NOM-127 limits, and nothing on lead or PFAS.
- Mexico's supply is run by more than 2,000 municipal operators (organismos operadores), and none publishes centrally. A per-city build (e.g. SACMEX) would be a one-off. (Inference: I did not verify the operator count.)

### Gaps
- Contents and columns of the COFEPRIS CSV: blocked (403).
- Whether SACMEX publishes downloadable results per colonia: not verified.
- State COEPRIS chlorine surveillance data (e.g. Michoacán, Tlaxcala) has programme pages only; I found no data files.

## Caribbean (Jamaica, Trinidad & Tobago, Dominican Republic, Barbados, Bahamas, Cuba)

### Takeaway
**The Dominican Republic is the only country with open data, and it is Weak/Partial.** datos.gob.do (licence ODbL) has monthly aggregates from water utilities: INAPA's average residual chlorine by province and weekly national potability coverage, and CORAASAN's (Santiago) monthly results per treatment plant (number of samples, potability index %, residual chlorine). These are aggregates, not results against limits per supply zone. For Jamaica, Trinidad & Tobago, Barbados, the Bahamas and Cuba I found **no** open drinking-water quality data, only utility press statements.

### Cited Findings
- **Dominican Republic, INAPA**, "Promedio de Cloro Residual, 2017-2026". Licence **Open Data Commons Open Database License (ODbL)**, modified 2026-07-15, in CSV/XLSX/ODS. Columns: `Provincias;Promedio;Mes;Año`, i.e. monthly average residual chlorine by province. — [datos.gob.do search](https://datos.gob.do/api/3/action/package_search?q=cloro%20residual&rows=10); [CSV](https://inapa.gob.do/wp-content/uploads/2024/07/cloro-residual-2017-2025-1-1-1-1-1-1-1-1-1-1-1-1-1-1-1-1-1-1-1-1-1-1-1.csv)
- **Dominican Republic, INAPA**, "Cobertura de Potabilidad del Agua, 2017-2026" (ODbL). It gives the weekly national share of samples negative for coliforms (`Semana;Cobertura de Potabilidad General (%);Semestre;Año`; e.g. week 1 of 2017 was 73.78%). — [CSV](https://inapa.gob.do/wp-content/uploads/2024/07/Cobertura-de-Potabilidad-INAPA-2017-2025-2-1-1-1-1-1-1-1.csv); [datos.gob.do search](https://datos.gob.do/api/3/action/package_search?q=calidad%20agua&rows=10)
- **Dominican Republic, CORAASAN (Santiago)**, "Datos Laboratorio de Agua Potable, 2018-2026" (ODbL, modified 2026-11-17). Columns: `ANO, MES, PAIS, PROVINCIA, PLANTA, CANT. MUESTRA, INDICE_POTABILIDAD_(%), CLORO_RESIDUAL_(Mg/l)`, monthly by treatment plant (e.g. La Noriega II, Jan 2018: 22 samples, 83.6%, 0.90 mg/L). — [CSV](https://coraasan.gob.do/wp-content/uploads/2026/05/Datos-Laboratorio-Agua-Potable-CORAASAN-2018-2026-5.csv)
- Other datos.gob.do water datasets are not tap-water quality: ANAMAR coastal and beach water quality, INDRHI statistics on lab service requests, and CORAAPLATA chemical consumption and water production. — [datos.gob.do search](https://datos.gob.do/api/3/action/package_search?q=calidad%20agua&rows=10)
- **Trinidad & Tobago, Jamaica, Barbados**: searches turned up only utility social-media statements, e.g. WASA's "Water Quality in Maracas Valley Safe – Meets WHO Standards" and Jamaica's NWC saying its water is "compliant with WHO standards". I found no datasets. — [WASA Facebook](https://www.facebook.com/WASATrinidadTobago/posts/customer-notice-wasa-water-quality-in-maracas-valley-safe-meets-who-standards/927670639390929/); [NWC Facebook](https://www.facebook.com/NWCjam/posts/factfriday-multiple-projects-to-improve-the-quality-and-reliability-of-potable-w/1052517030250605/)
- Humanitarian Data Exchange (HDX) hosts "WHO data for Jamaica / Bahamas", which is WHO Global Health Observatory national indicators such as JMP service levels, not per-supply results. The pages were behind a bot check when fetched. — [HDX Jamaica](https://data.humdata.org/dataset/who-data-for-jamaica/resource/eca59b2b-37d0-4e60-a783-461b53ff9577)

### Inferences
- The CORAASAN plant-level potability index could support a coarse "watch" signal for one city (Santiago), but there are no legal-limit results, no lead and no PFAS. Not enough for a country page.
- For Bahamas, Barbados, Cuba, Jamaica and T&T, national JMP indicators (WHO/UNICEF) are the only realistic quantitative source. They are country-level and outside the per-supply model.

### Gaps
- Cuba (INRH / MINSAP): I found no public drinking-water quality data. The search returned nothing relevant.
- Bahamas (Water & Sewerage Corporation) and Barbados Water Authority: I found no published quality reports or datasets, only a Barbados GIS video post.
- Jamaica Ministry of Health surveillance reports: I found nothing published.

## Summary table

| Jurisdiction | Publisher / source | Contents | Unit | Geography | History | Cadence | Format | Licence | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Canada, federal | Health Canada / ECCC / StatCan / ISC | Guidelines; aggregate advisory indicators; First Nations advisory lists | National aggregates; FN system names (HTML) | Community name | ECCC CSV 2016; ISC current | ad hoc | HTML, small CSV | OGL–Canada | **Weak** |
| Ontario | MECP, data.ontario.ca | **Every test result with limit and exceedance flag**; AWQIs; inspections; orders; lead strategy | System (DWS #) | Owner, PHU; municipality in AWQI file; no coordinates | FY2014-15 to 2024-25 (DWSP from 1998) | Yearly | XLSX in ZIP | **Open Government Licence – Ontario** | **Strong** (lead yes, PFAS no) |
| Quebec | MELCCFP | Current boil and do-not-consume advisories | Installation (number) | Municipality, region | Current only | Live | HTML | not stated | **Partial** (advisories) |
| British Columbia | 5 health authorities; Island Health portal | Notices; bacteriological sample history | System | City | varies | Live | HTML | not stated | **Weak** |
| Alberta | EPA "Regulated Drinking Water" app | Per-facility info, 30–60 days behind | Facility | Community | — | — | HTML | not stated | **Weak** |
| Saskatchewan | Water Security Agency | Sample tests, inspections, quarterly bacteria report | Waterworks | Name | 2004– | Ongoing | HTML lookup | not stated | **Partial** (scrape) |
| Manitoba | Office of Drinking Water (ArcGIS) | Current boil-water advisories | Public water system | Lat/long | Current only | Live | ArcGIS REST/JSON | Manitoba Open Data Licence | **Partial** (advisories) |
| Nova Scotia | NSECC, data.novascotia.ca | Boil-water advisory history with reason | Site | County | 2008–2026 (2,649) | Periodic | Socrata API/CSV | Nova Scotia Open Government Licence | **Partial** (advisories) |
| New Brunswick | GNB Clean Water Act portal | Sample results, about 100+ analytes incl. lead | Municipal system (about 49) | System name | ? | ? | HTML app | not stated | **Partial** (scrape) |
| Newfoundland & Labrador | ECCC-NL | Seasonal source and tap chemistry, THM/HAA | Community supply | Community | Multi-year (portal) | Seasonal | PDF + map portal | not stated | **Partial/Weak** |
| PEI / Yukon / Nunavut | — | nothing found | — | — | — | — | — | — | **No** |
| NWT | GNWT HSS | Post-wildfire community results (incl. PFAS) | Community | Community | 2023–24 | One-off | HTML | not stated | **Weak** |
| Mexico | COFEPRIS (datos.gob.mx) | Residual-chlorine surveillance (2019 CSV, blocked) | probably state/municipal aggregate | ? | 2019 | — | CSV | CC BY 4.0 | **Weak** |
| Dominican Republic | INAPA, CORAASAN (datos.gob.do) | Monthly chlorine by province; potability % by plant | Province / plant | Province | 2017/2018–2026 | Monthly | CSV/XLSX/ODS | ODbL | **Weak/Partial** |
| Jamaica, T&T, Barbados, Bahamas, Cuba | — | nothing found | — | — | — | — | — | — | **No** |

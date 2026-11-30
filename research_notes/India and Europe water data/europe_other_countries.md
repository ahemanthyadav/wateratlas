# National open drinking-water-quality data: Italy, Portugal, Denmark, Sweden, Finland, Norway, Austria, Switzerland, Poland, Czechia (as of Nov 2026)

Scope note: researched 2026-11-26. "Confirmed" = I fetched the URL or the primary page/metadata during this session. "Inferred" = reasoning from the cited material, not directly verified. Several search hits were third-party aggregator sites (husradarn.se, tarifasdeagua.pt, riverdata.org, datakilde.no, peilar.no, 123acqua.com). They are cited only as secondary signals and should not be treated as authoritative.

Summary verdicts (for a Water Atlas-style site: per-supplier report, violations/exceedances, lead and PFAS, zone lookup, open licence):

| Country | Verdict | One line |
|---|---|---|
| Denmark | **Strong** | GEUS Jupiter: national, sample-level drinking-water analyses per waterworks with limit-status flags, PFAS included, coordinates, daily-updated WFS/GeoJSON plus bulk DB, CC BY 4.0 (HVD). No address→zone lookup and big-city networks are blended. |
| Norway | **Strong-to-partial** | Mattilsynet open CSVs: register of every supply system (≥50 people), annual analysis summaries per system (samples required/taken/over limit, median and max), NLOD licence. No zone polygons, ~half of systems have no municipality code, and the download URLs returned 404 to me on 2026-11-26. |
| Portugal | **Partial** | ERSAR publishes the annual "água segura" (% analyses done × % compliant) per municipality (concelho) and operator, plus RASARP indicators. The open CSV on dados.gov.pt (CC BY 4.0) that I checked covers waste only. No national sample-level open data found. |
| Finland | **Partial** | Vati authority results are shown per supply zone on vesi.fi with address search, but the zone polygons are legally confidential and I found no bulk open download of the results. |
| Czechia | **Weak** | IS PiVo holds every compliance result (1.48 M values/yr, 22 PFAS) by supply zone, but it is non-public. Only the annual SZÚ PDF report and FOI extracts are available. |
| Italy | **Weak now, watch AnTeA** | No national open dataset yet. ISS's AnTeA platform (D.Lgs 18/2023) has a sample-level JSON schema with ARERA operator IDs and supply-zone (wsz) codes, but public access is not live. There are regional islands: Lombardy open data, and ARPAV Veneto PFAS (CC BY 4.0, mostly environmental waters). |
| Sweden | **Weak** | No national open drinking-water results. Livsmedelsverket collects only aggregated Excel data for EU reporting. A national portal was proposed, with data collection possibly starting in 2027. SGU's open data covers groundwater and raw water, not tap water. |
| Switzerland | **Weak nationally / strong locally** | trinkwasser.ch (SVGW) is voluntary, searchable by postcode, and has no bulk data. Canton Zürich publishes sample-level data by municipality and distribution zone on opendata.swiss. |
| Austria | **Weak** | The national Trinkwasserbericht is an aggregate PDF. trinkwasserinfo.at (AGES/ÖVGW) is a voluntary, postcode-searchable database with no stated open licence or API. |
| Poland | **Weak** | Sanitary inspectorate (PSSE/WSSE) "ocena obszarowa" PDFs per county/municipality per year. There is no national machine-readable dataset. |

---

## Denmark — GEUS Jupiter (strongest candidate)

### Takeaway
Denmark has the only fully open, national, sample-level, georeferenced drinking-water database in this group. It covers every waterworks (vandforsyningsanlæg), is updated daily, and is CC BY 4.0. It could drive per-waterworks reports with measured levels versus limits and a PFAS card. Its gaps for our features are address→zone lookup (GEUS itself says big-city water is blended from many works), lead at the tap, and a formal "violation" record separate from the limit-status flags.

### Cited Findings
- Jupiter is GEUS's national database for groundwater, drinking-water, raw-material, environmental and geotechnical data. It is "offentligt tilgængelig" (publicly available) and part of Danmarks Miljøportal. It holds >418,000 boreholes and >35,000 abstraction plants (waterworks, irrigation etc.), including "drikkevandskemiske prøver og analyser" — [GEUS Jupiter](https://www.geus.dk/produkter-ydelser-og-faciliteter/data-og-kort/national-boringsdatabase-jupiter)
- Bulk download: the PCJupiterXL format contains "grund- og drikkevandskemi". It is available as Access, Firebird, MS SQL Server or Oracle, and the Access formats are too small for all of Denmark — [GEUS PCJupiterXL](https://www.geus.dk/produkter-ydelser-og-faciliteter/data-og-kort/national-boringsdatabase-jupiter/adgang-til-data/data-gennem-pcjupiter-og-pcjupiterxl-format)
- GEUS Dataverse holds half-yearly PostgreSQL extracts. The latest zip listed is 3.0 GB (Feb 2024) and the .backup is 14 GB. The database is described as "opdateres dagligt". **Licence on Dataverse: "Custom Dataset Terms"** (not CC) — [GEUS Dataverse](https://dataverse.geus.dk/dataset.xhtml?persistentId=doi%3A10.22008%2FFK2%2F8YYXXN)
- The INSPIRE/High-Value-Dataset record "Analysis of Danish groundwater and drinking water (HVD / INSPIRE)" was published 2026-07-30. Its constraints read: "Other constraints: **CC BY 4.0**". Formats are GeoJSON, WFS, WMS and SHP, in EPSG:25832, with a bulk link to `https://data.geus.dk/JupiterWWW/downloadpcjupiter.jsp?xl=1` (confirmed by fetch) — [GEUS metadata](https://metadata.geus.dk/geonetwork/srv/api/records/eb3e268c-de8f-4b94-ab7e-5d1f915c3dbb)
- The GEUS WFS (`https://data.geus.dk/geusmap/ows/25832.jsp`) has 25 layers. Relevant ones (confirmed via GetCapabilities): `jupiter_anlaeg_ws` (Danish plants), `jupiter_anlaegsanalyser` (plant analyses per substance), `jupiter_grp_anlaegsanalyser` (plant analyses per substance group), `jupiter_bor_vandfors_almen_ws` (public-supply wells), `jupiter_bor_anl_koblet` (well–plant link) and `danske_vandforsyningsomraader_gruk` — [GEUS WFS capabilities](https://data.geus.dk/geusmap/ows/25832.jsp?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetCapabilities)
- A sample `jupiter_anlaegsanalyser` GeoJSON record (confirmed) has: plant ID and name ("2065 - Værket ved Søndersø"), plant type ("V01 - Offentlige fælles vandforsyningsanlæg"), municipality, UTM coordinates, substance ("5 - Konduktivitet"), value and unit, latest sample date (2026-02-18), peak sample date, **status vs. limit ("Aktuelt fund under kravværdi")**, a time-series URL, and extract date 2026-11-27, which suggests a daily refresh — [GEUS WFS GetFeature](https://data.geus.dk/geusmap/ows/25832.jsp?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&COUNT=1&OUTPUTFORMAT=geojson&TYPENAME=jupiter_anlaegsanalyser)
- In the groundwater layer, status values include "Aktuelt over grv." (currently over limit). In the substance-group layer: "Intet nu og intet tidligere" (none now, none earlier) — [GEUS WFS](https://data.geus.dk/geusmap/ows/25832.jsp?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&COUNT=1&OUTPUTFORMAT=geojson&TYPENAME=jupiter_grp_anlaegsanalyser)
- PFAS: a GEUS presentation shows a map of "alle boringer med fund af PFAS i drikkevandet i Kbh." using `jupiter_grp_anlaegsanalyser` filtered on substance group 110. It also cites a data FAQ, "Hvornår har almene forsyninger senest testet for PFAS?" (when did public supplies last test for PFAS?) — [GEUS/ATV 2023 slides](https://www.atv-jord-grundvand.dk/wp-content/uploads/2023/06/Moede-04-23-Bjarni-Pjetursson-GEUS-data-og-tjenester.pdf)
- REST access: "Jupiter-datamodellen online (data.geus.dk/tabellerkoder) – De frie data kan ses online og som REST-service", with PostgREST-style filters (e.g. `tablename=DRWPLANT&municipalityno2007=eq.580`). An "SQL Gateway" is login-only and was used only by MST (2023) — [GEUS/ATV slides](https://www.atv-jord-grundvand.dk/wp-content/uploads/2023/06/Moede-04-23-Bjarni-Pjetursson-GEUS-data-og-tjenester.pdf); the tabellerkoder page exists, with filter operators eq/gt/lt/like (confirmed) — [GEUS tabellerkoder](https://data.geus.dk/tabellerkoder/tabeller.html)
- Consumer lookup is by municipality, then a list of plants. GEUS states: "I større byer er det ikke muligt at finde frem til et bestemt vandværk, da borgerne får vand fra mange forskellige vandværker der blandes sammen i ledningsnettet" (in larger cities you cannot pin down one waterworks, because water from many works is mixed in the network) — [GEUS Tjek din vandkvalitet](https://www.geus.dk/produkter-ydelser-og-faciliteter/data-og-kort/national-boringsdatabase-jupiter/tjek-din-vandkvalitet)
- The write/update web services require a Miljøportal user. Reading public PCJupiterXL data via the new service needs only a login, with no role — [Miljøportal support](https://support.miljoeportal.dk/hc/da/articles/360000706058-Grundvand-Oprettelse-af-certifikat-til-tilkobling-af-3-parts-produkter-til-GEUS-webservice)

### Inferences
- The unit of geography is the **waterworks/plant (anlæg) point**, not a distribution zone. Plant IDs, municipality and coordinates allow a municipality→plants mapping. There is no address→supply-zone mapping.
- `danske_vandforsyningsomraader_gruk` contains polygons, but the sample feature is "Lavringe kildeplads" (a wellfield) from the groundwater-mapping (GRUK) programme. It is probably abstraction/wellfield areas, not distribution areas. Unverified.
- History is deep: Jupiter has held drinking-water chemistry since county data was merged in 2007, and time-series URLs exist per plant and substance. The exact start year of drinking-water samples is not verified.
- The "kravværdi" status fields give a ready-made "over limit now / earlier / never" signal per plant × substance, close to our act/watch/ok rule. These are analytical exceedances, though, not legal violations or enforcement records.
- Lead: Danish control samples include metals. Lead is probably present as a substance in Jupiter, but I did not verify a lead record or tap-sample lead specifically.
- Licence tension: the HVD/WFS route says CC BY 4.0, while the Dataverse dump says custom terms. Use the WFS/HVD route for a CC BY 4.0 site.

### Gaps
- Whether Jupiter distinguishes waterworks-outlet samples from consumer-tap samples in the WFS layers, and whether lead at the tap is included.
- Population served per waterworks: not seen in the layers sampled. Abstraction volumes exist.
- No national open supply-area polygons were found (utility-level data may exist).
- Whether drinking-water "påbud" (orders) or boil-water notices are published anywhere openly: not found.

---

## Norway — Mattilsynet open waterworks data (+ FHI Vannverksregisteret)

### Takeaway
Norway publishes an open register of all supply systems serving ≥50 people (plus all municipal ones), with annual drinking-water analysis results per system, as weekly CSVs under NLOD. This supports per-utility reports and an exceedance flag. It does not support address lookup: there are no zone polygons, and many systems lack a municipality code. On 2026-11-26 the documented download URLs returned HTTP 404 to my fetches, so their current location needs re-checking.

### Cited Findings
- Systems delivering ≥10 m³/day must report to Mattilsynet by 15 February each year. Data are "tilgjengelege for nedlasting" (available for download) — [Mattilsynet](https://www.mattilsynet.no/drikkevannsforsyning/opplysninger-om-vannforsyningssystemer)
- Datasets cover systems serving ≥50 people plus all municipally owned systems, including closed systems kept for history. The objects are vannforsyningssystem (with drinking-water analyses), transportsystem, behandlingsanlegg and inntakspunkt (with raw-water analyses), plus `_innrapportering` history files. Extracts are made weekly and there are join keys between files. "Vannverkene er ansvarlig for kvaliteten på datasettene" (the waterworks are responsible for data quality) — [data.norge.no](https://data.norge.no/datasets?q=vannverk)
- Licence: "Norwegian Licence for Open Government Data" (NLOD). Format CSV (semicolon, UTF-8). Update frequency weekly. First issued 2015-10-01 — [data.norge.no inntakspunkt_analyse](https://data.norge.no/en/datasets/a34c3d39-d75b-32c5-b906-7366260e3993/vannverk-inntakspunktanalyse)
- informasjon.txt (as indexed by search; extract 27.03.2026) lists 6,093 systems, 626,118 `vannforsyningssystem_analyse` rows, 271,150 `inntakspunkt_analyse` rows and 35,990 annual-report rows — [data.mattilsynet.no/vannverk/informasjon.txt](https://data.mattilsynet.no/vannverk/informasjon.txt). **My direct fetches of this URL and of `vannforsyningssystem.csv` returned 404 on 2026-11-26** (unverified whether the files moved or my access was blocked)
- FHI's annual report for 2024 (published Jan 2026) counts 1,385 systems serving ≥50 permanent residents, covering ~89% of the population, with ~99.7% receiving water of satisfactory hygienic quality (E. coli). FHI downloads the data yearly "fra Mattilsynets uttrekksløsning for åpne data" (from Mattilsynet's open-data extract service) and notes the reported data "har mangler, og krever omfattende kvalitetskontroll" (have gaps and need extensive quality control) — [FHI 2024 report](https://www.fhi.no/contentassets/3e67c33fcd7f47f3b8df6d8d458fd45c/rapportering-av-data-for-vannforsyningssystemer-i-norge-for-2024.pdf)
- Vannverksregisteret (VREG) at FHI holds data from 1994/1996 and annually since 1998, including "vannkvalitet – rutineprøver på levert vann" (routine samples of delivered water). Mattilsynet has collected the data since reporting year 2009 — [FHI VREG](https://www.fhi.no/sm/drikkevann/ovrige-artikler/om-vannverksregisteret-vreg/)
- Secondary (aggregator, unverified): per-system analysis records include samples required, samples taken, samples over the limit, median and max per parameter. Mattilsynet publishes no supply-area polygons. About half of active systems (including Oslo, Bergen and Trondheim) have no municipality number in the extract. Boil-water notices are not open data — [datakilde.no](https://datakilde.no/en/api/water_supply); also "kommunenummer mangler på rundt 56 prosent av radene" (municipality number missing on about 56% of rows) — [peilar.no](https://peilar.no/ordbok/mattilsynet)

### Inferences
- The unit of geography is the supply system (vannforsyningssystem) with a stable ID ("mtid"). This is closer to a US PWSID than anything else in this group.
- The analysis data look like annual summaries per parameter rather than individual sample results (based on the secondary description). Exceedance counts are self-reported, not regulatory violations.
- Lead and PFAS: whether they appear in the reported parameter list is unverified. Norway's routine reporting historically emphasised E. coli, turbidity, colour, pH and metals.

### Gaps
- The current working download URL (404 today) and the field documentation PDFs.
- Whether PFAS and lead are reported parameters.
- No address→system mapping or zone outlines found.

---

## Portugal — ERSAR (regulator), INE, APA

### Takeaway
Portugal has a long-running, regulator-computed compliance indicator ("água segura") per municipality and operator (entidade gestora), published annually and reused in national statistics. That fits a "bottom line per area" well. Sample-level results and supply-zone geometry are not openly published nationally, and the open CSV I confirmed on dados.gov.pt covers waste services only. Lead and PFAS are not separately exposed in any open file I found.

### Cited Findings
- Água segura = % of required analyses performed × % compliant with parametric values. In 2024 it was 98.86% for mainland Portugal. Leading non-compliances are coliforms, pH, aluminium, iron and manganese (~77% of all non-compliances). Updated annually; mainland only. Source: ERSAR. The PENSAARP 2030 target is 99% "água segura" per **supply zone (zona de abastecimento)** — [APA Relatório do Estado do Ambiente](https://rea.apambiente.pt/content/%C3%A1gua-para-consumo-humano?language=pt-pt)
- Legal basis: Decreto-Lei 69/2023 (transposes Directive 2020/2184) sets the number of analyses and the parametric values. Operators' control programmes are approved and inspected by ERSAR — [APA REA](https://rea.apambiente.pt/content/%C3%A1gua-para-consumo-humano?language=pt-pt)
- dados.gov.pt dataset "ERSAR RASARP" (created 2026-05-13, annual, **CC BY 4.0**). Resources confirmed: "Panorama Nacional RU BAIXA 2025" (indicators by district, concelho and entidade gestora) and "RU ALTA 2025". The CSV header I fetched shows indicators RU01–RU23, which are **municipal waste (resíduos urbanos)**, not water — [dados.gov.pt API](https://dados.gov.pt/api/1/datasets/6a0499e621de21f91b190f0f/)
- INE publishes "Qualidade (N.º de análises) das Águas para consumo humano por Localização geográfica (NUTS) e Parâmetro de qualidade; Anual – ERSAR" (number of drinking-water analyses by NUTS region and quality parameter, annual, sourced from ERSAR) on dados.gov.pt under CC BY 4.0. These are counts of analyses by NUTS region and parameter — [dados.gov.pt tag qualidade](https://dados.gov.pt/en/datasets/?tag=qualidade)
- Utilities publish quarterly statistical summaries ("editais") themselves, e.g. EPAL for Lisbon (monthly or quarterly statistical maps), and report legal-control results to ERSAR by 31 March of the following year — [EPAL](https://www.epal.pt/EPAL/menu/%C3%A1gua/divulga%C3%A7%C3%A3o-de-dados-da-qualidade-da-%C3%A1gua)
- Secondary (aggregator): ERSAR's website offers a per-concelho search giving operator, % analyses done, % compliant and água segura for 2025, plus a hardness classification per concelho — [tarifasdeagua.pt](https://tarifasdeagua.pt/info/dureza-agua). I could not verify ERSAR's own page: `ersar.pt` failed a TLS certificate check from my fetcher.

### Inferences
- The unit of geography is the municipality (278 mainland concelhos) × operator. A concelho→operator mapping can be derived from ERSAR/RASARP tables. Supply zones exist legally, but I found no open zone codes or geometry.
- Exceedances are recorded in aggregate (% compliance, counts by parameter). I found no open per-sample or per-zone exceedance list.
- History: água segura has been published since the 1990s–2000s (the REA cites a trend and "décimo ano consecutivo" — the tenth consecutive year — of meeting 99%). The exact first year was not verified.

### Gaps
- Whether ERSAR's water-quality search has an API or a downloadable file, and under what licence.
- Whether the RASARP water-quality indicator (AA-type indicators) is published as an open CSV; only the waste resources were confirmed.
- Lead and PFAS: no open breakdown found. The Azores and Madeira are not covered.

---

## Finland — Valvira/LVV (Vati), SYKE (vesi.fi, VEETI)

### Takeaway
Finland has the right architecture. Authority-verified results per **supply zone (vedenjakelualue)** feed vesi.fi, which has **address search**. But the zone boundaries are legally confidential, and I found no open bulk download of the quality results. It is good for consumers and weak as a data feed.

### Cited Findings
- Labs must transfer official monitoring results via an interface into Vati (maintained by Valvira with Ruokavirasto). Vesi.fi's "Vesihuoltolaitosten tunnusluvut" (water-utility key figures) shows per-zone results, sample dates and sampling frequency, and marks health-based exceedances in red. "Tietoa voidaan hakea helposti katuosoitteen, kunnan tai organisaation nimen avulla" (searchable by street address, municipality or organisation name) — [vesi.fi 2023-11](https://www.vesi.fi/vati-jarjestelma-tuottaa-vedenlaatutietoja-kaikkien-saataville/); the tool covers all utilities and shows "laatutavoitteita, terveysperusteisia laatuvaatimuksia ja niistä mahdollisesti eroavia laatupoikkeamia" (quality targets, health-based requirements and any deviations from them) per zone (confirmed by fetch) — [vesi.fi tool page](https://www.vesi.fi/vesitieto/vesihuoltolaitosten-tunnusluvut/)
- Zone polygons: the national dataset "Talousveden jakelualueet" is owned by STM and maintained by SYKE. It is "salassa pidettävää julkisuuslain (621/1999) 24.1 §:n 7 k mukaisesti" (confidential under the Publicity Act) and the CKAN entry has no data — [ckan.ymparisto.fi](https://ckan.ymparisto.fi/fi/dataset/talousveden-jakelualueet); utilities must keep zone polygons up to date (from 2023) and deliver them to SYKE in EPSG:3067 — [LVV guidance](https://lvv.fi/documents/242146171/253102678/Paikkatietoaineistojen-toimittaminen.pdf/6d305f59-42b3-9539-264b-bd01f65f8991?t=1767006313661)
- Valvira has become Lupa- ja valvontavirasto (LVV). Its open-data licence is CC BY 4.0, but the open-data page lists alcohol-licensing and health-professional statistics, not drinking-water results — [LVV avoin data](https://lvv.fi/yhteystiedot/avoin-data)
- THL: 99.98% of 2021 samples met health-based requirements — [vesi.fi 2023-02](https://www.vesi.fi/vesijohtoveden-laatutiedot-nakyvat-vesi-fissa/)

### Inferences
- The unit of geography is the supply zone, with operator (Y-tunnus) and Vati IDs. This is the right model, but it is accessible only through the vesi.fi UI. Scraping would be against the intent of the confidentiality rule for geometry.
- PFAS and lead are probably among the Vati parameters (the EU DWD parameter set), but unverified.

### Gaps
- Whether vesi.fi/SYKE exposes the Vati results through any open API (none found). VEETI utility statistics may be open, but they are not quality data.

---

## Czechia — IS PiVo (Ministry of Health / ÚZIS), SZÚ reports

### Takeaway
Czechia has a complete national compliance database at supply-zone level, including PFAS. It is explicitly non-public, so only aggregate annual reports and FOI extracts are available.

### Cited Findings
- All drinking-water results under the public-health act must be entered into IS PiVo. In 2024: 4,182 supply zones (zásobované oblasti), 39,068 samplings, 1,477,271 values, 1,932 exceedances of health limits (NMH) and 5,313 exceedances of indicator limits (MH). 377 parameters were monitored, including 22 PFAS — [SZÚ report 2024](https://szu.gov.cz/wp-content/uploads/2025/08/voda_2024.pdf)
- "IS PiVo je neveřejná webová aplikace" (IS PiVo is a non-public web application), administered by the Ministry of Health and run by ÚZIS — [SZÚ report 2024](https://szu.gov.cz/wp-content/uploads/2025/08/voda_2024.pdf); ÚZIS page: access is by request for labs and operators — [ÚZIS IS PiVo](https://www.uzis.cz/?pg=registry-sber-dat--ochrana-verejneho-zdravi--informacni-system-pitne-vody)
- SZÚ annual reports are available from 1996 to 2024 (national coverage since 2004) — [SZÚ pitná voda](https://szu.gov.cz/temata-zdravi-a-bezpecnosti/zivotni-prostredi/kvalita-vody/pitna-voda/)
- PFAS from IS PiVo (2024 to Mar 2025): 2,234 samples from >2,000 water systems. The max sum of PFAS was 123.3 ng/l. Three exceedances of PFAS-4 occurred against the national limit; 13 would occur at 4 ng/l — [SZÚ PFAS presentation](https://szu.gov.cz/wp-content/uploads/2025/05/10_Co-vime-o-vyskytu-PFAS_kozisek.pdf)
- The Ministry of Health answered an FOI request (Nov 2026) with an XLSX export of Ca, Mg and nitrate per supply zone for 2024–25 — [MZd FOI 389](https://mzd.gov.cz/wp-content/uploads/2026/11/389.pdf)

### Inferences
- Per-zone FOI extracts are feasible, but they are one-off, have no open licence and give no geometry. That is not a sustainable feed.

### Gaps
- No open zone boundaries or municipality→zone list (the FOI extract may include municipalities per zone).

---

## Italy — ISS AnTeA (national, not yet public), regional open data

### Takeaway
There is no national open drinking-water dataset as of Nov 2026. The ISS AnTeA platform mandated by D.Lgs 18/2023 has a well-designed sample-level schema (ISTAT municipality code, ARERA operator ID, supply-zone code, coordinates, lab, value/LOQ). It is designed for public access but is not yet live. Regional pockets exist.

### Cited Findings
- AnTeA ("Anagrafe Territoriale dinamica delle Acque potabili") collects control results, incidents, derogations and risk assessments, with the stated aims to "garantire un idoneo accesso al pubblico delle informazioni" (guarantee suitable public access to the information) and to share data with ARERA and ISTAT — [ISS AnTeA](https://www.iss.it/antea-il-progetto)
- In July 2024 ISS said the public would be able to access the data "entro 2 anni" (within two years) in the national platform "in corso di costruzione" (under construction) — [ISS](https://www.iss.it/-/non-possiamo-sapere-davvero-quali-sono-le-caratteristiche-dell-acqua-di-casa)
- The AnTeA results-of-controls schema (v3, Apr 2026) has fields `istatComune`, `idAreraGestore`, `codiceAcquedotto`, `wsz`, coordinates, sample date, sampler (ASL / external control flag), and per-parameter value, LOQ and uncertainty — [AnTeA schema](https://antea.iss.it/wp-content/uploads/2026/04/RisultatiDeiControlli_v3.txt). antea.iss.it itself returned "Request Rejected" to my fetcher.
- Veneto: ARPAV PFAS concentrations, 2013 to Sept 2026, under CC BY 4.0, by province, municipality, date and coordinates. These are mainly environmental waters (surface and groundwater). The page confirms the dataset exists — [ARPAV open data](https://www.arpa.veneto.it/dati-ambientali/open-data/idrosfera/concentrazione-di-sostanze-perfluoroalchiliche-pfas-nelle-acque-prelevate-da-arpav); Regione Veneto publishes tap-water PFAS monitoring only as periodic PDF reports (latest listed Aug 2022) — [Regione Veneto PFAS](https://salute.regione.veneto.it/organizzazione-sssr/attivit%C3%A0--del-servizio-socio-sanitario-veneto/prevenzione%2C-sicurezza-alimentare%2C-veterinaria/ambiente-e-salute/pfas)
- Lombardy open data: "Qualità delle acque destinate al consumo umano – dettaglio parametri" (Socrata) — [dati.lombardia.it](https://www.dati.lombardia.it/Sanit-/Qualit-delle-acque-destinate-al-consumo-umano-dett/beda-kb7b) (contents not inspected)
- Utilities publish their own per-municipality tables (e.g. SMAT Torino) — [SMAT](https://www.smatorino.it/qualita-dellacqua-nel-tuo-comune/)

### Inferences
- Once AnTeA opens, Italy could jump to "strong": the schema carries a zone code, operator and municipality on every sample. The timing and licence are unknown, so re-check in 2027.

### Gaps
- AnTeA public-access launch date and licence. Coverage and licences of the Lombardy dataset. Other regions.

---

## Sweden — Livsmedelsverket, SGU

### Takeaway
There is no national open tap-water dataset. Collection itself is fragmented: EU reporting uses aggregated Excel files, and a national portal is only proposed, with data collection possibly from 2027. Results sit with ~290 municipalities and utilities.

### Cited Findings
- Livsmedelsverket's DWD reporting covers supply zones, exceedances and remedial actions, collected from suppliers producing >10 m³/day — [Livsmedelsverket rapporteringar](https://www.livsmedelsverket.se/om-oss/samarbeten-och-projekt/rapporteringar/); data are aggregated via Excel ("en temporär lösning", a temporary solution), sent to the EEA via Reportnet 3, and are available only on request as public documents (allmän handling) — [Livsmedelsverket FAQ](https://www.livsmedelsverket.se/foretagande-regler-kontroll/dricksvattenproduktion/rapportering-enligt-drickvattendirektivet/fragor-och-svar-om-dricksvattenrapportering/)
- Livsmedelsverket and SGU proposed a national portal for raw- and drinking-water data. The portal would be login-based with access control, and exact abstraction locations are security-classified. Collection "kan börja samlas in under 2027" (could begin during 2027) if the legislation passes — [2024 feasibility study](https://www.livsmedelsverket.se/globalassets/publikationsdatabas/rapporter/2024/nationell-insamling-av-information-fran-dricksvattenleverantorer.pdf); [news](https://www.livsmedelsverket.se/foretagande-regler-kontroll/dricksvattenproduktion/nyheter-for-dricksvattenproducenter/livsmedelsverket-och-sgu-foreslar-nationell-insamling-av-dricksvattendata/)
- SGU's open data covers groundwater quality (GeoPackage, OGC API Features), not tap water — [SGU grundvattenkvalitet](https://www.sgu.se/produkter-och-tjanster/geologiska-data/grundvatten--geologiska-data/grundvattenkvalitet/)
- The PFAS-4 limit is 4 ng/l (used as an "otjänligt", i.e. unfit-for-use, threshold) — [Livsmedelsverket](https://www.livsmedelsverket.se/livsmedel-och-innehall/dricksvatten/egen-brunn2/vattenprov-och-analys-av-ditt-dricksvatten/tolka-ditt-vattenanalysresultat/)
- Secondary: a private compilation (husradarn.se, CC BY 4.0) scraped PFAS-4 values for 202 of 290 municipalities from utility websites — [husradarn.se](https://husradarn.se/vatten/data/) (not authoritative)

### Gaps
- None material. Sweden is weak until the national portal exists, and even then it is planned as login-based.

---

## Austria — BMASGPK Trinkwasserbericht, AGES trinkwasserinfo.at

### Takeaway
National reporting is an aggregate annual PDF. The only per-supplier source is a voluntary AGES/ÖVGW database searchable by postcode, with no open licence or API.

### Cited Findings
- Trinkwasserbericht 2025: ~4,600 supply systems (WVA); 283 large ones serve 65% of the population. It reports aggregated exceedances, e.g. lead (Blei), arsenic, uranium and nitrate in individual large WVA, with no supplier names in the summary — [Trinkwasserbericht 2025](https://www.verbrauchergesundheit.gv.at/dam/jcr:b4f3237f-d55c-4365-bbc8-5157470feca9/%C3%96sterreichischer%20Trinkwasserbericht%202025.pdf); archive from 2017 — [archive](https://www.verbrauchergesundheit.gv.at/lebensmittel/trinkwasser/Trinkwasserbericht-Archiv.html)
- trinkwasserinfo.at "Österreichische Trinkwasserdatenbank" (Austrian drinking-water database) holds data "von den WasserversorgerInnen aktiv zur Verfügung gestellt" (actively supplied by the water utilities), selectable by postcode and year (2005–2026) (confirmed by fetch) — [trinkwasserinfo.at](https://www.trinkwasserinfo.at/datenbank); utilities upload Excel templates by email ("Einzelergebnis", single result, or "Versorgungszone", supply zone) — [Für Wasserversorger](https://www.trinkwasserinfo.at/fuer-wasserversorger)
- Results go from operators to the provincial authorities (Landeshauptleute), not to a national open database — [Trinkwasserbericht 2025](https://www.verbrauchergesundheit.gv.at/dam/jcr:b4f3237f-d55c-4365-bbc8-5157470feca9/%C3%96sterreichischer%20Trinkwasserbericht%202025.pdf)
- Tirol publishes water-facility locations as open data (WFS/SHP), not quality data — [datahub.tirol](https://www.datahub.tirol/leistungen/datenkatalog&genericpageid=3633)

### Gaps
- Licence and terms of trinkwasserinfo.at data, and its coverage share.

---

## Switzerland — SVGW trinkwasser.ch, cantonal labs, opendata.swiss

### Takeaway
The national level is a voluntary SVGW portal searchable by postcode, with no bulk data. Canton Zürich is the stand-out: sample-level network results by municipality **and distribution zone (Verteilzone)** on opendata.swiss, updated in Nov 2026. It is an excellent regional pilot, not a national source.

### Cited Findings
- trinkwasser.ch (SVGW): postcode search and an interactive map. "Die Publikation der Qualitätsdaten … ist freiwillig" (publication of the quality data is voluntary), and SVGW gives no guarantee of correctness (confirmed by fetch) — [trinkwasser.ch](https://trinkwasser.ch/de/)
- Canton Zürich (Kantonales Labor), "Trinkwasserqualität im Kanton Zürich nach Gemeinden und Verteilzonen" (drinking-water quality by municipality and distribution zone): network samples with sample date, analyte (e.g. chlorothalonil metabolite R471811) and Verteilzone, given as **concentration ranges** (categorised, not raw values). There is a separate dataset for operators' self-monitoring. Updated 2026-11-13 (confirmed by fetch) — [opendata.swiss](https://opendata.swiss/de/dataset/trinkwasserqualitat-im-kanton-zurich-nach-gemeinden-und-verteilzonen)
- Stadt Zürich: >300 parameters per waterworks, yearly CSVs with measured value, limit (Höchstwert) and detection limit — [opendata.swiss](https://opendata.swiss/de/dataset/trinkwasserqualitat); [data.stadt-zuerich.ch](https://data.stadt-zuerich.ch/dataset/dib_wvz_trinkwasserqualitaet/resource/259dcfae-6695-4721-9bcf-1d425d965cdb)

### Gaps
- Exact opendata.swiss terms of use for the Zürich datasets (the field did not render). Other cantons.

---

## Poland — State Sanitary Inspection (GIS / PSSE / WSSE)

### Takeaway
Results exist as hundreds of county-level PDF "area assessments" per year. There is no national machine-readable dataset, so Poland is weak.

### Cited Findings
- County sanitary inspectors issue annual "ocena obszarowa jakości wody" (area assessment of water quality) under the Health Minister's regulation of 7 Dec 2017, as PDFs per gmina or county per year (e.g. Radomsko 2017–2025) — [PSSE Radomsko](https://www.gov.pl/web/psse-radomsko/ocena-obszarowa-jakosci-wody-do-spozycia); [PSSE Bielsko-Biała](https://www.gov.pl/web/psse-bielsko-biala/ocena-obszarowa-jakosci-wody-przeznaczonej-do-spozycia-za-poszczegolne-lata)
- Some PSSEs publish quarterly communiqués (e.g. Opole) — [PSSE Opole](https://www.gov.pl/web/psse-opole/informacja-o-jakosci-wody)
- Regional (voivodeship) reports include an annex listing water producers (e.g. Podlaskie 2024) — [WSSE Białystok](https://www.gov.pl/web/wsse-bialystok/ocena-obszarowa-jakosci-wody-przeznaczonej-do-spozycia-oraz-szacowanie-ryzyka-zdrowotnego-mieszkancow-woj-podlaskiego-za-2024-r)

### Gaps
- Whether GIS runs a central system that could be opened (not found). No open dataset on dane.gov.pl found (not searched exhaustively).

---

## Cross-country inferences for Water Atlas

- Only **Denmark** (sample-level, CC BY 4.0, API) and **Norway** (system register plus annual analysis summaries, NLOD, CSV) could feed a per-utility site nationally today. Neither offers address→zone lookup or service-area outlines. Neither has a legal-violation record equivalent to SDWIS: both give analytical "over limit" flags only.
- **Portugal** supports a municipality-level "bottom line" (água segura), not contaminant cards.
- **Finland and Czechia** have the right zone-level systems, but their data are closed (Finland: confidential geometry, results UI-only; Czechia: IS PiVo non-public).
- **Italy (AnTeA)** and **Sweden (proposed portal)** are the ones to re-check in 2027. Italy's schema is the most site-ready if it opens publicly.
- Lead at the tap is not openly exposed in any of the ten. Austria's report mentions lead exceedances only in aggregate. PFAS is openly available at sample level only in Denmark (drinking water) and Veneto (mainly environmental waters).

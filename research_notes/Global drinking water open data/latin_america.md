# Open drinking-water quality data in South and Central America (as of 27 Nov 2026)

Scope: whether each country publishes machine-readable drinking-water test results or compliance status per supplier, supply system or municipality, under a reusable licence, with geography and recent updates, so that it could feed the Water Atlas per-supply bottom line (act / watch / ok / no recent tests). "Confirmed" means I fetched the URL or file myself on 2026-11-27. "Inferred" means a reasoned guess that was not checked.

## Brazil: SISAGUA (Ministério da Saúde)

### Takeaway
**Strong. This is the best candidate in the region and probably as good as France.** It has national sample-level results for every registered public system (SAA) and collective alternative supply (SAC), going back to 2014. Each row carries the IBGE municipality code, the system code, the operator's CNPJ, the parameter, the result, the unit and the legal maximum (VMP). Lead is included; PFAS is not. It ships as yearly CSV/JSON/XML zips plus a REST API, refreshed monthly. One thing needs settling: the dataset record says CC BY, but the footer of the SUS portal says CC BY-ND 3.0.

### Cited Findings
- **Publisher and portals.** The data comes from the Ministério da Saúde's SISAGUA. The same datasets appear on two portals. The SUS portal is `dadosabertos.saude.gov.br` (the old `opendatasus.saude.gov.br` host now serves the same Next.js portal). The federal portal is `dados.gov.br`. The ministry says both offer the raw SISAGUA data as CSV, API, JSON and XML, each with a data dictionary. It warns that some files are too big for Excel. — [Sisagua, Ministério da Saúde](https://www.gov.br/saude/pt-br/composicao/svsa/saude-ambiental/vigiagua/sisagua)
- **15 SISAGUA datasets on dados.gov.br** (search result, Nov 2026):
  - Controle Mensal – Parâmetros básicos
  - Controle mensal – demais parâmetros
  - Controle mensal – Amostras fora do padrão
  - Controle Mensal – Plano de Amostragem
  - Controle Mensal – Infraestrutura Operacional
  - Controle Semestral
  - Vigilância Parâmetros Básicos
  - Vigilância – Demais parâmetros
  - Vigilância – Cianobactérias e cianotoxinas
  - População Abastecida
  - Tratamento de água
  - Pontos de captação
  - Carro-pipa (two datasets)

  Most show a last update between 15 and 18 Nov 2026. — [dados.gov.br busca "sisagua"](https://dados.gov.br/dados/busca?termo=sisagua)
- **What the data covers.**
  - *Controle* is the operator's own monitoring (SAA and SAC).
  - *Vigilância* is the health sector's independent surveillance sampling, which also covers SAI (individual supplies).
  - *Parâmetros básicos* are coliforms, E. coli, free and combined chlorine, chlorine dioxide, turbidity, colour, fluoride, pH and heterotrophic bacteria.

  — [SUS portal: Vigilância parâmetros básicos](https://dadosabertos.saude.gov.br/dataset/sisagua-vigilancia-parametros-basicos)
- **Licence (needs resolving).**
  - CKAN metadata for the SISAGUA datasets on the SUS portal: `license_id: "cc-by"`, `license_title: "Creative Commons Atribuição"`, with no version given. Confirmed from the page's embedded package JSON. — [SUS portal: Controle semestral](https://dadosabertos.saude.gov.br/dataset/sisagua-controle-semestral)
  - The same portal's footer says: "Todo o conteúdo deste site está publicado sob a licença Creative Commons Atribuição-SemDerivações 3.0" (CC BY-ND 3.0). — same page
  - dados.gov.br lists "Licença: Creative Commons Attribution". — [dados.gov.br: SISAGUA – Controle Semestral](https://dados.gov.br/dados/conjuntos-dados/sisagua-controle-semestral)
- **Files.**
  - One zip per year from 2014 to 2026, in CSV, JSON and XML, on a public S3 bucket: `https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SISAGUA/<dataset>_<year>_csv.zip` (for example `controle_semestral_2025_csv.zip`). — [SUS portal: Controle semestral](https://dadosabertos.saude.gov.br/dataset/sisagua-controle-semestral)
  - Compressed sizes and last-modified dates (HEAD requests, 2026-11-27):

    | File | Size | Last modified |
    |---|---|---|
    | controle_semestral_2025_csv.zip | 205 MB | 18 Nov 2026 |
    | controle_semestral_2024_csv.zip | 158 MB | |
    | controle_mensal_parametros_basicos_2025_csv.zip | 146 MB | 17 Nov 2026 |
    | vigilancia_parametros_basicos_2025_csv.zip | 212 MB | |
    | controle_mensal_amostras_fora_padrao_csv.zip (single file) | 46 MB | |
    | cadastro_populacao_abastecida_csv.zip | 77 MB | |

  - The portal gives the update frequency as "Mensal". — [SUS portal](https://dadosabertos.saude.gov.br/dataset/sisagua-controle-semestral)
- **CSV format (Controle semestral 2025, first ~300k rows inspected).**
  - Semicolon-delimited, ISO-8859-1 encoding, CRLF line endings.
  - Columns: `SG_UF`, `NO_MUNICIPIO`, `CO_MUNICIPIO_IBGE` (6-digit), `NO_INSTITUICAO`, `NU_CNPJ_INSTITUICAO`, `TP_ABASTECIMENTO` (SAA/SAC), `NU_SOLUCAO_ABASTECIMENTO` (system code, e.g. `S350340000002`), `NO_SOLUCAO_ABASTECIMENTO`, `NO_ETA`, `NU_ANO`, `NU_SEMESTRE`, `DT_COLETA`, `PT_MONITORAMENTO`, `GRUPO_PARAMETROS`, `PAARAMETRO` (sic), `UNIDADE`, `VMP`, `LD`, `LQ`, `RESULTADO`.
  - `RESULTADO` holds either a number with a decimal comma or a censored flag (`MENOR_LD` / `MENOR_LQ`).
  - The sample contained 95 distinct parameters, including **Chumbo** (lead; VMP 0.01 mg/L), Arsênio and Nitrato (como N). No PFAS parameter appeared.

  — confirmed by download, from [controle_semestral_2025_csv.zip](https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SISAGUA/controle_semestral_2025_csv.zip)
- **Data dictionary notes.**
  - The IBGE code has 6 digits (the 7-digit code minus its check digit).
  - One SAA can appear under several municipalities, and its treatment plant (ETA) may be in another municipality. A SAC always belongs to exactly one municipality.
  - The monitoring point is one of: intake, treatment outlet, distribution system, or point of consumption.

  — [dicionario_controle_semestral.odt](https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SISAGUA/dicionario_controle_semestral.odt)
- **"Amostras fora do padrão" (out-of-standard samples).**
  - Lists the operators' monthly samples that failed the standard (turbidity, chlorine, colour, fluoride, coliforms, E. coli).
  - Each row has latitude/longitude, address, area category (including indigenous, quilombola and riverside communities) and the operator's corrective action ("Providência").
  - The dictionary warns that entering the failing result value is **not mandatory**. Failure *counts* are in the monthly Controle dataset.

  — [dicionario_controle_mensal_amostras_fora_do_padrao.odt](https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SISAGUA/dicionario_controle_mensal_amostras_fora_do_padrao.odt)
- **"População abastecida" (population served).** Each row has the estimated population served per supply form and municipality, split into urban and rural, plus whether the water is filtered and disinfected, and whether it comes from surface water or groundwater. SISAGUA stops the population summed across supply forms from exceeding the IBGE reference population. — [dicionario_cadastro_populacao_abastecida.odt](https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SISAGUA/dicionario_cadastro_populacao_abastecida.odt)
- **REST API.**
  - Base URL `https://apidadosabertos.saude.gov.br`, with endpoints `/sisagua/controle-semestral`, `/sisagua/controle-mensal-parametros-basicos`, `/sisagua/vigilancia-parametros-basicos`, `/sisagua/controle-mensal-amostras-fora-do-padrao`, `/sisagua/populacao-abastecida` and 9 others. Spec: `/static/swagger.json`.
  - Filters on the main endpoints: `uf`, `codigo_ibge`, `cnpj_da_instituicao`, `ano_de_referencia`, `parametro` / `grupo_de_parametros`, result min/max, `limit`/`offset`.
  - A test call returned JSON rows with `vmp` and `unidade` fields.

  — confirmed: [API docs](https://apidadosabertos.saude.gov.br/v1/)

### Inferences
- **Per-system bottom line.** Possible by comparing `RESULTADO` to `VMP` for each `NU_SOLUCAO_ABASTECIMENTO` and `CO_MUNICIPIO_IBGE`, in the same way as France. Population comes from População abastecida. Map geography would be municipality polygons from IBGE (CC BY). No service-area polygons were found.
- **Lead.** Possible, from Controle semestral and Vigilância demais parâmetros. PFAS is not in Brazil's potability standard (Portaria GM/MS 888/2021), so it would have to be shown as "not tested". I did not re-read the Portaria to confirm this.
- **Volume.** Large: roughly 1–2 GB of compressed CSV per year across the datasets. A DuckDB pipeline would handle it.

### Gaps
- Is the licence CC BY 4.0, CC BY with no version, or CC BY-ND 3.0? This needs a written answer from the ministry (e.g. via Fala.BR) or a clear statement in the Plano de Dados Abertos 2026–2028.
- I did not inspect the CSV headers for Vigilância parâmetros básicos or Controle mensal, beyond what the dictionaries say.
- I did not measure how complete the data is, i.e. how many of Brazil's ~5,570 municipalities and their systems report every month.

## Colombia: SIVICAP / IRCA (Instituto Nacional de Salud, Superservicios)

### Takeaway
**Partial. The national dataset is municipal and annual, not per supplier.** It is the INS IRCA risk index, an official 5-level classification, from 2007 to 2025, published on datos.gov.co under CC BY-SA 4.0 with a Socrata API. Per-provider and per-sample data exist inside SIVICAP and SUI but are not published as a national open dataset. Only scattered utility and municipal IRCA datasets are open.

### Cited Findings
- **"Calidad del Agua para Consumo Humano en Colombia"** (Socrata dataset `nxt2-39c3`), published by the Instituto Nacional de Salud.
  - Annual mean IRCA by department, municipality, urban area and rural area, "a partir de 2007".
  - Columns: `departamentocodigo`, `departamento`, `municipiocodigo` (5-digit DIVIPOLA), `municipio`, `a_o`, `irca`, `nivel_de_riesgo`, `ircaurbano`, `nivel_de_riesgo_urbano`, `ircarural`, `nivel_de_riesgo_rural`.
  - Licence: "Creative Commons Attribution | Share Alike 4.0 International".
  - Update frequency "Anual". Rows last updated 2026-11-04.
  - 20,212 rows covering 2007–2025 (confirmed by SoQL query).

  — [datos.gov.co nxt2-39c3](https://www.datos.gov.co/Salud-y-Protecci-n-Social/Calidad-del-Agua-para-Consumo-Humano-en-Colombia/nxt2-39c3); API `https://www.datos.gov.co/resource/nxt2-39c3.json`
- **Risk bands** (Resolución 2115 de 2007): 0–5% Sin riesgo, 5.1–14% Bajo, 14.1–35% Medio, 35.1–80% Alto, 80.1–100% Inviable sanitariamente. The dataset page has a typo ("4.1% a 35%"). — [datos.gov.co nxt2-39c3](https://www.datos.gov.co/Salud-y-Protecci-n-Social/Calidad-del-Agua-para-Consumo-Humano-en-Colombia/nxt2-39c3)
- **A second INS view** (`scc6-pjk6`, created 2026-04-28) has the same columns. Its description claims microbiological and physico-chemical results, but the schema holds IRCA only. — [datos.gov.co scc6-pjk6](https://www.datos.gov.co/resource/scc6-pjk6.json)
- **Local datasets also exist**, all on datos.gov.co, mostly CC BY-SA 4.0:
  - Bogotá EAAB IRCA by half-year, e.g. "Irca Bogota 2026-1", `wqfr-wsxp`
  - Santiago de Cali
  - Pereira
  - Palmira, which stopped in 2022
  - Norte de Santander urban aqueducts by provider (`i7vc-cdjs`)
  - INS Santander and Risaralda

  — [Socrata catalog search "IRCA"](https://api.us.socrata.com/api/catalog/v1?domains=www.datos.gov.co&q=IRCA)
- **Per-provider IRCA exists internally.**
  - INS monthly bulletins calculate IRCA per provider. For example, August 2024 covered 827 providers, 44 of them "inviable sanitariamente". — [INS boletín agosto 2024](https://www.ins.gov.co/BibliotecaDigital/boletin-vigilancia-de-la-calidad-del-agua-agosto-2024.pdf)
  - The 2025 bulletin is a Power BI dashboard. — [INS boletín 2025](https://www.ins.gov.co/BibliotecaDigital/boletin-vigilancia-de-la-calidad-del-agua-2025.pdf)
- **Superservicios (SSPD) reports** are PDFs (the INCA 2024 report) with XLSX annexes of SSPD's own samples. Of 1,104 municipalities, 614 had urban water rated fit to drink in 2024 and 32 had no urban data. — [Superservicios INCA 2024](http://www.superservicios.gov.co/sites/default/files/inline-files/Informe-nacional-calidad-del-agua-para-consumo-humano-2024.pdf); [Informe sectorial 2024](http://www.superservicios.gov.co/sites/default/files/inline-files/Informe-Sectorial-de-los-Servicios-Publicos-Domiciliarios-de-Acueducto-y-Alcantarillado-2024.pdf)

### Inferences
- **Usable as a municipal bottom line**, mapped from IRCA level: Alto/Inviable → act, Bajo/Medio → watch, Sin riesgo → ok, missing → no recent tests. This would be a composite index, not test-versus-limit. That conflicts with the site's "no blended score" content rule, so it needs an owner decision.
- **CC BY-SA 4.0** requires derived data to be shared alike. That would affect the licence of Water Atlas's exported `/v1/intl/co/` files.
- **No lead or PFAS data** in the open national data.

### Gaps
- I found no national open dataset of SIVICAP samples or per-provider IRCA. It may be available through an information request (derecho de petición).
- I did not check the SUI (sui.superservicios.gov.co) reports for downloadable per-provider IRCA.

## Chile: SISS (Superintendencia de Servicios Sanitarios)

### Takeaway
**Partial to strong on content, weak on licence.** SISS publishes monthly XLSX files with one row per concesionaria × servicio (locality) × parameter: limit, unit, monthly average and compliance (Cumple / No Cumple). They run to June 2026 and include lead and arsenic. They cover only regulated urban concessionaires (about 400 services); rural systems (SSR/APR) are not included. No open licence is stated.

### Cited Findings
- **The SISS "Datos abiertos → Parámetros calidad del agua" page** links yearly groups of monthly files, "Detalle por servicios – <mes> <año>", plus "Resultados año <año>". For 2026 it has January–June, e.g. `https://www.siss.gob.cl/589/articles-23695_recurso_202606.xlsx`; for 2025 all 12 months. An older archive page covers 1999–2018. — [SISS parámetros calidad del agua](https://www.siss.gob.cl/589/w3-propertyvalue-8974.html); [SISS sitio histórico](https://www.siss.gob.cl/appsiss/historico/w3-propertyvalue-3525.html)
- **June 2026 file** (downloaded):
  - One sheet, "Detalle por Servicio", ~17k rows. Columns: CONCESIONARIA, SERVICIO, PARÁMETRO, LÍMITE, UNIDADES, VALOR PROMEDIO, EVALUACIÓN.
  - 41 concessionaires, 400 services and 43 parameters, including PLOMO, ARSÉNICO, NITRATOS, TRIHALOMETANOS, COLIFORMES TOTALES, TURBIEDAD and CLORO LIBRE RESIDUAL.
  - Evaluations: 16,971 Cumple, 14 No Cumple, 170 No Informado, 43 Sin Servicio.
  - Assessed against NCh409/1 using the companies' self-monitoring.

  — confirmed: [SISS 202606.xlsx](https://www.siss.gob.cl/589/articles-23695_recurso_202606.xlsx)
- **Timing and source of results.** Published around mid-month two months after the month they cover. They are the companies' self-checks (autocontroles), not SISS's own tests. — [SISS sitio histórico](https://www.siss.gob.cl/appsiss/historico/w3-propertyvalue-3525.html)
- **SISS also publishes data series**, including 0401 "Ranking de Calidad del Agua Potable", 0402 "Resultados de Calidad del Agua por Empresa" and 1236 "Cumplimiento Norma de Calidad Agua Potable por Servicio". — [SISS series de datos](https://www.siss.gob.cl/589/w3-article-23706.html)
- **"Datos.siss.cl"**, a tool for downloading Excel files of protocol data, was created in 2024. — [SISS informe de gestión 2024](https://www.siss.gob.cl/589/articles-23506_recurso_1.pdf?ts=1767899026)
- **Third-party reuse already exists.** luchoplaza/chile-waterquality (MIT-licensed code) pulls SISS data monthly by GitHub Action into a static site. — [GitHub README](https://raw.githubusercontent.com/luchoplaza/chile-waterquality/main/README.md); [site](https://luchoplaza.github.io/calidad-agua-chile)
- **datos.gob.cl has no water-quality dataset.** Its only drinking-water datasets are a list of rural water systems from MOP (2021, "Creative Commons Non-Commercial (Any)") and cooperative lists. — [datos.gob.cl API search](https://datos.gob.cl/api/3/action/package_search?q=agua%20potable)

### Inferences
- **Fits the Water Atlas model well:** a test-versus-limit compliance flag per supply, monthly, with lead. Geography would have to come from matching "SERVICIO" names to localities or comunas. SISS publishes concession-area maps elsewhere, not checked.
- **Licence.** Under Chilean law government information is public (Ley 20.285), but that is not an open-data licence. Reuse would need written permission or reliance on Chilean public-information rules.

### Gaps
- I did not find SISS terms of use or a licence for these XLSX files.
- I did not check what datos.siss.cl contains or whether it is public.
- There is no machine-readable source for rural SSR systems (supervised by MOP/DOH and SEREMI de Salud).

## Uruguay: OSE (Obras Sanitarias del Estado, the national utility)

### Takeaway
**Strong but narrow.** OSE publishes sample-level open data: 6 parameters, by department and locality, by quarter from 2017 Q1 to 2025 Q4, under Uruguay's open-data licence. OSE supplies nearly the whole country. There is no lead and no PFAS, and the data comes from the operator, not the regulator.

### Cited Findings
- **Dataset "Calidad de agua"** on datos.ose.com.uy (CKAN).
  - Contents: OSE laboratory analyses of drinking water for Coliformes totales, E. coli, pH, Turbidez, Color verdadero and Olor, assessed against the Reglamento Bromatológico Nacional (Decreto 375/011, UNIT 833:2008).
  - Two CSVs: Bacteriología 2017T1–2025T4 (31 MB) and Fisicoquímico 2017T1–2025T4 (96 MB), last modified 2026-06-29. Update frequency "Anual".
  - Licence: "Licencia de Datos Abiertos – Uruguay".

  — [OSE CKAN package_show](https://datos.ose.com.uy/api/3/action/package_show?id=calidad-de-agua)
- **Columns:** año, trimestre, departamento, localidad, laboratorio, area_analisis, parametro, metodo, id_muestra_m (pseudonymised sample ID), valor. — [metadata CSV](https://datos.ose.com.uy/dataset/4f1a7d52-274d-4618-8ce0-21a635ba2113/resource/2bbf8446-9eb9-4230-844f-98a473420d5f/download/metadatos_calidad_agua_bacteriologia_y_fisicoquimico.csv)
- **OSE also publishes:**
  - GIS layers (SHP/KMZ) of its water systems and services, updated 2026-11-25
  - Drinking-water coverage 2019–2025, under "Licencia de DAG de Uruguay"

  — [catalogodatos.gub.uy search](https://catalogodatos.gub.uy/api/3/action/package_search?q=agua%20potable)

### Inferences
- **A per-locality bottom line is feasible** from E. coli and coliform failures plus turbidity, pH and colour. Limits would have to be coded from the decree, because the CSV has no limit column. I believe Uruguay's licence is attribution-style, compatible with CC BY 4.0, but I did not read the PDF.

### Gaps
- Exact licence terms (PDF at gub.uy, not read).
- I did not confirm whether a newer quarter (2026) is published.
- Chemical parameters such as lead are not in the open data.

## Peru, Argentina, Costa Rica and the rest (brief)

### Takeaway
**Weak everywhere I looked.** No national, machine-readable, per-supplier dataset of drinking-water test results or compliance was found for Peru, Argentina, Costa Rica, Ecuador, Bolivia, Paraguay, Panama or Guatemala. Data exists as regulator benchmarking PDFs, dashboards or academic reports.

### Cited Findings
- **Peru (SUNASS / DIGESA).**
  - SUNASS publishes some datasets on datosabiertos.gob.pe under the "Open Data Commons Attribution License": EPS reserves, user complaints by ubigeo, and service-area boundaries (Área de la prestación). — [MERESE dataset](https://www.datosabiertos.gob.pe/dataset/eps-que-cuentan-con-reservas-merese-y-grdacc-sunass); [Área de la prestación](https://www.datosabiertos.gob.pe/dataset/%C3%A1rea-de-la-prestaci%C3%B3n-de-servicios-de-saneamiento-sunass)
  - Water quality appears only as a per-EPS residual-chlorine indicator in the annual Benchmarking PDF and an online tool. — [SUNASS Benchmarking 2024 (data 2023)](https://cdn.www.gob.pe/uploads/document/file/6905316/5964218-benchmarking-regulatorio-de-las-eps-2024-datos-2023-f.pdf?v=1727904118); [gob.pe benchmarking service](https://www.gob.pe/66787-consultar-informacion-sobre-los-resultados-del-benchmarking-regulatorio-de-empresas-prestadoras-de-servicios-de-saneamiento)
  - A search of the portal for "calidad del agua consumo humano" returned only one unrelated dataset. — [datosabiertos.gob.pe search](https://www.datosabiertos.gob.pe/search/type/dataset?query=calidad%20del%20agua%20consumo%20humano)
- **Argentina.** A datos.gob.ar search for "calidad agua" returned only environmental datasets: Subsecretaría de Ambiente surface-water monitoring (CC BY 4.0) and ACUMAR Matanza-Riachuelo networks (ODbL / CC BY 4.0). There was no drinking-water compliance data from ERAS/AySA or the provinces. — [datos.gob.ar API search](https://datos.gob.ar/api/3/action/package_search?q=calidad+agua&rows=15)
- **Costa Rica.**
  - The AyA Laboratorio Nacional de Aguas publishes coverage and quality in journal articles and reports. For example, its 2022 table shows AyA's 209 aqueducts with 97.22% of population on potable water and 578 evaluated ASADAS at 80.67%. — [Tecnología en Marcha 2024](https://revistas.tec.ac.cr/index.php/tec_marcha/article/download/6854/7465)
  - ARESEP's open data covers production volumes, not quality. — [ARESEP datos abiertos](https://aresep.go.cr/datos-abiertos/produccion-neta-agua)
  - The national open-data portal domain `datosabiertos.presidencia.go.cr` did not resolve when tested.
- **Ecuador, Bolivia, Paraguay, Panama, Guatemala.** No sources examined, because the tool budget ran out; see Gaps.

### Inferences
- Peru's SUNASS service-area polygons (ODC-By) could provide geography if quality data ever appears. DIGESA's surveillance data is not open, as far as I could find.

### Gaps
- Not researched: Ecuador (ARCA, regulator; Agencia de Regulación y Control del Agua), Bolivia (AAPS), Paraguay (ERSSAN), Panama (IDAAN / MINSA), Guatemala (MSPAS), Mexico (CONAGUA, out of scope). I expect these to be Weak, but that is unverified.
- Argentina provincial regulators (e.g. ERAS Buenos Aires, EPAS Mendoza, ENRESS Santa Fe) were not checked individually.

## Summary verdicts

| Country | Publisher / dataset | Unit and geography | History and update cadence | Format | Licence (as stated) | Lead / PFAS | Verdict |
|---|---|---|---|---|---|---|---|
| Brazil | Min. Saúde, SISAGUA (Controle, Vigilância, Cadastro) | Sample × parameter, per supply system (SAA/SAC code), operator CNPJ, IBGE municipality; some lat/lon | 2014–2026, monthly refresh | CSV/JSON/XML zips (S3) + REST API | CKAN record: "Creative Commons Atribuição" (cc-by); portal footer: CC BY-ND 3.0, a conflict | Lead yes; PFAS no | **Strong** |
| Colombia | INS, SIVICAP IRCA (`nxt2-39c3`) | Municipality × year, urban and rural IRCA plus risk level; DIVIPOLA code | 2007–2025, annual | Socrata API, CSV | CC BY-SA 4.0 | No | **Partial** |
| Chile | SISS, "Detalle por servicios" | Concesionaria × service (locality) × parameter, monthly average and Cumple/No Cumple | Monthly, ~2-month lag; 2026 to June; archive to 1999 | XLSX | None stated | Lead and arsenic yes; PFAS no | **Partial** (content strong, licence unclear, urban only) |
| Uruguay | OSE, "Calidad de agua" | Sample × parameter (6), department and locality, quarter | 2017Q1–2025Q4, annual | CSV (CKAN) | Licencia de Datos Abiertos – Uruguay | No | **Partial/Strong** (narrow parameters) |
| Peru | SUNASS / DIGESA | Per-EPS chlorine indicator only (PDF) | Annual | PDF, online tool | ODC-By for other SUNASS sets | No | **Weak** |
| Argentina | (none for drinking water) | n/a | n/a | n/a | n/a | n/a | **Weak** |
| Costa Rica | AyA LNA reports | National and operator-type totals | Annual reports | PDF / articles | n/a | n/a | **Weak** |
| Ecuador, Bolivia, Paraguay, Panama, Guatemala | not researched | | | | | | **Unknown (likely Weak)** |

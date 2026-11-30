# Architecture

How Water Atlas is put together, and why. For commands see `README.md`; for the
roadmap and open decisions see `PLAN.md`; for every table and column see
`DATA.md`; for running a refresh see `OPERATIONS.md`.

The diagrams are Mermaid and render on GitHub and in most Markdown viewers.

## 1. The whole system

One direction of flow. Each stage reads only the output of the stage before it,
and nothing runs per visitor.

```mermaid
flowchart LR
    subgraph SRC["Public sources"]
        A1["EPA SDWIS extract<br/>(quarterly zip)"]
        A2["EPA service-area<br/>boundaries (ArcGIS)"]
        A3["EPA UCMR 5<br/>(PFAS results)"]
        A6["EPA Six-Year Review 4<br/>(measured levels 2012-19)"]
        A4["USGS water use 2015"]
        A5["Census shapes<br/>+ population"]
    end

    subgraph PIPE["Pipeline — Python + DuckDB, runs on a schedule"]
        B1["fetch<br/>data/raw/"]
        B0[("data/snapshots/<br/>dated, immutable")]
        B2["build_db<br/>sql/build/*.sql"]
        B3[("data/water.duckdb")]
        B4["summarize<br/>sql/summarize/*.sql"]
        B5[("data/history/<br/>state per quarter")]
        B6{"check<br/>28 data tests"}
        B7["export"]
    end

    subgraph PUB["Published data — site/static/v1/"]
        C1["county / system / state JSON"]
        C2["counties.geojson"]
        C3["tiles/areas.pmtiles"]
        C4["search indexes"]
        C5["CSV + Parquet downloads"]
    end

    subgraph SITE["Site — SvelteKit, static"]
        D1["vite build<br/>12,920 pre-rendered pages"]
        D2["site/build/"]
    end

    U(["Visitor's browser"])
    G["Census geocoder"]
    M["OpenFreeMap basemap"]

    A1 & A2 & A3 & A4 & A5 & A6 --> B1
    B1 --> B0
    B1 --> B2 --> B3 --> B4 --> B6
    B4 <--> B5
    B6 -- pass --> B7
    B6 -- fail --> X["stop: nothing exported"]
    B7 --> C1 & C2 & C3 & C4 & C5
    C1 & C4 --> D1 --> D2
    D2 --> U
    C1 & C2 & C3 & C4 -. fetched on demand .-> U
    U -. address lookup .-> G
    U -. map tiles .-> M
```

### Why it is shaped this way

| Decision | Reason |
|---|---|
| Static site, no server | The data changes quarterly at most. Pre-built files on a CDN cost almost nothing and survive a traffic spike — and traffic spikes exactly when a water story is in the news. |
| DuckDB, rebuilt from scratch | The work is batch analytics over a few GB of CSV. A rebuild takes ~15 s, so there is no migration logic: raw files are the source of truth and the database is disposable. |
| SQL in files | The metric definitions *are* the product. Each file under `sql/summarize/` starts with its specification in plain words. |
| Published files as the API | The site, and any later app or alerts service, read the same versioned `/v1/` files. The site never queries the database. |
| The water system is the primary entity | People experience water through their utility. Counties are a roll-up for the map. |
| Address first, conclusion first | A visitor's question is "is my water OK?". The landing page is one address box; it leads straight to a utility report that opens with a three-level bottom line, then the evidence per contaminant, then what to do. The map is a secondary way in. |
| Three levels, not a score | Each level maps to one kind of record (open violation / past finding / neither), so the reason can always be shown. A blended score could not be explained and would reward utilities that test less. |
| Checks gate the export | A site about health must not publish a silently broken build. |

## 2. Pipeline steps

```mermaid
flowchart TD
    F["fetch.py / fetch_sab.py"] --> R["data/raw/ (working copy)"]
    F --> S["data/snapshots/&lt;source&gt;/&lt;date&gt;/"]

    R --> B01["01_reference<br/>ref_code, county"]
    B01 --> B02["02_water_system<br/>water_system, system_area"]
    B02 --> B03["03_sdwis_county<br/>(temp) sdwis_county"]
    R --> SAB["load service-area pages<br/>(Python loop)"]
    B03 --> B04
    SAB --> B04["04_service_area<br/>service_area, system_county"]
    B04 --> B05["05_facility"]
    B05 --> B06["06_violation"]
    B06 --> B07["07_samples<br/>lead_copper_sample, ucmr5_result, system_zip"]
    B07 --> B08["08_usgs + indexes"]
    B08 --> B09["09_measured_levels<br/>analyte, measured_level"]

    B09 --> S1["system_summary<br/>incl. status"]
    S1 --> S2["county_summary"]
    S1 --> S3["peer_group"]
    S1 --> S4["change"]
    H[("history/&lt;previous quarter&gt;")] --> S4
    S1 --> HN[("history/&lt;this quarter&gt;")]

    S2 & S3 & S4 --> CK{"check.py"}
    HN --> CK
    CK --> EX["export.py + quality.py<br/>→ site/static/v1/"]
```

| Step | Module | Input | Output | Time |
|---|---|---|---|---|
| fetch | `fetch.py`, `fetch_sab.py` | Source URLs | `data/raw/`, `data/snapshots/` | minutes (first run, ~1 GB) |
| build | `build_db.py` + `sql/build/` | `data/raw/` | base tables in `data/water.duckdb` | ~15 s |
| summarize | `summarize.py` + `sql/summarize/` | base tables, previous `history/` | `system_summary`, `county_summary`, `peer_group`, `change`, `meta`; this quarter's `history/` | <1 s |
| check | `check.py` | summary tables | pass/fail | <1 s |
| export | `export.py` | whole database | `site/static/v1/` (55,852 files, 262 MB) | ~70 s (tiles ~25 s) |

`db.run(con, "build/01_reference", raw=RAW)` reads the SQL file and fills
`${raw}`-style placeholders. Placeholders carry only paths, dates and
thresholds the pipeline itself supplies.

## 3. Which counties does a utility serve?

The hardest part of the data. SDWIS gives a three-digit county code with no
state, and usually a single county even for utilities that span several.

```mermaid
flowchart TD
    P["PWSID, e.g. TX1700336"] --> Q{"Starts with a<br/>state code?"}
    Q -- yes --> ST["State = first 2 letters"]
    Q -- "no (tribal / EPA-run,<br/>e.g. 084690479, NN0400123)" --> ST2["State FIPS = digits 3–4"]
    ST & ST2 --> J["State FIPS + SDWIS county code"]
    J --> FIX{"Special case?"}
    FIX -- "Connecticut" --> CT["Ignore old counties;<br/>town served → planning region"]
    FIX -- "Virginia, no county row" --> VA["Independent city FIPS<br/>= PWSID digits 4–6"]
    FIX -- "Renamed / split county" --> RN["Remap<br/>(Shannon SD, Wade Hampton AK,<br/>Valdez-Cordova AK)"]
    FIX -- none --> OK["Use as is"]
    CT & VA & RN & OK --> SD["sdwis_county"]

    POLY["Service-area polygon<br/>(44,615 systems)"] --> OV["Overlap with each county"]
    OV --> KEEP{"≥5% of the system's area<br/>or ≥25% of the county?"}
    KEEP -- yes --> BC["boundary county"]
    KEEP -- no --> DROP["sliver: ignored"]

    SD & BC --> U["system_county<br/>source = sdwis / boundary / both"]
    U --> W["pop_share<br/>weight = county population × share of county covered<br/>(county population alone when no polygon)"]
```

`pop_share` exists so that county totals do not count the same people in
every county a utility touches. It is an estimate and is labelled as one
wherever it surfaces.

## 4. The site at run time

```mermaid
sequenceDiagram
    autonumber
    participant V as Visitor
    participant CDN as Static host
    participant D as /v1/ data files
    participant C as Census geocoder
    participant T as OpenFreeMap

    V->>CDN: GET /
    CDN-->>V: Landing page (pre-rendered): one address box
    Note over V: Types an address
    V->>C: address (JSONP) — goes only to census.gov
    C-->>V: coordinates
    par lookup.ts, no map needed
        V->>D: counties.geojson → point-in-polygon → county FIPS
        V->>D: tiles/areas.pmtiles → one z11 tile (range request)<br/>→ which service areas contain the point
    end
    alt exactly one utility
        V->>D: system/<pwsid>.json → utility report
    else several, or none
        V->>D: county/<fips>.json → county page lists them
    end
    par map start-up on the report page
        V->>T: basemap style + tiles
        V->>D: tiles/areas.pmtiles (visible tiles)
    end
```

### Inside the browser

```mermaid
flowchart LR
    S["Search.svelte<br/>(root header / landing hero)"]
    subgraph L["(map) layout — persists across navigation"]
        MAP["Map.svelte<br/>MapLibre + PMTiles"]
    end
    subgraph PG["Pages in the side panel"]
        H["/map"]
        CO["/county/[fips]"]
        UT["/utility/[pwsid]"]
    end
    UI[["ui.svelte.ts<br/>layerId · fips · pwsid · bbox<br/>spot · spotSystems · emphasis"]]

    H & CO & UT -- "showHome / showCounty / showUtility" --> UI
    LK["lookup.ts<br/>countyAt · areasAt"]
    S -- "locate(pt)" --> LK
    S -- "ui.spot = {pt, label, fips, systems}" --> UI
    UI -- "$effect: colour, camera, highlight" --> MAP
    MAP -- "click → areasAt → ui.spot" --> UI
    UI -- "which utilities cover the spot" --> CO
    UI -- "is this the visitor's utility?" --> UT
    MAP -- "click county → goto()" --> CO
```

Pages and the map never call each other; they share one small state object.
That is what lets the map stay mounted while pages change beside it.

### Rendering modes

| Route | How it is produced | Count |
|---|---|---|
| `/`, `/map`, content pages, `/contaminants/*` | Pre-rendered | 21 |
| `/state/[st]` | Pre-rendered | 52 |
| `/county/[fips]` | Pre-rendered | 3,222 |
| `/utility/[pwsid]`, serving ≥3,300 people | Pre-rendered | 9,626 |
| `/utility/[pwsid]`, smaller | Rendered in the browser via `404.html`, from the same JSON | 39,716 |

The list comes from `static/v1/index/prerender.json`, written by the exporter
and read by `svelte.config.js`. Link crawling is off because every county page
links to all of its utilities.

## 4b. Other countries

```mermaid
flowchart LR
    S["national sources<br/>(FR ministry files, IE Uisce Éireann + EPA,<br/>DK GEUS Jupiter, IN CGWB + Survey of India)"] --> P["pipeline/intl/&lt;cc&gt;.py<br/>fetch → build → check → export"]
    P --> D[("data/intl/&lt;cc&gt;.duckdb")]
    P --> O["site/static/v1/intl/&lt;cc&gt;/<br/>meta, search, prerender, one JSON per page"]
    O --> R["routes (content)/&lt;cc&gt;/…<br/>/fr /ie /dk /in"]
```

Each country is a separate pipeline with its own database and published folder, so the
US data and its `/v1/` shapes never change. The main map shows every country: `/map` has a
country switch, and `Map.svelte` loads a country's map file (`docs/INTERNATIONAL.md`, "On
the main map") the first time the view reaches it; `export.py` keeps `intl/` when it clears
`/v1/`. Country pages live in the `(content)` group (no persistent US map; India has its
own district map component). Their search filters `search.json` in the browser, and the
header's US search is hidden on them. `svelte.config.js` and the sitemap read each
country's `prerender.json` (every folder under `static/v1/intl/`). The header menu, footer,
`/international`, `/data` and the map's country switch read `site/src/lib/intl/countries.ts`;
second-wave countries are drawn on the map from a standard `map.geojson` / `map.pmtiles`
(features carry `status` and `href`), so adding one needs no map code. Rules:
`docs/INTERNATIONAL.md`.

## 5. Target deployment (not built — hosting is undecided)

```mermaid
flowchart LR
    subgraph HOME["Workstation or CI — scheduled"]
        J["scripts/refresh.sh<br/>pipeline → check → build → smoke"]
    end
    subgraph CF["Cloudflare (proposed)"]
        PG["Pages<br/>site/build without v1/<br/>(~13k files)"]
        R2["R2 bucket<br/>v1/ data + tiles<br/>(~56k files, 262 MB)"]
    end
    V(["Visitors"])
    subgraph LATER["Later, only if the site is used"]
        API["Alerts service<br/>subscriptions + send"]
        APP["Wrapped mobile app<br/>(Capacitor)"]
    end

    J -- upload --> PG
    J -- upload --> R2
    V --> PG
    V --> R2
    R2 -. "change records" .-> API
    API -. push / email .-> APP
    APP --> R2
```

`VITE_DATA_BASE` points the site at the bucket. Nothing on the home network is
in the request path, which matters because the home connection is behind CGNAT.

## 6. Failure modes

| What breaks | Effect | Handling |
|---|---|---|
| A source changes format | `build_db` errors, or a check fails | Pipeline stops before export; the published site keeps the last good build |
| A source disappears | Fetch fails | Snapshots hold every version already downloaded |
| County matching regresses | Known-place checks fail | Same stop |
| Totals jump >15% between quarters | Drift check fails | Investigate before publishing |
| OpenFreeMap is down | No street basemap | Map falls back to a plain background; counties and service areas still draw |
| Census geocoder is down | Address search fails | Message shown; county and utility search still work |
| Data file missing for a utility | 404 from `getJson` | Error page with a link back to the map |

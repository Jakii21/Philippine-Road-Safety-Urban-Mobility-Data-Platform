# Dashboard II — Native Interactive Web Dashboard

A **standalone, browser-native** interactive dashboard for the Philippine Road Safety & Urban Mobility Data Platform. No Flask, no PostgreSQL, no build step — just open `index.html` in any modern browser.

## Purpose

The original dashboard (`reporting/dashboard/`) is descriptive: it shows *what* happened. Dashboard II is **exploratory**: it shows *why* it matters and gives an ordinary user (city planner, road safety advocate) agency to filter, compare, and act.

## How to Open

```powershell
# From the repository root:
start Dashboard_II/index.html
# or double-click Dashboard_II/index.html in File Explorer
```

No server, no installation, no `.env` required.

## Four Key Improvements Over the Original Dashboard

| Gap | Original Dashboard | Dashboard II |
|-----|-------------------|--------------|
| **Comparative "why"** | Shows AADT growth and crashes separately | Dual-axis chart overlays crashes vs traffic growth on the same view |
| **Data quality** | Shows `"not set"` as a raw category | Treats missing attributes as a **"Data Quality Gap"** metric with action guidance |
| **Filtering** | Static report, no user controls | Dropdown filters for road class, vehicle type, view, and time period |
| **Geography** | Crash counts only (no GPS) | **"Crashes per Kilometer"** ranked bar chart — prioritize site inspections by risk density |

## Features

### 1. Comparative View: Crashes vs Traffic Growth
Dual-axis chart (line + bar) overlaying annual crash incidents against AADT growth percentage.
- **Traffic ↑, Crashes ↓** → safety measures working → *success story*
- **Traffic ↑, Crashes ↑** → policy intervention required
- Insight badge auto-updates with a plain-language recommendation

### 2. Data Quality Gap
Donut chart showing the percentage of road-network attributes that are collected vs. "not set" (missing). Treats missing surface/lanes data as a **data quality gap** — telling users where to prioritize physical site inspections before trusting the analysis.

### 3. Crashes per Kilometer (Geography Proxy)
Ranked horizontal bar chart of thoroughfares by crash density (crashes ÷ road length). Since PSA crash data has no GPS geometry, this aggregates by thoroughfare using OSM road-network lengths as a proxy denominator. The road at the top is where site inspections should start.

### 4. Actionable Filtering
Four dropdowns that apply across **all** charts simultaneously:
- **View** — All Metro Manila, EDSA, Commonwealth, Quezon Ave, Circumferential, Radial
- **Vehicle Type** — All, Car, PUJ, PUB, Truck, Trailer, Motorcycles, Tricycles
- **Road Class** — All, Primary, Secondary, Tertiary, Residential, Unclassified, Motorway, Trunk
- **Time Period** — 2018–2024, 2018–2020, 2021–2024

Active filter status and a **Reset all** button live in the same panel.

### 5. Compact Layout Pattern
- **Split view (≥1200px):** filters sit in a sticky left sidebar, completely out of the data area's vertical flow
- **Slide-over drawer (<1200px):** click **⚙ Filters** in the header; closes via ✕, backdrop click, or `Esc`
- **Capped analysis containers:** every chart card is fixed at 260px height in a fluid `auto-fit` responsive grid (3 → 2 → 1 columns)
- **Compact header + KPI row:** header ~63px, all 6 KPIs in one horizontal strip

### 6. Export
Click **Export Report** to download a plain-text summary with KPIs, top dangerous roads, and data quality metrics.

## File Structure

```
Dashboard_II/
├── index.html          # Single-page dashboard (structure)
├── css/
│   └── style.css       # Responsive styles
├── js/
│   ├── config.js       # Config, colors, utilities
│   ├── data-loader.js  # Embedded datasets + computed metrics
│   ├── charts.js       # Chart.js v4 visualizations
│   └── app.js          # Main app logic, filters, export
└── README.md           # This file
```

## Data Source

Embedded sample data mirrors the project's real Gold-layer schema:
- **PSA OpenSTAT Table 17.9** — crash incidents 2018–2024
- **MMDA AADT Report** — Tables 1, 5, 6 (baseline 2013 → 2023)
- **OpenStreetMap (Geofabrik Philippines)** — road segments, transport stops

> ⚠️ Crash data has no location geometry. The "Crashes per Kilometer" ranking is an approximation based on road-network lengths by thoroughfare, not precise geospatial analysis.

## Customizing Data

Edit `js/data-loader.js` to swap in real exports from your PostgreSQL warehouse:
- `crashes` — from `gold.fact_crash_statistics`
- `aadt` — from `gold.fact_aadt_observations`
- `roads` — from `gold.dim_road_segment` (aggregated by highway class)
- `transportStops` — from `gold.dim_transport_stop`
- `crashDensity` — computed by joining crashes to thoroughfare + road length

All charts automatically redraw when filters change because chart instances are stored in `Charts.instances` and destroyed/recreated on filter apply.

## Known Limitations & Design Notes

- **Vehicle filter semantics** — selecting a specific vehicle type (e.g. *Car*) shows **only** that type's MMDA rows. "All" summary rows are deliberately excluded, otherwise the type and its own total would be double-counted. Types not covered by MMDA Tables 5–6 (Truck, Trailer, Tricycles) show an empty-state overlay instead of fake zeros; the AADT KPI shows "—" in that case.
- **Comparative chart reference line** — AADT growth is a single decade-level figure (2013→2023), so it is drawn as one horizontal dashed reference line against the crash trend, not per-year bars. This avoids inventing data for years where no AADT observation exists.
- **Crash density is an approximation** — PSA crash data carries no GPS; "Crashes per Kilometer" uses OSM road-network lengths as the denominator, ranked by thoroughfare.
- **Embedded snapshot** — the dashboard is not live. Data is embedded in `js/data-loader.js`; the "Refresh Data" button re-applies filters to the embedded snapshot.

## Print & Export

- **Export Report** — downloads a plain-text summary (KPIs, top dangerous roads, data-quality gaps).
- **Print** — opens the browser's native print dialog; a print-only banner identifies the document and its data sources, and filters/interactive controls are hidden automatically.

## Browser Support

Works in Chrome, Edge, Firefox, Safari. Requires ES6+ and fetch-free (all data embedded). Chart.js loaded from CDN.

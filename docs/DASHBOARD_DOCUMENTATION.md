# Phase F — Reporting Dashboard Documentation

Interactive local web dashboard for the Philippine Road Safety & Urban Mobility
Data Platform. It reads the validated PostgreSQL analytical layer and presents
crash, traffic, road-network and public-transport evidence with Chart.js.

Validated: 2026-12-22.

## Purpose and architecture

```text
PSA / MMDA / OpenStreetMap
        │
        ▼
Bronze / Silver / Gold (PostgreSQL + PostGIS)
        │
        ▼
dbt staging views + four analytics.mart_* tables
        │
        ├── reporting/dashboard_queries.sql  (validated SQL)
        └── Flask API (read-only, psycopg 3)
                │
                ▼
        HTML5 / CSS3 / JavaScript + Chart.js
```

The dashboard is strictly a reporting and visualization layer. It does not
rebuild ingestion, Silver processing, Gold loads or dbt transformations, and it
never writes to the database.

## Technology stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask 3, psycopg 3 (`psycopg[binary]`), python-dotenv |
| Database | PostgreSQL 16 + PostGIS (existing Gold + analytics schema) |
| Frontend | HTML5, CSS3, vanilla JavaScript, Chart.js 4 (vendored locally) |
| Tests | pytest + Flask test client |

All tools are free and open source. Chart.js is vendored in
`reporting/dashboard/static/vendor/chart.umd.min.js` so the dashboard works
offline with no CDN dependency.

## Directory structure

```text
reporting/
├── dashboard_queries.sql        # validated reporting queries (unchanged)
└── dashboard/
    ├── __main__.py              # python -m dashboard entry point
    ├── app.py                   # Flask app factory
    ├── config.py                # repo-root .env loading
    ├── db.py                    # read-only psycopg connection + JSON serialization
    ├── requirements.txt         # Flask, psycopg[binary], python-dotenv
    ├── api/
    │   └── routes.py            # five JSON endpoints
    ├── templates/
    │   └── index.html
    ├── static/
    │   ├── css/style.css
    │   ├── js/dashboard.js      # fetch, filters, loading/error states
    │   ├── js/charts.js         # Chart.js helpers
    │   └── vendor/chart.umd.min.js
    └── tests/
        └── test_api.py          # endpoint + reconciliation tests
```

## Installation and setup

Prerequisites: Docker Desktop (PostgreSQL container), Python 3.10+ venv.

```powershell
# 1. Start the existing database and ensure Gold + analytics marts are built
docker compose up -d
powershell -File pipeline/run_pipeline.ps1   # or -SkipIngestion to rebuild marts only

# 2. Root .env (git-ignored) must define:
#    POSTGRES_DB=road_safety_dw
#    POSTGRES_USER=...
#    POSTGRES_PASSWORD=...
#    optional: POSTGRES_HOST=localhost, POSTGRES_PORT=5432

# 3. Install dashboard dependencies into the project venv
.\venv\Scripts\Activate.ps1
pip install -r reporting/dashboard/requirements.txt
```

## Running the application

```powershell
cd reporting
..\venv\Scripts\python.exe -m dashboard
```

Open <http://127.0.0.1:5000>. The server binds to localhost only, with
`debug=False`. Stop it with `Ctrl+C`.

## API endpoints

All endpoints return JSON; numeric columns are emitted as numbers, timestamps
as ISO strings, and `NULL` values are preserved. Database failures return HTTP
`503 {"error": "..."}` without credentials or stack traces.

| Endpoint | Purpose | Source |
|---|---|---|
| `GET /api/overview` | KPI values, reporting periods, sources, OSM load timestamp | All four marts |
| `GET /api/crash-trends` | Annual crash incidents and YoY change (7 rows) | `analytics.mart_annual_crash_trends` (query 1) |
| `GET /api/aadt-comparison` | 79 AADT rows, 7 grand-total headlines, 7 table descriptors | `analytics.mart_aadt_traffic_comparison` (queries 2 & 2b) |
| `GET /api/road-network` | 79 `(highway, oneway)` rows, coverage metrics, surface distribution | `analytics.mart_road_network_summary` (query 3) + read-only `SELECT` on `gold.dim_road_segment` |
| `GET /api/transport-stops` | 12 `(stop_kind, public_transport_class)` rows, completeness | `analytics.mart_transport_stop_summary` (query 4) |

The only SQL outside `reporting/dashboard_queries.sql` is the approved
read-only surface aggregate:

```sql
SELECT
    CASE WHEN surface IS NULL OR surface = '' THEN 'not_set' ELSE surface END AS surface,
    COUNT(*) AS segment_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_network_pct
FROM gold.dim_road_segment
GROUP BY CASE WHEN surface IS NULL OR surface = '' THEN 'not_set' ELSE surface END
ORDER BY segment_count DESC, surface;
```

The analytics mart has no surface-category column, so this aggregate supplies
the Module 4 surface distribution without changing the mart or writing to Gold.

## Dashboard modules and data sources

| Module | Content | Data source |
|---|---|---|
| 1. Overview / KPIs | Latest crash cases (2024: 88,101, +2.5% YoY), 218,966 road segments, 5,139 stops, 79 AADT source records, citywide AADT 3,634,233 (+43.4% vs 2013) | Four marts |
| 2. Annual crash trends | Line chart 2018–2024, YoY % bars, full 7-row table | `mart_annual_crash_trends`, PSA OpenSTAT Table 17.9 |
| 3. AADT traffic comparison | Seven grand-total headline cards, table/record-type filters, top-6 baseline-vs-2023 and growth charts, scrollable 79-row table | `mart_aadt_traffic_comparison`, MMDA Tables 1–7 |
| 4. Road network summary | Coverage KPIs, top-10 highway bars, one-way doughnut, surface distribution bars, attribute completeness | `mart_road_network_summary` + `gold.dim_road_segment` |
| 5. Transport stop summary | Completeness KPIs, stop-kind bars, public-transport classification doughnut | `mart_transport_stop_summary` |

**AADT double-counting guardrails:** the API never sums AADT rows. Headline
cards come from `grand_total` rows only; the explorer defaults to
`record_type=detail` (additive-safe); Tables 1–3 repeat the same citywide total;
Table 4 compares 2017→2023 while all other tables compare 2013→2023; Tables 5–7
are corridor totals. Negative growth is preserved as a legitimate decline.

## Testing and validation

```powershell
pip install pytest
.\venv\Scripts\python.exe -m pytest reporting/dashboard/tests -q
```

Verified on 2026-12-22: **9 passed**. Assertions cover:

- All five endpoints return HTTP 200 JSON and the index page renders.
- Overview KPI exact reconciliation: `88,101` (2024), `+2.5%`, `218,966`,
  `5,139`, `79`, `3,634,233`, `+43.4%`.
- Crash series: 7 years 2018–2024, first-year YoY `NULL`, 2020 `-46.59%`.
- AADT: 79 rows / 7 grand totals / 7 tables, correct baseline years (2017 for
  Table 4 only), per-table detail sums equal grand totals for Tables 1–3 and
  5–7, Table 4 details sum to the Public subtotal (418,927 → 284,731), never
  to the grand total.
- Road network: 79 groups, `SUM(segment_count) = 218,966`, both `by_highway`
  and `surface_distribution` reconcile to 218,966, coverage in 0–100.
- Transport stops: 12 groups, `SUM(stop_count) = 5,139`, `not_set` retained.
- Simulated DB outage returns 503 JSON without leaking credentials.

Browser QA (headless Chromium, 1440px desktop and 420px mobile): 10 Chart.js
canvases rendered with no empty-chart placeholders, no console errors and no
failed requests; AADT filter interaction reduced 79 rows to 5 for Table 4; DB
outage produced the error banner and "Database unavailable" status.

Screenshots: `docs/screenshots/dashboard_*.png` (see
`docs/PORTFOLIO_SCREENSHOTS.md`).

## Known limitations

- Local development server only; no authentication or production WSGI setup.
- PSA OpenSTAT returned HTTP 525, so the PSA Bronze layer uses the available
  fallback dataset recorded in the ingestion manifest.
- MMDA growth percentages are published at one decimal place and measured only
  against 2013 (2017 for Table 4); OSM attribute coverage is partial.
- Crash data carries no location geometry, so crash and traffic analyses are
  thematic rather than spatial.
- Chart bars intentionally cap at the top 6–10 categories for legibility; the
  full validated row sets remain available through the API and tables.

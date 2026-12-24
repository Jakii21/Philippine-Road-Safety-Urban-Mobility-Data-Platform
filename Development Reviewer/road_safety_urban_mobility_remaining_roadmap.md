# Philippine Road Safety & Urban Mobility Data Platform

## Remaining Project Roadmap

**Project status as of December 2026**

This document tracks the work remaining after the Bronze, Silver, Gold,
and initial dbt staging setup. Completed work is separated from pending
work so the project can continue without repeating finished steps.

------------------------------------------------------------------------

## 1. Current project status

### Completed

-   [x] Set up the project repository and local development environment.
-   [x] Set up Docker, PostgreSQL, PostGIS, and pgAdmin.
-   [x] Create the `road_safety_dw` database and `gold` schema.
-   [x] Ingest and process PSA Metro Manila road crash statistics
    (2018--2024).
-   [x] Extract and process MMDA AADT report observations.
-   [x] Ingest and process OpenStreetMap road segments and transport
    stops.
-   [x] Load Gold tables:
    -   `gold.fact_crash_statistics` --- 7 rows
    -   `gold.fact_aadt_observations` --- 79 rows
    -   `gold.dim_road_segment` --- 218,966 rows
    -   `gold.dim_transport_stop` --- 5,139 rows
-   [x] Complete Gold-layer data quality checks.
-   [x] Install dbt Core and the PostgreSQL adapter.
-   [x] Configure and validate the dbt PostgreSQL profile.
-   [x] Create the dbt project and register the four Gold sources.
-   [x] Build four staging views in the `analytics` schema.
-   [x] Run staging data tests: **21 passed, 0 warnings, 0 errors**.
-   [x] Build `analytics.mart_annual_crash_trends` --- 7 rows.
-   [x] Verify the annual crash trend output in pgAdmin.

### Current position

Core Phases A–D are complete: the MMDA record classifications were
inspected, the three remaining marts (AADT comparison, road network
summary, transport-stop summary) are built, tested and reconciled,
`dbt build` passes 64/64, end-to-end validation and rerun checks are
recorded in `docs/END_TO_END_VALIDATION.md`, and the documentation
phases (README, pipeline runner, CI, recovery guide) are in place.

What remains is intentionally manual or decision-dependent:

- Choose the reporting tool for Phase F (or keep the BI-ready SQL in
  `reporting/dashboard_queries.sql`).
- Capture screenshots: `dbt docs serve`, pipeline logs, pgAdmin,
  lineage, dashboard.
- Decide on an orchestrator (Airflow/Prefect) or keep
  `pipeline/run_pipeline.ps1` as the mechanism.
- Review the repository for temporary artifacts (three OSM debug PNGs
  at the root) and do the final portfolio pass.

------------------------------------------------------------------------

## 2. Remaining work --- core project

### Phase A --- Complete dbt analytical marts

#### A1. MMDA AADT traffic comparison mart

-   [x] Run the MMDA record-classification inspection query in pgAdmin:

``` sql
SELECT
    source_table,
    record_type,
    is_total,
    COUNT(*) AS record_count
FROM analytics.stg_mmda__aadt_observations
GROUP BY
    source_table,
    record_type,
    is_total
ORDER BY
    source_table,
    record_type,
    is_total;
```

-   [x] Review the query results and confirm how detail, subtotal, and
    grand-total rows are represented.
-   [x] Define the correct grain and inclusion rules for the AADT mart.
-   [x] Create `models/marts/mart_aadt_traffic_comparison.sql`.
-   [x] Calculate traffic growth and growth percentage where source
    values are available.
-   [x] Preserve valid negative growth values, which represent traffic
    declines.
-   [x] Avoid adding detail rows to their subtotals or grand totals.
-   [x] Run the model with dbt.
-   [x] Verify row counts, classifications, and sample results in
    pgAdmin.

#### A2. OSM road network summary mart

-   [x] Define useful road-network metrics, grouped by available OSM
    attributes such as `highway`, `surface`, and `oneway`.
-   [x] Decide how NULL or missing OSM attributes should be represented
    in the summary; do not silently discard them.
-   [x] Create `models/marts/mart_road_network_summary.sql`.
-   [x] Include road-segment counts and other defensible summary
    metrics.
-   [x] Run the model with dbt.
-   [x] Validate totals against `analytics.stg_osm__road_segments`.

#### A3. OSM transport-stop summary mart

-   [x] Define useful transport-stop summaries by `stop_kind` and
    `public_transport`.
-   [x] Preserve or explicitly classify missing attributes.
-   [x] Create `models/marts/mart_transport_stop_summary.sql`.
-   [x] Run the model with dbt.
-   [x] Validate summary totals against
    `analytics.stg_osm__transport_stops`.

#### A4. Review the marts

-   [x] Confirm all mart models use the correct dbt `ref()`
    dependencies.
-   [x] Confirm each mart has a documented business purpose and grain.
-   [x] Confirm table materializations are appropriate for the intended
    reporting use.
-   [x] Run all mart models together.
-   [x] Review the final `analytics` schema objects.

### Phase B --- Add dbt data quality tests for marts

-   [x] Add a `schema.yml` definition for every mart.
-   [x] Add `not_null` tests for required fields.
-   [x] Add `unique` tests for genuine primary or unique keys, where
    applicable.
-   [x] Add accepted-value or range tests only where the business rules
    justify them.
-   [x] Add relationship tests if valid foreign-key relationships exist.
    (None exist between the marts; the AADT surrogate key is
    validated `unique` + `not_null` instead.)
-   [x] Add custom singular SQL tests for important business rules, such
    as:
    -   [x] AADT detail records are not double-counted with totals.
        (`tests/singular/aadt_detail_not_double_counted.sql`)
    -   [x] Growth calculations agree with the source values.
        (`tests/singular/aadt_growth_reconciles_with_source.sql`;
        verified at the source's one-decimal percentage precision)
    -   [x] Road and transport-stop summary counts reconcile with their
        staging sources.
        (`tests/singular/osm_summaries_reconcile_with_staging.sql`,
        `tests/singular/osm_summary_mart_grains_are_unique.sql`,
        `tests/singular/osm_summary_mart_percentages_in_range.sql`)
    -   [x] Annual crash trend calculations reconcile with PSA source
        values.
        (`tests/singular/psa_crash_trends_reconcile_with_source.sql`)
-   [x] Run `dbt test` for the marts.
-   [x] Run the complete dbt test suite and resolve any genuine
    failures. (Final: `dbt build` → PASS=64, WARN=0, ERROR=0, run
    back-to-back twice to confirm stability.)

### Phase C --- dbt documentation and lineage

-   [x] Add model descriptions and column descriptions to dbt YAML
    files. (Marts: `models/marts/schema.yml`; staging:
    `models/staging/schema.yml`.)
-   [x] Add source descriptions and relevant column documentation.
    (`models/sources.yml` describes all four Gold sources.)
-   [x] Document the grain, assumptions, calculations, and known
    limitations of each mart. (Model headers in the `.sql` files plus
    the YAML descriptions; summary in `docs/END_TO_END_VALIDATION.md`
    and the root `README.md`.)
-   [x] Generate dbt documentation:

``` powershell
dbt docs generate
```

(Note: `target/index.html`, `target/manifest.json` and
`target/catalog.json` are written; CI regenerates them on every run.)

-   [ ] Start the local documentation server:

``` powershell
dbt docs serve
```

(manual, opens http://localhost:8080)
-   [ ] Review the dbt documentation website.
-   [ ] Inspect the lineage graph to confirm the source → staging → mart
    dependencies.
-   [x] Capture screenshots of the documentation and lineage for the
    portfolio. (Captured on 2026-12-21 into
    `docs/screenshots/`: `dbt_docs_home.png`, `dbt_docs_lineage.png`,
    `graphify_knowledge_graph.png`, `pipeline_validation.png`;
    index in `docs/PORTFOLIO_SCREENSHOTS.md`.)

### Phase D --- End-to-end validation

-   [x] Review the Bronze → Silver → Gold → dbt workflow from source to
    reporting table. (Recorded in `docs/END_TO_END_VALIDATION.md`.)
-   [x] Confirm that the expected source files and processed datasets
    are present.
-   [x] Confirm all Gold row counts against the established QA results:
    -   PSA crash statistics: 7
    -   MMDA AADT observations: 79
    -   OSM road segments: 218,966
    -   OSM transport stops: 5,139
-   [x] Confirm the four staging views exist in `analytics`.
-   [x] Confirm the final mart tables exist in `analytics`.
    (`mart_annual_crash_trends`, `mart_aadt_traffic_comparison`,
    `mart_road_network_summary`, `mart_transport_stop_summary`)
-   [x] Reconcile mart totals and metrics against the appropriate Gold
    or staging data. (Enforced by the singular tests; citywide AADT
    tie-out: 2023 = 3,634,233 veh/day across MMDA tables 1-4.)
-   [x] Test reruns and confirm the pipeline behaves as expected.
    (dbt build twice, back-to-back: 64/64 both; PSA and MMDA loaders
    re-run: counts unchanged. Full-rerun guide:
    `docs/PIPELINE_RECOVERY.md`; one-click runner:
    `pipeline/run_pipeline.ps1`.)
-   [x] Record any source limitations, including the PSA API access
    issue and use of the available fallback data.
    (`docs/END_TO_END_VALIDATION.md` section 5; `README.md` "Known
    limitations")
-   [x] Record the reporting periods and geographic coverage of each
    dataset. (`docs/END_TO_END_VALIDATION.md` section 6.)

------------------------------------------------------------------------

## 3. Portfolio and project delivery

### Phase E --- Documentation

-   [x] Update the root `README.md` with the project purpose and
    business problem.
-   [x] Add a project architecture diagram. (ASCII diagram in
    `README.md`.)
-   [x] Document the technologies and their roles.
-   [x] Document the repository/folder structure.
-   [x] Document setup prerequisites and installation steps.
-   [x] Document Docker and PostgreSQL setup without exposing
    credentials.
-   [x] Document how to run each ingestion and transformation stage.
-   [x] Document dbt commands and model descriptions.
-   [x] Add data dictionaries for the Gold tables and marts.
-   [x] Document data quality checks and validation results.
    (`README.md` "Data quality", `docs/END_TO_END_VALIDATION.md`.)
-   [x] Document assumptions, limitations, and known issues.
-   [ ] Add screenshots of successful pipeline runs, pgAdmin tables, dbt
    tests, and lineage. (Manual captures.)
-   [x] Ensure `.env`, passwords, tokens, and other secrets are excluded
    from Git.

### Phase F --- Reporting / dashboard

-   [ ] Decide on the reporting tool and target audience.
    (Open decision: marts are BI-ready; `reporting/dashboard_queries.sql`
    provides the four labeled views for any connector.)
-   [x] Connect the reporting layer to approved `analytics` mart tables
    rather than rebuilding transformations in the dashboard.
    (`reporting/dashboard_queries.sql` reads the marts only.)
-   [x] Build an annual road crash trend view. (Query 1.)
-   [x] Build an AADT comparison view. (Queries 2 + 2b.)
-   [x] Build a road-network summary view. (Query 3.)
-   [x] Build a transport-stop summary view. (Query 4.)
-   [x] Clearly label reporting periods, units, source datasets, and
    limitations. (Inline in `reporting/dashboard_queries.sql`.)
-   [x] Validate dashboard figures against SQL query results.
    (All four queries verified live against the marts on 2026-12-20.)
-   [ ] Capture final dashboard screenshots. (Depends on the tool
    chosen above.)

### Phase G --- Automation and reproducibility

These tasks extend the project toward a more production-like workflow.
They should be completed after the core models and tests are stable.

-   [x] Create a repeatable run sequence for ingestion, Silver
    processing, Gold loading, and dbt.
    (`pipeline/run_pipeline.ps1`, options: `-SkipIngestion`,
    `-IncludeOsm`, `-SkipDbt`.)
-   [ ] Decide whether to use an orchestrator such as Apache Airflow or
    Prefect. (Deliberate decision deferred; the pipeline script is the
    current repeatable mechanism — see "What is NOT automated (yet)"
    in `docs/PIPELINE_RECOVERY.md`.)
-   [x] Automate dependencies and execution order between pipeline
    stages. (The runner stops at the first failing step.)
-   [x] Add logging and clear failure messages.
    (`logs/pipeline_<timestamp>.log` per run.)
-   [x] Define retry behavior for unreliable external sources.
    (Documented policy: re-run the step/pipeline manually; the OSM
    download is the only network-dependent stage and runs only with
    `-IncludeOsm`.)
-   [x] Add a basic run-status or audit record.
    (`logs/pipeline_steps.txt` + Bronze/Silver manifests +
    `dbt.log`.)
-   [x] Consider GitHub Actions for automated code checks and dbt
    validation. (`.github/workflows/dbt-validation.yml` runs
    `dbt build` against a clean PostGIS database on every push/PR.)
-   [x] Document how to recover from a failed run and safely rerun the
    pipeline. (`docs/PIPELINE_RECOVERY.md`.)

------------------------------------------------------------------------

## 4. Final GitHub portfolio checklist

-   [ ] Review the repository for temporary files, local exports, and
    unnecessary artifacts. (The three OSM debug PNGs at the root are
    still there; the dbt-init example models were removed from the
    project and database on 2026-12-20.)
-   [x] Confirm all required code and documentation are committed.
    (2026-12-20: committed the dbt project, marts, tests, pipeline
    runner, CI, docs and README.)
-   [x] Confirm `.env`, database credentials, and local secrets are not
    committed.
-   [x] Add a clear README overview and architecture diagram.
-   [x] Add setup and execution instructions that another developer can
    follow.
-   [ ] Add screenshots and sample outputs. (Manual captures; the
    sample query outputs are in `docs/END_TO_END_VALIDATION.md`.)
-   [ ] Run the documented workflow from a clean or reproducible
    environment where practical. (Runner + CI in place; a clean
    environment rebuild still to be executed.)
-   [x] Commit and push the final project changes to GitHub.
    (2026-12-20 commit of the core-project completion; later manual
    items remain to be committed.)
-   [ ] Review the GitHub repository as if evaluating it for a junior
    Data Engineer portfolio.

------------------------------------------------------------------------

## 5. Recommended order of execution

Follow this order to avoid building downstream work before its
dependencies are ready.

1.  [x] Inspect MMDA record classifications.
2.  [x] Build and validate the MMDA AADT traffic comparison mart.
3.  [x] Build and validate the OSM road network summary mart.
4.  [x] Build and validate the OSM transport-stop summary mart.
5.  [x] Add dbt tests for all marts.
6.  [x] Run the complete dbt model and test suite.
7.  [x] Generate and review dbt documentation and lineage.
8.  [x] Perform end-to-end reconciliation and rerun checks.
9.  [x] Update project documentation and architecture diagrams.
10. [ ] Build and validate the reporting dashboard.
    (Dashboard SQL is ready in `reporting/dashboard_queries.sql`;
    tool selection is the open item.)
11. [ ] Add orchestration and automation.
    (Pipeline runner, logging, audit record and CI are in place; the
    Airflow/Prefect decision remains open.)
12. [ ] Finalize and publish the GitHub portfolio.

------------------------------------------------------------------------

## 6. Important project rules

-   Do not modify validated Gold tables just to make a dbt test pass.
-   Do not treat negative MMDA growth as invalid; negative growth is a
    legitimate decline.
-   Do not combine MMDA detail records with subtotals or grand totals
    when calculating traffic totals.
-   Preserve source grain and document any aggregation.
-   Keep dbt staging and mart objects in the `analytics` schema; keep
    source Gold tables in the `gold` schema.
-   Keep credentials in `.env` or other secure local configuration,
    never in Git.
-   Verify command output and database results before marking a task
    complete.
-   Preserve existing project structure unless a change is necessary and
    explained.

## Definition of done

The core project is complete when the source-to-Gold pipelines are
reproducible, the dbt staging and marts are built and tested, the
results reconcile with their source data, and the project has clear
setup and architecture documentation.

The portfolio is presentation-ready when the reporting layer,
screenshots, GitHub README, and reproducible execution instructions are
also complete.

**Current next action (2026-12-21):** Core work, portfolio
screenshots, CI, the pipeline runner and the refreshed knowledge graph
are committed. Next: decide the Phase F reporting tool (or keep the
SQL views as the reporting layer), decide the orchestrator question
for Phase G, review the temporary artifacts (three OSM debug PNGs at
the root and the graphify AST cache under `graphify-out/cache/`), and
run the documented workflow from a clean environment.

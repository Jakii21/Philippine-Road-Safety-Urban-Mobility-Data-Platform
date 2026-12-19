# Database Schema and Tables --- Status Update

**Project:** Philippine Road Safety & Urban Mobility Data Platform\
**Status date:** 19 December 2026\
**Status:** Database foundation and Gold-layer table creation completed

## 1. Database environment

The project's PostgreSQL database is running in Docker using the
`postgis/postgis:16-3.5` image.

  Component                 Configuration            Status
  ------------------------- ------------------------ ------------------------
  Database                  `road_safety_dw`         Created and accessible
  Database user             `road_safety_user`       Configured
  PostgreSQL                Version 16               Running
  PostGIS                   Enabled                  Verified
  Docker container          `road_safety_postgres`   Healthy
  Database administration   pgAdmin 4                Connected

The database credentials are stored in the project's local `.env` file.
The `.env` file is excluded from Git so that credentials are not
committed to the repository.

## 2. Database schemas

The `gold` schema was created successfully to hold the project's
validated, integrated source-layer tables.

The PostGIS extension was enabled to support geographic data types and
spatial operations.

  -----------------------------------------------------------------------
  Schema / extension      Purpose                 Status
  ----------------------- ----------------------- -----------------------
  `gold`                  Stores validated        Created
                          warehouse tables used   
                          as the foundation for   
                          analytics               

  `analytics`             Planned schema for      Not yet created
                          dbt-generated           
                          analytical models       
  -----------------------------------------------------------------------

The `analytics` schema is planned for the dbt phase. It should remain
separate from `gold` so that transformations do not overwrite the
validated source-layer tables.

## 3. Gold tables created

Four tables were created successfully under the `gold` schema.

### 3.1 `gold.fact_crash_statistics`

**Source:** Philippine Statistics Authority (PSA) OpenSTAT\
**Grain:** One record per year and characteristic code.

Key columns include:

-   `crash_statistic_id` --- generated primary key
-   `year` --- reporting year
-   `characteristic_code` --- source characteristic identifier
-   `characteristic_label` --- description of the statistic
-   `crash_count` --- reported crash count
-   `source_dataset` and `source_file` --- source lineage
-   `loaded_at` --- load timestamp

Constraints include a primary key, nonnegative crash-count check, and
uniqueness on `(year, characteristic_code)`.

**Current loaded records:** 7, covering 2018--2024.

### 3.2 `gold.fact_aadt_observations`

**Source:** MMDA Annual Average Daily Traffic (AADT) report\
**Grain:** One record per extracted source-table observation, preserving
the original reporting structure.

Key columns include:

-   `aadt_observation_id` --- generated primary key
-   `source_table` and `table_description` --- source-table
    identification
-   `source_row` and `record_type` --- source row and reporting
    classification
-   `section`, `category`, `road_class`, and `thoroughfare`
-   `vehicle_type` and `vehicle_purpose`
-   `baseline_year` and `comparison_year`
-   `aadt_baseline` and `aadt_comparison`
-   `growth_volume` and `growth_percentage`
-   `source_file` and `loaded_at`

Constraints include a primary key and nonnegative checks on the AADT
baseline and comparison values. Negative growth values are permitted
because they represent traffic-volume declines.

**Current loaded records:** 79, representing all seven source tables.
Detail rows, subtotals, section totals, and grand totals are retained as
separate records.

### 3.3 `gold.dim_road_segment`

**Source:** OpenStreetMap (OSM)\
**Grain:** One record per OSM road feature.

Key columns include:

-   `road_segment_id` --- generated primary key
-   `osm_id` --- unique OSM identifier
-   `highway`, `name`, and `ref`
-   `lanes`, `oneway`, `surface`, and `maxspeed`
-   `geom` --- PostGIS geometry
-   `loaded_at` --- load timestamp

The geometry column uses `GEOMETRY(Geometry, 4326)`. Loaded road
features were verified as `LINESTRING` geometries with SRID 4326.

**Current loaded records:** 218,966.

### 3.4 `gold.dim_transport_stop`

**Source:** OpenStreetMap (OSM)\
**Grain:** One record per OSM transport-stop feature.

Key columns include:

-   `transport_stop_id` --- generated primary key
-   `osm_id` --- unique OSM identifier
-   `stop_kind`
-   `public_transport`
-   `name`
-   `geom` --- PostGIS geometry
-   `loaded_at` --- load timestamp

The geometry column uses `GEOMETRY(Geometry, 4326)`. Loaded
transport-stop features were verified as `POINT` geometries with SRID
4326.

**Current loaded records:** 5,139.

## 4. Indexes and constraints

Primary keys and source-specific uniqueness constraints were added to
the tables.

Additional indexes were created to support common filtering and spatial
queries:

-   Crash statistics: index on `year`.
-   AADT observations: indexes on `source_table`, `thoroughfare`, and
    `vehicle_type`.
-   Road segments: GiST spatial index on `geom`, plus an index on
    `highway`.
-   Transport stops: GiST spatial index on `geom`, plus an index on
    `stop_kind`.

The GiST indexes support spatial-query workloads using PostGIS.

## 5. Loading and verification status

The Silver-to-Gold loading scripts completed successfully for all three
source datasets.

  Gold table                        Expected records   Loaded records Status
  ------------------------------- ------------------ ---------------- ------------
  `gold.fact_crash_statistics`                     7                7 Passed
  `gold.fact_aadt_observations`                   79               79 Passed
  `gold.dim_road_segment`                    218,966          218,966 Passed
  `gold.dim_transport_stop`                    5,139            5,139 Passed
  **Total**                              **224,191**      **224,191** **Passed**

Additional quality checks confirmed:

-   PSA contains seven distinct reporting years, from 2018 through 2024,
    with no negative crash counts.
-   MMDA contains records from all seven source tables.
-   No negative AADT baseline or comparison values were found.
-   The 29 negative MMDA growth-volume values were retained as valid
    declines.
-   OSM road and transport-stop IDs are unique within their respective
    tables.
-   No null, empty, or invalid OSM geometries were found.
-   All loaded OSM geometries use SRID 4326.
-   Geographic extents were checked and are consistent with the Metro
    Manila vicinity.

## 6. Current status and next work

**Completed**

-   PostgreSQL and PostGIS database environment configured.
-   `gold` schema created.
-   Four Gold tables created with primary keys, constraints, and
    supporting indexes.
-   PSA, MMDA, and OSM Silver datasets loaded into their corresponding
    Gold tables.
-   Record counts and key data-quality checks verified.

**Next**

-   Initialize and configure the dbt Core project.
-   Configure dbt to connect to `road_safety_dw`.
-   Build analytical models in a separate `analytics` schema.
-   Add dbt data tests and model documentation.

## 7. Important modeling note

The four Gold tables represent different data grains and source
structures. PSA annual crash statistics, MMDA AADT observations, OSM
road segments, and OSM transport stops should not be joined
indiscriminately.

Future analytical models must define appropriate join keys and
geographic or temporal matching rules. In particular, spatial
relationships between crash statistics, traffic observations, roads, and
transport stops require explicit methodology and validation.

------------------------------------------------------------------------

**Overall status:** The PostgreSQL/PostGIS database foundation and
Gold-layer table creation and loading are complete. The next phase is
dbt-based analytical transformation; the `analytics` schema and dbt
models are not yet established.

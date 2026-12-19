-- Gold schema for the Philippine Road Safety & Urban Mobility Data Platform.
--
-- Reproduces, from a clean PostGIS database, the schema that the three
-- loaders in warehouse/loading/ were built and run against (verified against
-- the live gold schema on 2026-12-19, see docs/WAREHOUSE_LOADING_STATUS.md).
-- Safe to re-run: every object uses IF NOT EXISTS.
--
-- Apply with either:
--   python warehouse/ddl/apply_gold_ddl.py
--   psql -h localhost -p 5432 -U <user> -d <database> -f warehouse/ddl/001_create_gold_schema.sql
--
-- The file intentionally contains no transaction control; apply_gold_ddl.py
-- wraps it in a single transaction.

-- A freshly created database does not inherit the postgis extension from
-- the template; the postgis image only installs it into the default DB.
-- The official image user is a superuser, so this is safe to run here.
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE SCHEMA IF NOT EXISTS gold;

-- ---------------------------------------------------------
-- PSA: road crash statistics (2018-2024, one row per year)
-- Target of warehouse/loading/load_psa_crash_statistics.py.
-- uq_crash_year_characteristic is the conflict target of that
-- loader's INSERT ... ON CONFLICT upsert.
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS gold.fact_crash_statistics (
    crash_statistic_id   bigint      GENERATED ALWAYS AS IDENTITY,
    year                 smallint    NOT NULL,
    characteristic_code  varchar(50) NOT NULL,
    characteristic_label text        NOT NULL,
    crash_count          bigint      NOT NULL,

    CONSTRAINT fact_crash_statistics_pkey
        PRIMARY KEY (crash_statistic_id),
    CONSTRAINT uq_crash_year_characteristic
        UNIQUE (year, characteristic_code),
    CONSTRAINT fact_crash_statistics_crash_count_check
        CHECK (crash_count >= 0),

    source_dataset       text,
    source_file          text,
    loaded_at            timestamptz DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE gold.fact_crash_statistics IS
    'PSA OpenSTAT Table 17.9 aggregated road crash incidents, Metro Manila 2018-2024.';

CREATE INDEX IF NOT EXISTS idx_crash_statistics_year
    ON gold.fact_crash_statistics (year);

-- ---------------------------------------------------------
-- MMDA: AADT observations (Tables 1-7, 79 rows)
-- Target of warehouse/loading/load_mmda_aadt_observations.py.
-- Area/dimension attributes are nullable because each MMDA table
-- populates a different subset of them. The loader replaces all
-- rows transactionally, so no natural-key constraint is required.
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS gold.fact_aadt_observations (
    aadt_observation_id bigint        GENERATED ALWAYS AS IDENTITY,
    source_table        smallint      NOT NULL,
    table_description   text          NOT NULL,
    source_row          text,
    record_type         varchar(50),
    section             text,
    category            text,
    is_total            boolean       DEFAULT false,
    road_class          text,
    thoroughfare        text,
    vehicle_type        text,
    vehicle_purpose     text,
    baseline_year       smallint      NOT NULL,
    comparison_year     smallint      NOT NULL,
    aadt_baseline       bigint,
    aadt_comparison     bigint,
    growth_volume       bigint,
    growth_percentage   numeric(14,6),
    source_file         text,
    loaded_at           timestamptz   DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fact_aadt_observations_pkey
        PRIMARY KEY (aadt_observation_id),
    CONSTRAINT fact_addt_observation_addt_baseline_check
        CHECK (aadt_baseline >= 0),
    CONSTRAINT fact_addt_observation_addt_comparison_check
        CHECK (aadt_comparison >= 0)
);

COMMENT ON TABLE gold.fact_aadt_observations IS
    'MMDA AADT comparison observations from Tables 1-7 (2013/2017 baseline vs 2023).';

CREATE INDEX IF NOT EXISTS idx_aadt_source_table
    ON gold.fact_aadt_observations (source_table);

CREATE INDEX IF NOT EXISTS idx_aadt_thoroughfare
    ON gold.fact_aadt_observations (thoroughfare);

CREATE INDEX IF NOT EXISTS idx_aadt_vehicle_type
    ON gold.fact_aadt_observations (vehicle_type);

-- ---------------------------------------------------------
-- OSM: road segments (218,966 LineStrings in the live data)
-- Target of warehouse/loading/load_osm_dimensions.py.
-- Both OSM dimensions use a surrogate identity key plus a UNIQUE
-- constraint on the natural key osm_id. Geometry is generic
-- geometry(Geometry, 4326); the geometry type is verified by the
-- loader and the DDL apply script.
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS gold.dim_road_segment (
    road_segment_id bigint        GENERATED ALWAYS AS IDENTITY,
    osm_id          bigint        NOT NULL,
    highway         varchar(100),
    name            text,
    ref             text,
    lanes           numeric(5,2),
    oneway          text,
    surface         text,
    maxspeed        text,
    geom            geometry(Geometry, 4326),
    loaded_at       timestamptz   DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT dim_road_segment_pkey
        PRIMARY KEY (road_segment_id),
    CONSTRAINT dim_road_segment_osm_id_key
        UNIQUE (osm_id)
);

COMMENT ON TABLE gold.dim_road_segment IS
    'OpenStreetMap highway=* ways intersecting the Metro Manila study bbox.';

CREATE INDEX IF NOT EXISTS idx_road_segment_geom
    ON gold.dim_road_segment USING GIST (geom);

CREATE INDEX IF NOT EXISTS idx_road_segment_highway
    ON gold.dim_road_segment (highway);

-- ---------------------------------------------------------
-- OSM: public transport stops (5,139 Points in the live data)
-- Target of warehouse/loading/load_osm_dimensions.py.
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS gold.dim_transport_stop (
    transport_stop_id bigint        GENERATED ALWAYS AS IDENTITY,
    osm_id            bigint        NOT NULL,
    stop_kind         varchar(100),
    public_transport  varchar(100),
    name              text,
    geom              geometry(Geometry, 4326),
    loaded_at         timestamptz   DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT dim_transport_stop_pkey
        PRIMARY KEY (transport_stop_id),
    CONSTRAINT dim_transport_stop_osm_id_key
        UNIQUE (osm_id)
);

COMMENT ON TABLE gold.dim_transport_stop IS
    'OpenStreetMap public transport stop nodes inside the Metro Manila study bbox.';

CREATE INDEX IF NOT EXISTS idx_transport_stop_geom
    ON gold.dim_transport_stop USING GIST (geom);

CREATE INDEX IF NOT EXISTS idx_transport_stop_kind
    ON gold.dim_transport_stop (stop_kind);

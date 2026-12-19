-- Dashboard queries for the Philippine Road Safety & Urban Mobility
-- Data Platform.
--
-- Connect your BI tool (Superset, Metabase, Power BI, Tableau, or plain
-- SQL) to the PostgreSQL instance and run these against the validated
-- mart tables. Do NOT rebuild the transformations here — the marts
-- carry the logic, labels and data-quality tests.
--
-- Label every chart with: reporting period, units, source dataset, and
-- the limitations listed in README.md "Known limitations".

-- 1. Annual road crash trend
--    Period: 2018-2024, Metro Manila. Unit: crash incidents/year.
--    Source: PSA OpenSTAT Table 17.9 (MMARAS origin), via
--    gold.fact_crash_statistics. First year has no YoY values.
SELECT
    year,
    characteristic_code,
    characteristic_label,
    crash_count,
    previous_year_crash_count,
    year_over_year_change,
    year_over_year_change_pct
FROM analytics.mart_annual_crash_trends
ORDER BY characteristic_code, year;

-- 2. AADT traffic comparison
--    Period: 2013 (or 2017 for MMDA Table 4) to 2023.
--    Unit: vehicles/day. Negative growth = traffic decline (valid).
--    Additivity rules:
--      * citywide totals -> is_citywide_total = TRUE only,
--      * detail-only sums -> additive_safe = TRUE,
--      * never combine additive-safe rows with aggregate rows.
--    Source: MMDA AADT report, Tables 1-7.
SELECT
    source_table,
    table_description,
    record_type,
    record_level,
    additive_safe,
    is_citywide_total,
    section,
    category,
    road_class,
    thoroughfare,
    vehicle_type,
    vehicle_purpose,
    baseline_year,
    comparison_year,
    aadt_baseline,
    aadt_comparison,
    growth_volume,
    growth_percentage
FROM analytics.mart_aadt_traffic_comparison
ORDER BY source_table, is_total DESC, source_row;

-- 2b. Citywide headline numbers (grand_total rows only)
SELECT
    source_table,
    table_description,
    baseline_year,
    comparison_year,
    aadt_baseline,
    aadt_comparison,
    growth_volume,
    growth_percentage
FROM analytics.mart_aadt_traffic_comparison
WHERE is_citywide_total
ORDER BY source_table;

-- 3. Road network summary
--    Period: OSM extract at ingestion time (per-row loaded_at).
--    Unit: road-segment counts and lane statistics.
--    Missing attributes are reported as coverage percentages, not
--    silently dropped.
SELECT
    highway,
    oneway_class,
    segment_count,
    named_segment_count,
    missing_surface_count,
    missing_lanes_count,
    min_lanes,
    max_lanes,
    avg_lanes,
    surface_coverage_pct,
    lanes_coverage_pct,
    share_of_network_pct
FROM analytics.mart_road_network_summary
ORDER BY segment_count DESC;

-- 4. Transport-stop summary
--    Period: OSM extract at ingestion time.
--    Unit: stop counts by stop kind and public-transport tag.
--    'not_set' = tag absent (kept, not discarded).
SELECT
    stop_kind,
    public_transport_class,
    stop_count,
    named_stop_count,
    missing_public_transport_count,
    multi_value_public_transport_count,
    share_of_stops_pct
FROM analytics.mart_transport_stop_summary
ORDER BY stop_count DESC;

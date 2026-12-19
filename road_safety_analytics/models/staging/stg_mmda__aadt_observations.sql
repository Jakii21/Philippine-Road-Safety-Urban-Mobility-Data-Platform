{{ config(materialized='view') }}

SELECT
    aadt_observation_id,
    source_table,
    table_description,
    source_row,
    record_type,
    section,
    category,
    is_total,
    road_class,
    thoroughfare,
    vehicle_type,
    vehicle_purpose,
    baseline_year,
    comparison_year,
    aadt_baseline,
    aadt_comparison,
    growth_volume,
    growth_percentage,
    source_file,
    loaded_at
FROM {{ source('gold', 'fact_aadt_observations') }}

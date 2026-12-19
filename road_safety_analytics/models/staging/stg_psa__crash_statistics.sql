{{ config(materialized='view') }}

SELECT
    crash_statistic_id,
    year,
    characteristic_code,
    characteristic_label,
    crash_count,
    source_dataset,
    source_file,
    loaded_at
FROM {{ source('gold', 'fact_crash_statistics') }}


{{ config(materialized='table') }}

WITH annual_crashes AS (

    SELECT
        year,
        characteristic_code,
        characteristic_label,
        crash_count
    FROM {{ ref('stg_psa__crash_statistics') }}

),

crash_trends AS (

    SELECT
        year,
        characteristic_code,
        characteristic_label,
        crash_count,

        LAG(crash_count) OVER (
            PARTITION BY characteristic_code
            ORDER BY year
        ) AS previous_year_crash_count

    FROM annual_crashes

)

SELECT
    year,
    characteristic_code,
    characteristic_label,
    crash_count,
    previous_year_crash_count,

    crash_count - previous_year_crash_count
        AS year_over_year_change,

    ROUND(
        100.0 * (crash_count - previous_year_crash_count)
        / NULLIF(previous_year_crash_count, 0),
        2
    ) AS year_over_year_change_pct

FROM crash_trends
ORDER BY year

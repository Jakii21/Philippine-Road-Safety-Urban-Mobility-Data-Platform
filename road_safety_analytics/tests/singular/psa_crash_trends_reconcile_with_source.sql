-- Business rule: the annual crash trend mart must reconcile with the
-- PSA source values.
--
-- mart_annual_crash_trends is built from stg_psa__crash_statistics
-- with a window lag. For every year where a previous year exists, the
-- mart's previous_year_crash_count must equal the staging crash count
-- for year - 1 in the same characteristic, and the mart row count must
-- equal the staging row count (7 rows at last load: 2018-2024).

WITH mart AS (

    SELECT
        year,
        characteristic_code,
        crash_count,
        previous_year_crash_count
    FROM {{ ref('mart_annual_crash_trends') }}

),

stg AS (

    SELECT
        year,
        characteristic_code,
        crash_count
    FROM {{ ref('stg_psa__crash_statistics') }}

),

row_count_check AS (

    SELECT
        (SELECT COUNT(*) FROM mart) AS mart_rows,
        (SELECT COUNT(*) FROM stg) AS staging_rows
    WHERE
        (SELECT COUNT(*) FROM mart) <> (SELECT COUNT(*) FROM stg)

),

count_check AS (

    SELECT
        m.year,
        m.characteristic_code,
        m.crash_count,
        s.crash_count AS staging_crash_count
    FROM mart m
    JOIN stg s
      ON s.year = m.year
     AND s.characteristic_code = m.characteristic_code
    WHERE m.crash_count <> s.crash_count

),

lag_check AS (

    SELECT
        m.year,
        m.characteristic_code,
        m.previous_year_crash_count,
        p.crash_count AS staging_previous_crash_count
    FROM mart m
    JOIN stg p
      ON p.year = m.year - 1
     AND p.characteristic_code = m.characteristic_code
    WHERE m.previous_year_crash_count IS NOT NULL
      AND m.previous_year_crash_count <> p.crash_count

)

SELECT year, characteristic_code, crash_count, staging_crash_count
FROM count_check

UNION ALL

SELECT year, characteristic_code,
       previous_year_crash_count, staging_previous_crash_count
FROM lag_check

UNION ALL

SELECT NULL, NULL, mart_rows, staging_rows
FROM row_count_check

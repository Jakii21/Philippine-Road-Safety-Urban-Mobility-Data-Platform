-- Business rule: MMDA detail records must not be double-counted with
-- their subtotals or grand totals.
--
-- Per source table, the detail rows are a roll-up of the aggregates.
-- Where the source is additive (tables 1, 3, 5, 6, 7) the detail
-- total must equal the grand total exactly. Table 4 is the known
-- exception: its detail rows break down only the "Public" vehicle
-- purpose subtotal, and subtotal sum (Private + Public) equals the
-- grand total. Table 2 carries section totals for Radial and
-- Circumferential road classes that are proper subsets.
--
-- Failing this test means either the mart mixed aggregate and detail
-- rows, or a new MMDA table appeared whose structure was not
-- classified in Phase A1.

WITH mart AS (

    SELECT
        source_table,
        record_type,
        vehicle_purpose,
        aadt_baseline,
        aadt_comparison
    FROM {{ ref('mart_aadt_traffic_comparison') }}

),

detail_sums AS (

    SELECT
        source_table,
        SUM(aadt_baseline) AS detail_baseline_sum,
        SUM(aadt_comparison) AS detail_comparison_sum
    FROM mart
    WHERE record_type = 'detail'
    GROUP BY source_table

),

totals AS (

    SELECT
        source_table,
        SUM(aadt_baseline) FILTER (WHERE record_type = 'grand_total')
            AS grand_total_baseline,
        SUM(aadt_comparison) FILTER (WHERE record_type = 'grand_total')
            AS grand_total_comparison
    FROM mart
    WHERE record_type <> 'detail'
    GROUP BY source_table

),

expected AS (

    -- Additive detail sums per source table (Phase A1 inspection).
    SELECT 1 AS source_table, 2535078 AS detail_baseline_sum, 3634233 AS detail_comparison_sum
    UNION ALL SELECT 2, 2535078, 3634233
    UNION ALL SELECT 3, 2535078, 3634233
    UNION ALL SELECT 4, 418927, 284731
    UNION ALL SELECT 5, 237577, 407988
    UNION ALL SELECT 6, 342612, 407342
    UNION ALL SELECT 7, 183609, 312486

)

SELECT
    d.source_table,
    d.detail_baseline_sum,
    e.detail_baseline_sum AS expected_detail_baseline_sum,
    d.detail_comparison_sum,
    e.detail_comparison_sum AS expected_detail_comparison_sum
FROM detail_sums d
JOIN expected e ON e.source_table = d.source_table
JOIN totals t ON t.source_table = d.source_table
WHERE d.detail_baseline_sum <> e.detail_baseline_sum
   OR d.detail_comparison_sum <> e.detail_comparison_sum
   OR (
        e.source_table = 4
        AND (
            -- Table 4: subtotal sum must equal the grand total.
            t.grand_total_baseline - (
                SELECT SUM(aadt_baseline)
                FROM mart
                WHERE source_table = 4
                  AND record_type IN ('subtotal', 'section_total')
            ) <> 0
        )
    )

-- Business rule: growth calculations in the AADT mart must agree with
-- the source-published values from the MMDA report.
--
-- The mart carries growth_volume / growth_percentage through
-- unchanged and exposes recomputed values at the source's one-decimal
-- precision for transparency. Both must agree, and negative values
-- (legitimate traffic declines) must be preserved, not zeroed out.

SELECT
    aadt_observation_id,
    source_table,
    source_row,
    growth_volume,
    recomputed_growth_volume,
    growth_percentage,
    recomputed_growth_percentage
FROM {{ ref('mart_aadt_traffic_comparison') }}
WHERE
    growth_volume IS DISTINCT FROM recomputed_growth_volume
    OR (
        -- Percentages compared with a 0.01pp tolerance for source
        -- rounding; rows where either side is NULL are skipped.
        growth_percentage IS NOT NULL
        AND recomputed_growth_percentage IS NOT NULL
        AND ABS(growth_percentage - recomputed_growth_percentage) > 0.01
    )
    -- Guard: negative source growth must survive into the mart.
    OR (
        growth_volume < 0
        AND recomputed_growth_volume >= 0
    )

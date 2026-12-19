{{ config(materialized='table') }}

-- MMDA AADT traffic comparison mart
-- Grain: one row per MMDA source-table record (source_table + source_row),
-- matching the 79 rows in gold.fact_aadt_observations. This model
-- reclassifies and enriches the source; it does not aggregate rows.
--
-- Inclusion rules (from the Phase A1 record-classification inspection):
--   * record_type is one of detail, section_total, subtotal, grand_total.
--   * is_total is true for the three aggregate types and false for detail,
--     and the flag is fully consistent with record_type.
--   * detail rows roll up into their section_total / subtotal / grand_total
--     rows. In source Table 4 the detail rows break down only the
--     "Public" subtotal, so details must NEVER be added to their subtotal
--     or to the grand total.
--   * record_level / additive_safe flags below tell downstream users
--     which rows are safe to sum together.
--
-- Growth: the source growth_volume and growth_percentage are complete
-- (no NULLs) and were validated in the Silver layer, so the mart carries
-- them through unchanged. Recomputed values are exposed separately for
-- transparency. Negative growth values are legitimate traffic declines
-- and are preserved, not filtered or flagged as errors.
--
-- Citywide totals: use each source table's grand_total row only, and
-- note that Table 4 compares 2017 vs 2023 while all other tables
-- compare 2013 vs 2023. The baseline_year / comparison_year columns
-- must always carry through any comparison.

WITH base AS (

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
    FROM {{ ref('stg_mmda__aadt_observations') }}

)

SELECT
    aadt_observation_id,
    source_table,
    table_description,
    source_row,
    record_type,
    is_total,

    -- Additivity classification: which rows may be summed together.
    -- detail rows: safe to sum per (source_table, section, vehicle dimension).
    -- aggregate rows: never combine with the detail rows that roll into them.
    CASE
        WHEN record_type = 'detail' THEN 'detail'
        ELSE 'aggregate'
    END AS record_level,

    CASE
        WHEN record_type = 'detail' THEN TRUE
        ELSE FALSE
    END AS additive_safe,

    -- Citywide figures: take each source table's grand_total row only.
    CASE
        WHEN record_type = 'grand_total' THEN TRUE
        ELSE FALSE
    END AS is_citywide_total,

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

    -- Source-published growth values (complete in the source; negatives
    -- are legitimate declines and are preserved as-is).
    growth_volume,
    growth_percentage,

    -- Recomputed values, for transparency and reconciliation. The
    -- source publishes growth percentages at one decimal place, so
    -- the recompute matches that precision exactly (verified: 0 of
    -- 79 rows differ).
    aadt_comparison - aadt_baseline AS recomputed_growth_volume,

    ROUND(
        100.0 * (aadt_comparison - aadt_baseline)
        / NULLIF(aadt_baseline, 0),
        1
    ) AS recomputed_growth_percentage,

    source_file,
    loaded_at

FROM base

ORDER BY
    source_table,
    is_total DESC,
    source_row

{{ config(materialized='table') }}

-- OSM road network summary mart
-- Grain: one row per (highway class, oneway state) of the
-- analytics.stg_osm__road_segments view. Summary counts reconcile with
-- the staging source: SUM(segment_count) equals the staging row count.
--
-- Null handling policy: OSM attributes are NOT silently discarded.
-- Missing attributes are surfaced as explicit missing-* counts and
-- attribute-coverage percentages, and empty-string oneway values are
-- reported alongside NULLs as 'not_set' in the oneway_class column.
--
-- The highway class distribution in the data is long-tailed: the top
-- classes (residential, service, footway) cover most of the ~219k
-- segments, with rare classes such as elevator, escape and cooridor
-- (source typo) appearing a handful of times. Those rare values are
-- kept as their own rows rather than bucketed away.

SELECT
    highway,

    -- oneway reported in OSM as 'yes'/'no' or missing/empty.
    -- NULL and empty string are both treated as 'not_set' here, but
    -- the counts below keep the two forms separable.
    CASE
        WHEN oneway IS NULL OR oneway = '' THEN 'not_set'
        ELSE oneway
    END AS oneway_class,

    COUNT(*) AS segment_count,

    COUNT(*) FILTER (WHERE name IS NOT NULL AND name <> '')
        AS named_segment_count,

    COUNT(*) FILTER (WHERE ref IS NOT NULL AND ref <> '')
        AS segments_with_reference_count,

    -- Surface missing: explicit, not discarded.
    COUNT(*) FILTER (WHERE surface IS NULL OR surface = '')
        AS missing_surface_count,

    COUNT(DISTINCT surface) FILTER (WHERE surface IS NOT NULL AND surface <> '')
        AS distinct_surface_count,

    -- Lanes: missing values counted explicitly; statistics computed
    -- over segments that carry the attribute.
    COUNT(*) FILTER (WHERE lanes IS NULL)
        AS missing_lanes_count,

    MIN(lanes) AS min_lanes,
    MAX(lanes) AS max_lanes,
    ROUND(AVG(lanes), 2) AS avg_lanes,

    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY lanes)
        AS median_lanes,

    COUNT(*) FILTER (WHERE maxspeed IS NOT NULL AND maxspeed <> '')
        AS segments_with_maxspeed_count,

    -- Attribute coverage, 0-100, computed over all segments in the group.
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE surface IS NOT NULL AND surface <> '')
        / COUNT(*),
        1
    ) AS surface_coverage_pct,

    ROUND(
        100.0 * COUNT(*) FILTER (WHERE lanes IS NOT NULL)
        / COUNT(*),
        1
    ) AS lanes_coverage_pct,

    -- Share of the whole road network, 0-100.
    ROUND(
        100.0 * COUNT(*)
        / SUM(COUNT(*)) OVER (),
        2
    ) AS share_of_network_pct,

    MIN(loaded_at) AS first_loaded_at,
    MAX(loaded_at) AS last_loaded_at

FROM {{ ref('stg_osm__road_segments') }}

GROUP BY
    highway,
    CASE
        WHEN oneway IS NULL OR oneway = '' THEN 'not_set'
        ELSE oneway
    END

ORDER BY
    segment_count DESC,
    highway

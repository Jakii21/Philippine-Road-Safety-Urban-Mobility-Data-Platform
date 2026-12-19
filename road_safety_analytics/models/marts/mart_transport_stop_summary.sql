{{ config(materialized='table') }}

-- OSM transport-stop summary mart
-- Grain: one row per (stop_kind, public_transport class) of the
-- analytics.stg_osm__transport_stops view. Summary counts reconcile
-- with the staging source: SUM(stop_count) equals the staging row
-- count (5,139 stops at last load).
--
-- stop_kind is a descriptive tag string that captures how the stop was
-- mapped, e.g. 'highway=bus_stop', 'public_transport=stop_position',
-- 'amenity=bus_station', 'railway=station'.
-- public_transport is a semicolon-separated multi-value OSM tag
-- (e.g. 'platform;stop_position'); values are kept verbatim and not
-- split, to preserve the source grain.
--
-- Missing-attribute policy: stops without a public_transport tag are
-- explicitly classified as 'not_set' rather than discarded, and the
-- missing_public_transport_count makes that population countable.

SELECT
    stop_kind,

    CASE
        WHEN public_transport IS NULL OR public_transport = ''
            THEN 'not_set'
        ELSE public_transport
    END AS public_transport_class,

    COUNT(*) AS stop_count,

    COUNT(*) FILTER (WHERE name IS NOT NULL AND name <> '')
        AS named_stop_count,

    COUNT(*) FILTER (WHERE public_transport IS NULL OR public_transport = '')
        AS missing_public_transport_count,

    -- Multi-value OSM tag: count rows carrying more than one value.
    COUNT(*) FILTER (
        WHERE public_transport LIKE '%;%'
    ) AS multi_value_public_transport_count,

    -- Share of all transport stops, 0-100.
    ROUND(
        100.0 * COUNT(*)
        / SUM(COUNT(*)) OVER (),
        2
    ) AS share_of_stops_pct,

    MIN(loaded_at) AS first_loaded_at,
    MAX(loaded_at) AS last_loaded_at

FROM {{ ref('stg_osm__transport_stops') }}

GROUP BY
    stop_kind,
    CASE
        WHEN public_transport IS NULL OR public_transport = ''
            THEN 'not_set'
        ELSE public_transport
    END

ORDER BY
    stop_count DESC,
    stop_kind

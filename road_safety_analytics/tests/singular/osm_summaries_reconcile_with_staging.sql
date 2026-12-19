-- Business rule: the OSM summary marts must reconcile with their
-- staging sources.
--
-- mart_road_network_summary: SUM(segment_count) equals the staging
-- row count, and every staging segment is accounted for by exactly
-- one group.
--
-- mart_transport_stop_summary: SUM(stop_count) equals the staging row
-- count, and every staging stop is accounted for by exactly one
-- group.
--
-- Any mismatch means a staging row's attribute values no longer map
-- into the mart's groups (e.g. a new highway class appeared) or the
-- mart silently dropped rows.

WITH road_check AS (

    SELECT
        (SELECT COUNT(*) FROM {{ ref('stg_osm__road_segments') }})
            AS staging_segments,
        (SELECT SUM(segment_count)
         FROM {{ ref('mart_road_network_summary') }})
            AS mart_segments

),

stop_check AS (

    SELECT
        (SELECT COUNT(*) FROM {{ ref('stg_osm__transport_stops') }})
            AS staging_stops,
        (SELECT SUM(stop_count)
         FROM {{ ref('mart_transport_stop_summary') }})
            AS mart_stops

),

road_result AS (

    SELECT
        'road_network_summary' AS mart,
        staging_segments,
        mart_segments
    FROM road_check
    WHERE staging_segments <> mart_segments

),

stop_result AS (

    SELECT
        'transport_stop_summary' AS mart,
        staging_stops AS staging_rows,
        mart_stops AS mart_rows
    FROM stop_check
    WHERE staging_stops <> mart_stops

)

SELECT mart, staging_segments AS staging_rows, mart_segments AS mart_rows
FROM road_result
UNION ALL
SELECT * FROM stop_result

-- Business rule: every percentage column in the OSM summary marts is
-- computed as 100 * part / whole and must lie within [0, 100].
-- Covers surface_coverage_pct, lanes_coverage_pct,
-- share_of_network_pct and share_of_stops_pct.

SELECT
    'road_network_summary' AS mart,
    'surface_coverage_pct' AS column_name,
    surface_coverage_pct AS value
FROM {{ ref('mart_road_network_summary') }}
WHERE surface_coverage_pct < 0 OR surface_coverage_pct > 100

UNION ALL

SELECT
    'road_network_summary' AS mart,
    'lanes_coverage_pct' AS column_name,
    lanes_coverage_pct AS value
FROM {{ ref('mart_road_network_summary') }}
WHERE lanes_coverage_pct < 0 OR lanes_coverage_pct > 100

UNION ALL

SELECT
    'road_network_summary' AS mart,
    'share_of_network_pct' AS column_name,
    share_of_network_pct AS value
FROM {{ ref('mart_road_network_summary') }}
WHERE share_of_network_pct < 0 OR share_of_network_pct > 100

UNION ALL

SELECT
    'transport_stop_summary' AS mart,
    'share_of_stops_pct' AS column_name,
    share_of_stops_pct AS value
FROM {{ ref('mart_transport_stop_summary') }}
WHERE share_of_stops_pct < 0 OR share_of_stops_pct > 100

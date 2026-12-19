-- Business rule: the OSM summary marts are aggregate views whose grain
-- is (highway, oneway_class) for road segments and
-- (stop_kind, public_transport_class) for transport stops.
-- Each grain combination must appear exactly once. A duplicate means
-- the mart was altered to introduce a finer grain without declaring
-- it; a missing combination is caught by the reconciliation test.

SELECT
    'road_network_summary' AS mart,
    highway AS grain_key_1,
    oneway_class AS grain_key_2,
    COUNT(*) AS row_count
FROM {{ ref('mart_road_network_summary') }}
GROUP BY highway, oneway_class
HAVING COUNT(*) > 1

UNION ALL

SELECT
    'transport_stop_summary' AS mart,
    stop_kind,
    public_transport_class,
    COUNT(*)
FROM {{ ref('mart_transport_stop_summary') }}
GROUP BY stop_kind, public_transport_class
HAVING COUNT(*) > 1

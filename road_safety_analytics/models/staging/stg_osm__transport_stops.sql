{{ config(materialized='view') }}

SELECT
    transport_stop_id,
    osm_id,
    stop_kind,
    public_transport,
    name,
    geom,
    loaded_at
FROM {{ source('gold', 'dim_transport_stop') }}

{{ config(materialized='view') }}

SELECT
    road_segment_id,
    osm_id,
    highway,
    name,
    ref,
    lanes,
    oneway,
    surface,
    maxspeed,
    geom,
    loaded_at
FROM {{ source('gold', 'dim_road_segment') }}

"""API endpoints backed by the validated reporting layer.

All query shapes mirror reporting/dashboard_queries.sql. The only query that
reads outside analytics.mart_* is the approved read-only surface distribution
aggregate over gold.dim_road_segment; no Gold data is modified.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from flask import Blueprint, current_app, jsonify

from ..db import DatabaseUnavailable, fetch_all, fetch_one

api_bp = Blueprint("api", __name__, url_prefix="/api")

LIMITATIONS = (
    "PSA OpenSTAT used an available fallback dataset (HTTP 525 from the live API); "
    "MMDA growth is measured against 2013 (2017 for Table 4) only; "
    "OSM attribute coverage is partial; crash data has no location geometry."
)

# 1 / KPI overview — derived from the four validated marts, never summed across
# AADT record types.
OVERVIEW_SQL = """
SELECT
    (SELECT year FROM analytics.mart_annual_crash_trends ORDER BY year DESC LIMIT 1)
        AS latest_crash_year,
    (SELECT crash_count FROM analytics.mart_annual_crash_trends ORDER BY year DESC LIMIT 1)
        AS latest_crash_count,
    (SELECT year_over_year_change_pct FROM analytics.mart_annual_crash_trends
     ORDER BY year DESC LIMIT 1) AS crash_yoy_pct,
    (SELECT COALESCE(SUM(segment_count), 0) FROM analytics.mart_road_network_summary)
        AS road_segments,
    (SELECT COALESCE(SUM(stop_count), 0) FROM analytics.mart_transport_stop_summary)
        AS transport_stops,
    (SELECT COUNT(*) FROM analytics.mart_aadt_traffic_comparison)
        AS aadt_source_records,
    (SELECT aadt_comparison FROM analytics.mart_aadt_traffic_comparison
     WHERE is_citywide_total AND source_table = 1) AS citywide_aadt_comparison,
    (SELECT growth_percentage FROM analytics.mart_aadt_traffic_comparison
     WHERE is_citywide_total AND source_table = 1) AS citywide_aadt_growth_pct,
    (SELECT baseline_year FROM analytics.mart_aadt_traffic_comparison
     WHERE is_citywide_total AND source_table = 1) AS citywide_aadt_baseline_year,
    (SELECT comparison_year FROM analytics.mart_aadt_traffic_comparison
     WHERE is_citywide_total AND source_table = 1) AS citywide_aadt_comparison_year,
    (SELECT MIN(year) FROM analytics.mart_annual_crash_trends) AS crash_period_start,
    (SELECT MAX(year) FROM analytics.mart_annual_crash_trends) AS crash_period_end,
    (SELECT MAX(last_loaded_at) FROM analytics.mart_road_network_summary) AS osm_loaded_at
"""

# reporting/dashboard_queries.sql — query 1
CRASH_TRENDS_SQL = """
SELECT
    year,
    characteristic_code,
    characteristic_label,
    crash_count,
    previous_year_crash_count,
    year_over_year_change,
    year_over_year_change_pct
FROM analytics.mart_annual_crash_trends
ORDER BY characteristic_code, year
"""

# reporting/dashboard_queries.sql — query 2
AADT_ROWS_SQL = """
SELECT
    source_table,
    table_description,
    record_type,
    record_level,
    additive_safe,
    is_citywide_total,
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
    growth_volume,
    growth_percentage
FROM analytics.mart_aadt_traffic_comparison
ORDER BY source_table, is_total DESC, source_row
"""

# reporting/dashboard_queries.sql — query 2b
AADT_CITYWIDE_SQL = """
SELECT
    source_table,
    table_description,
    baseline_year,
    comparison_year,
    aadt_baseline,
    aadt_comparison,
    growth_volume,
    growth_percentage
FROM analytics.mart_aadt_traffic_comparison
WHERE is_citywide_total
ORDER BY source_table
"""

AADT_TABLES_SQL = """
SELECT DISTINCT ON (source_table)
    source_table,
    table_description,
    baseline_year,
    comparison_year
FROM analytics.mart_aadt_traffic_comparison
ORDER BY source_table, source_row
"""

# reporting/dashboard_queries.sql — query 3
ROAD_NETWORK_SQL = """
SELECT
    highway,
    oneway_class,
    segment_count,
    named_segment_count,
    missing_surface_count,
    missing_lanes_count,
    min_lanes,
    max_lanes,
    avg_lanes,
    surface_coverage_pct,
    lanes_coverage_pct,
    share_of_network_pct
FROM analytics.mart_road_network_summary
ORDER BY segment_count DESC
"""

# Approved read-only aggregate over Gold; the mart has no surface category column.
SURFACE_DISTRIBUTION_SQL = """
SELECT
    CASE WHEN surface IS NULL OR surface = '' THEN 'not_set' ELSE surface END AS surface,
    COUNT(*) AS segment_count,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS share_of_network_pct
FROM gold.dim_road_segment
GROUP BY CASE WHEN surface IS NULL OR surface = '' THEN 'not_set' ELSE surface END
ORDER BY segment_count DESC, surface
"""

# reporting/dashboard_queries.sql — query 4
TRANSPORT_STOPS_SQL = """
SELECT
    stop_kind,
    public_transport_class,
    stop_count,
    named_stop_count,
    missing_public_transport_count,
    multi_value_public_transport_count,
    share_of_stops_pct
FROM analytics.mart_transport_stop_summary
ORDER BY stop_count DESC
"""


def _settings() -> Any:
    return current_app.config["SETTINGS"]


def _error(exc: DatabaseUnavailable):
    return (
        jsonify(
            {
                "error": (
                    "Database unavailable. Start PostgreSQL (docker compose up -d) "
                    "and verify the credentials in .env."
                )
            }
        ),
        503,
    )


def _group_sums(
    rows: list[dict[str, Any]], key: str, value: str = "segment_count"
) -> dict[str, int]:
    totals: dict[str, int] = defaultdict(int)
    for row in rows:
        totals[str(row[key])] += int(row.get(value) or 0)
    return dict(totals)


def _as_share_rows(
    grouped: dict[str, int], total: int, label_key: str
) -> list[dict[str, Any]]:
    return [
        {
            label_key: label,
            "count": count,
            "share_pct": round(100.0 * count / total, 2) if total else 0.0,
        }
        for label, count in sorted(grouped.items(), key=lambda item: (-item[1], item[0]))
    ]


@api_bp.get("/overview")
def overview():
    try:
        row = fetch_one(_settings(), OVERVIEW_SQL) or {}
    except DatabaseUnavailable as exc:
        return _error(exc)
    return jsonify(
        {
            "kpis": {
                "latest_crash_year": row.get("latest_crash_year"),
                "latest_crash_count": row.get("latest_crash_count"),
                "crash_yoy_pct": row.get("crash_yoy_pct"),
                "road_segments": row.get("road_segments"),
                "transport_stops": row.get("transport_stops"),
                "aadt_source_records": row.get("aadt_source_records"),
                "citywide_aadt_comparison": row.get("citywide_aadt_comparison"),
                "citywide_aadt_growth_pct": row.get("citywide_aadt_growth_pct"),
                "citywide_aadt_baseline_year": row.get("citywide_aadt_baseline_year"),
                "citywide_aadt_comparison_year": row.get("citywide_aadt_comparison_year"),
            },
            "reporting_periods": {
                "crashes": {
                    "start": row.get("crash_period_start"),
                    "end": row.get("crash_period_end"),
                    "unit": "crash incidents/year",
                },
                "aadt": "2013/2017 to 2023",
                "osm": "OSM extract at ingestion time",
            },
            "sources": [
                "PSA OpenSTAT Table 17.9 (MMARAS origin)",
                "MMDA AADT Report, Tables 1-7",
                "OpenStreetMap (Geofabrik Philippines extract)",
            ],
            "osm_loaded_at": row.get("osm_loaded_at"),
            "meta": {"limitations": LIMITATIONS},
        }
    )


@api_bp.get("/crash-trends")
def crash_trends():
    try:
        rows = fetch_all(_settings(), CRASH_TRENDS_SQL)
    except DatabaseUnavailable as exc:
        return _error(exc)
    first = rows[0] if rows else {}
    return jsonify(
        {
            "characteristic": {
                "code": first.get("characteristic_code"),
                "label": first.get("characteristic_label"),
            },
            "period": {
                "start": min((r["year"] for r in rows), default=None),
                "end": max((r["year"] for r in rows), default=None),
            },
            "meta": {
                "unit": "crash incidents/year",
                "source": "PSA OpenSTAT Table 17.9 via gold.fact_crash_statistics",
                "note": "First year has no year-over-year values.",
                "limitations": LIMITATIONS,
            },
            "rows": rows,
        }
    )


@api_bp.get("/aadt-comparison")
def aadt_comparison():
    settings = _settings()
    try:
        rows = fetch_all(settings, AADT_ROWS_SQL)
        citywide = fetch_all(settings, AADT_CITYWIDE_SQL)
        tables = fetch_all(settings, AADT_TABLES_SQL)
    except DatabaseUnavailable as exc:
        return _error(exc)
    return jsonify(
        {
            "meta": {
                "unit": "vehicles/day",
                "source": "MMDA AADT report, Tables 1-7",
                "additivity_rule": (
                    "Never sum detail rows with subtotal or grand_total rows. "
                    "Citywide headline figures use grand_total rows only; "
                    "Table 4 compares 2017 vs 2023 while all other tables compare 2013 vs 2023."
                ),
                "limitations": LIMITATIONS,
            },
            "citywide": citywide,
            "tables": tables,
            "rows": rows,
        }
    )


@api_bp.get("/road-network")
def road_network():
    settings = _settings()
    try:
        rows = fetch_all(settings, ROAD_NETWORK_SQL)
        surface = fetch_all(settings, SURFACE_DISTRIBUTION_SQL)
    except DatabaseUnavailable as exc:
        return _error(exc)

    segments = sum(int(r["segment_count"] or 0) for r in rows)
    missing_surface = sum(int(r["missing_surface_count"] or 0) for r in rows)
    missing_lanes = sum(int(r["missing_lanes_count"] or 0) for r in rows)
    named = sum(int(r["named_segment_count"] or 0) for r in rows)

    surface_counts = _group_sums(surface, "surface")
    surface_share = _as_share_rows(surface_counts, segments, "surface")

    return jsonify(
        {
            "totals": {
                "segments": segments,
                "groups": len(rows),
                "named_segments": named,
                "missing_surface": missing_surface,
                "missing_lanes": missing_lanes,
                "surface_coverage_pct": (
                    round(100.0 * (segments - missing_surface) / segments, 1)
                    if segments
                    else 0.0
                ),
                "lanes_coverage_pct": (
                    round(100.0 * (segments - missing_lanes) / segments, 1)
                    if segments
                    else 0.0
                ),
            },
            "by_highway": _as_share_rows(
                _group_sums(rows, "highway"), segments, "highway"
            ),
            "by_oneway": _as_share_rows(
                _group_sums(rows, "oneway_class"), segments, "oneway_class"
            ),
            "surface_distribution": surface_share,
            "rows": rows,
            "meta": {
                "unit": "road-segment counts and lane statistics",
                "source": "OpenStreetMap / Geofabrik Philippines extract",
                "note": (
                    "Missing attributes are reported as explicit counts and coverage "
                    "percentages, never silently dropped. 'not_set' means the tag is absent."
                ),
                "limitations": LIMITATIONS,
            },
        }
    )


@api_bp.get("/transport-stops")
def transport_stops():
    try:
        rows = fetch_all(_settings(), TRANSPORT_STOPS_SQL)
    except DatabaseUnavailable as exc:
        return _error(exc)

    stops = sum(int(r["stop_count"] or 0) for r in rows)
    named = sum(int(r["named_stop_count"] or 0) for r in rows)
    missing_pt = sum(int(r["missing_public_transport_count"] or 0) for r in rows)
    multi_pt = sum(int(r["multi_value_public_transport_count"] or 0) for r in rows)

    return jsonify(
        {
            "totals": {
                "stops": stops,
                "groups": len(rows),
                "named_stops": named,
                "missing_public_transport": missing_pt,
                "multi_value_public_transport": multi_pt,
            },
            "by_kind": _as_share_rows(_group_sums(rows, "stop_kind", "stop_count"), stops, "stop_kind"),
            "by_public_transport": _as_share_rows(
                _group_sums(rows, "public_transport_class", "stop_count"),
                stops,
                "public_transport_class",
            ),
            "rows": rows,
            "meta": {
                "unit": "stop counts by stop kind and public-transport tag",
                "source": "OpenStreetMap / Geofabrik Philippines extract",
                "note": (
                    "'not_set' means the public_transport tag is absent (kept, not "
                    "discarded). Multi-value OSM tags are preserved verbatim."
                ),
                "limitations": LIMITATIONS,
            },
        }
    )

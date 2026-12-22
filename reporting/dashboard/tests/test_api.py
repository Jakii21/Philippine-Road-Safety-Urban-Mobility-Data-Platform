"""API and data-reconciliation tests for the Phase F dashboard.

Run with:  .\\venv\\Scripts\\python.exe -m pytest reporting/dashboard/tests
Requires a running PostgreSQL database matching .env.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from dashboard import create_app  # noqa: E402
from dashboard.config import Settings  # noqa: E402


@pytest.fixture(scope="module")
def client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_all_endpoints_return_json(client):
    for endpoint in (
        "/api/overview",
        "/api/crash-trends",
        "/api/aadt-comparison",
        "/api/road-network",
        "/api/transport-stops",
    ):
        response = client.get(endpoint)
        assert response.status_code == 200, endpoint
        assert isinstance(response.get_json(), dict), endpoint


def test_index_page_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Philippine Road Safety" in response.data
    assert b"chart.umd.min.js" in response.data


def test_overview_reconciles_with_validated_baselines(client):
    kpis = client.get("/api/overview").get_json()["kpis"]
    assert kpis["latest_crash_year"] == 2024
    assert kpis["latest_crash_count"] == 88101
    assert kpis["crash_yoy_pct"] == 2.5
    assert kpis["road_segments"] == 218966
    assert kpis["transport_stops"] == 5139
    assert kpis["aadt_source_records"] == 79
    assert kpis["citywide_aadt_comparison"] == 3634233
    assert kpis["citywide_aadt_growth_pct"] == 43.4
    assert kpis["citywide_aadt_baseline_year"] == 2013
    assert kpis["citywide_aadt_comparison_year"] == 2023


def test_crash_trend_series(client):
    data = client.get("/api/crash-trends").get_json()
    rows = data["rows"]
    assert len(rows) == 7
    assert [r["year"] for r in rows] == list(range(2018, 2025))
    assert data["characteristic"]["code"] == "0"
    assert rows[0]["year_over_year_change_pct"] is None
    assert rows[-1]["crash_count"] == 88101
    assert rows[2]["year_over_year_change_pct"] == -46.59
    assert all(r["crash_count"] > 0 for r in rows)


def test_aadt_record_counts_and_table_baselines(client):
    data = client.get("/api/aadt-comparison").get_json()
    assert len(data["rows"]) == 79
    assert len(data["citywide"]) == 7
    assert len(data["tables"]) == 7
    grand_totals = {(r["source_table"], r["aadt_baseline"], r["aadt_comparison"]) for r in data["rows"] if r["is_citywide_total"]}
    assert len(grand_totals) == 7
    assert {(r["source_table"], r["aadt_baseline"], r["aadt_comparison"]) for r in data["citywide"]} == grand_totals
    baselines = {t["source_table"]: t["baseline_year"] for t in data["tables"]}
    assert baselines == {1: 2013, 2: 2013, 3: 2013, 4: 2017, 5: 2013, 6: 2013, 7: 2013}
    assert all(r["comparison_year"] == 2023 for r in data["rows"])


def test_aadt_additivity_reconciliation(client):
    """Detail sums match grand totals for tables 1-3, 5-7; Table 4 details
    only break down the Public subtotal and must never be summed with totals."""
    rows = client.get("/api/aadt-comparison").get_json()["rows"]
    for table_no in (1, 2, 3, 5, 6, 7):
        subset = [r for r in rows if r["source_table"] == table_no]
        details = [r for r in subset if r["record_type"] == "detail"]
        grand = next(r for r in subset if r["record_type"] == "grand_total")
        assert sum(r["aadt_baseline"] for r in details) == grand["aadt_baseline"]
        assert sum(r["aadt_comparison"] for r in details) == grand["aadt_comparison"]

    t4 = [r for r in rows if r["source_table"] == 4]
    t4_details = [r for r in t4 if r["record_type"] == "detail"]
    t4_public = next(r for r in t4 if r["record_type"] == "subtotal" and r["category"] == "Public")
    assert sum(r["aadt_baseline"] for r in t4_details) == t4_public["aadt_baseline"] == 418927
    assert sum(r["aadt_comparison"] for r in t4_details) == t4_public["aadt_comparison"] == 284731
    assert all(r["additive_safe"] for r in t4_details)
    assert all(not r["additive_safe"] for r in t4 if r["record_type"] != "detail")


def test_road_network_reconciliation(client):
    data = client.get("/api/road-network").get_json()
    assert data["totals"]["segments"] == 218966
    assert data["totals"]["groups"] == 79
    assert len(data["rows"]) == 79
    assert sum(r["count"] for r in data["by_highway"]) == 218966
    assert sum(r["count"] for r in data["by_oneway"]) == 218966
    assert sum(r["count"] for r in data["surface_distribution"]) == 218966
    assert 0 <= data["totals"]["surface_coverage_pct"] <= 100
    assert 0 <= data["totals"]["lanes_coverage_pct"] <= 100
    assert data["totals"]["missing_surface"] + (data["totals"]["segments"] - data["totals"]["missing_surface"]) == 218966


def test_transport_stop_reconciliation(client):
    data = client.get("/api/transport-stops").get_json()
    assert data["totals"]["stops"] == 5139
    assert data["totals"]["groups"] == 12
    assert len(data["rows"]) == 12
    assert sum(r["count"] for r in data["by_kind"]) == 5139
    assert sum(r["count"] for r in data["by_public_transport"]) == 5139
    assert "not_set" in {r["public_transport_class"] for r in data["rows"]}


def test_database_unavailable_returns_503_json():
    bad_settings = Settings(
        db_host="127.0.0.1",
        db_port=1,
        db_name="unreachable",
        db_user="unreachable",
        db_password="unreachable",
        connect_timeout=1,
    )
    app = create_app(bad_settings)
    app.config.update(TESTING=True)
    response = app.test_client().get("/api/overview")
    assert response.status_code == 503
    assert "error" in response.get_json()
    assert "unreachable" not in response.get_data(as_text=True)


"""Build the OpenStreetMap Silver datasets from Bronze GeoJSON extracts.

Streams the Bronze GeoJSON with ijson (no full-document memory load),
flattens OSM tag properties into typed columns, and converts geometries
to WKT text. Never re-downloads the PBF or re-scans the source.
"""

import ijson
from pathlib import Path

import pandas as pd

from common import PROJECT_ROOT, SILVER_DIR, sha256_file, read_metadata

ROADS_OUTPUT = "roads.parquet"
STOPS_OUTPUT = "transport_stops.parquet"

ROAD_COLUMNS = [
    "osm_id", "highway", "name", "ref", "lanes", "oneway", "surface",
    "maxspeed", "geometry_wkt",
]
STOP_COLUMNS = [
    "osm_id", "stop_kind", "public_transport", "name", "geometry_wkt",
]


def wkt(geometry):
    """Convert a GeoJSON geometry to WKT (LINESTRING or POINT)."""

    gtype = geometry["type"]
    coords = geometry["coordinates"]

    if gtype == "LineString":
        points = ", ".join(f"{lon} {lat}" for lon, lat in coords)
        return f"LINESTRING ({points})"

    if gtype == "Point":
        return f"POINT ({coords[0]} {coords[1]})"

    raise ValueError(f"Unsupported geometry type: {gtype}")


def latest_osm_run():
    """Find the newest data/bronze/openstreetmap/metro_manila/retrieved_at=*.

    Returns (run_dir, metadata_dict, roads_path, stops_path, metadata_path).
    """

    base = PROJECT_ROOT / "data" / "bronze" / "openstreetmap" / "metro_manila"
    runs = sorted(base.glob("retrieved_at=*"))

    if not runs:
        raise FileNotFoundError("No OSM Bronze run found")

    run_dir = runs[-1]
    metadata_files = list(run_dir.glob("metadata_*.json"))

    if not metadata_files:
        raise FileNotFoundError(f"No metadata in {run_dir}")

    metadata_path = max(metadata_files, key=lambda p: p.stat().st_mtime)
    metadata = read_metadata(metadata_path)
    roads_path = run_dir / "roads.geojson"
    stops_path = run_dir / "transport_stops.geojson"

    for required in (roads_path, stops_path):
        if not required.exists():
            raise FileNotFoundError(f"Missing OSM Bronze output: {required}")

    return run_dir, metadata, roads_path, stops_path, metadata_path


def read_stream_rows(geojson_path, columns, geometry_wkt_builder):
    """Yield one dict per GeoJSON feature with typed property columns."""

    with open(geojson_path, "rb") as handle:
        for feature in ijson.items(handle, "features.item"):
            properties = feature.get("properties") or {}
            record = {"osm_id": int(properties.get("osm_id"))}

            for column in columns[1:]:
                if column == "geometry_wkt":
                    record[column] = geometry_wkt_builder(feature["geometry"])
                elif column == "oneway":
                    value = properties.get("oneway")
                    record[column] = (
                        value if value in ("yes", "no", "reversed") else None
                    )
                elif column == "lanes":
                    value = properties.get("lanes")
                    try:
                        record[column] = int(value) if value is not None else None
                    except (TypeError, ValueError):
                        record[column] = None
                else:
                    record[column] = properties.get(column)

            yield record


def build_osm_silver():
    run_dir, metadata, roads_path, stops_path, metadata_path = latest_osm_run()

    expected_counts = metadata.get("feature_counts", {})
    expected_roads = expected_counts.get("roads")
    expected_stops = expected_counts.get("transport_stops")

    roads_frame = pd.DataFrame(
        read_stream_rows(roads_path, ROAD_COLUMNS, wkt)
    )
    stops_frame = pd.DataFrame(
        read_stream_rows(stops_path, STOP_COLUMNS, wkt)
    )

    assert len(roads_frame) == expected_roads, (
        f"Roads rows {len(roads_frame)} != expected {expected_roads}"
    )
    assert len(stops_frame) == expected_stops, (
        f"Stops rows {len(stops_frame)} != expected {expected_stops}"
    )
    assert roads_frame["osm_id"].is_unique
    assert stops_frame["osm_id"].is_unique
    assert roads_frame["geometry_wkt"].str.startswith("LINESTRING").all()
    assert stops_frame["geometry_wkt"].str.startswith("POINT").all()
    assert roads_frame["highway"].notna().all()
    assert not roads_frame[["osm_id", "geometry_wkt"]].isna().any().any()

    outputs_dir = SILVER_DIR / "openstreetmap"
    outputs_dir.mkdir(parents=True, exist_ok=True)
    roads_output = outputs_dir / ROADS_OUTPUT
    stops_output = outputs_dir / STOPS_OUTPUT

    roads_frame.to_parquet(roads_output, engine="pyarrow", index=False)
    stops_frame.to_parquet(stops_output, engine="pyarrow", index=False)

    print(f"OSM SILVER BUILT: {roads_output} ({len(roads_frame)} rows)")
    print(f"OSM SILVER BUILT: {stops_output} ({len(stops_frame)} rows)")
    return {
        "roads": {
            "frame": roads_frame,
            "output": roads_output,
            "bronze_file": roads_path.name,
            "bytes": roads_path.stat().st_size,
            "sha256": sha256_file(roads_path),
        },
        "stops": {
            "frame": stops_frame,
            "output": stops_output,
            "bronze_file": stops_path.name,
            "bytes": stops_path.stat().st_size,
            "sha256": sha256_file(stops_path),
        },
        "run_dir": run_dir.name,
        "metadata_file": metadata_path.name,
    }


if __name__ == "__main__":
    build_osm_silver()

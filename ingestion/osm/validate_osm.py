"""Validate the OSM Bronze snapshot: raw PBF, checksums and extracted layers.

Checks:
- The downloaded PBF exists, matches its recorded size and SHA-256.
- The extraction metadata matches the PBF and documents ODbL provenance.
- ``roads.geojson`` is a non-empty, valid, LineString layer intersecting the AOI.
- ``transport_stops.geojson`` is a valid Point layer inside the AOI.
- ``feature_summary.csv`` reconciles with the GeoJSON feature counts.
- Expected major Metro Manila roads are present by name.

Usage (from the project root):

    .\\venv\\Scripts\\python.exe ingestion\\osm\\validate_osm.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import ijson
from shapely.geometry import shape

from osm_common import (
    ATTRIBUTION,
    CRS,
    DATA_LAYER,
    LICENSE,
    METRO_MANILA_BBOX,
    METRO_MANILA_ROOT,
    PHILIPPINES_ROOT,
    bbox_polygon,
    find_latest_pbf,
    relative_to_project,
    sha256_file,
)


def latest_extract_dir() -> Path:
    candidates = sorted(
        METRO_MANILA_ROOT.glob("retrieved_at=*"),
        key=lambda path: path.stat().st_mtime,
    )
    if not candidates:
        raise AssertionError(f"No extraction directory found under {METRO_MANILA_ROOT}")
    return candidates[-1]


def latest_metadata(directory: Path) -> Path:
    candidates = sorted(
        directory.glob("metadata_*.json"),
        key=lambda path: path.stat().st_mtime,
    )
    if not candidates:
        raise AssertionError(f"No extraction metadata found in {directory}")
    return candidates[-1]


def validate_download():
    pbf = find_latest_pbf()
    assert pbf is not None, "No downloaded Philippines PBF found."
    assert pbf.stat().st_size > 0, "PBF is empty."

    metadata_path = pbf.parent / "metadata.json"
    assert metadata_path.exists(), f"Missing download metadata: {metadata_path}"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    assert metadata["source_url"].startswith("https://download.geofabrik.de/")
    assert metadata["license"] == LICENSE
    assert metadata["attribution"] == ATTRIBUTION
    assert metadata["file_size_bytes"] == pbf.stat().st_size, "Recorded PBF size mismatch."
    assert metadata["sha256"] == sha256_file(pbf), "PBF SHA-256 mismatch."

    print(f"PBF snapshot: {relative_to_project(pbf)}")
    print(f"PBF SHA-256: {metadata['sha256']}")
    print("PBF snapshot and checksum: PASSED")
    return pbf, metadata


def validate_roads(extract_dir: Path, metadata: dict):
    roads_path = extract_dir / "roads.geojson"
    assert roads_path.exists(), f"Missing roads layer: {roads_path}"

    bbox = bbox_polygon()
    count = 0
    by_highway: Counter[str] = Counter()
    bad_type = 0
    invalid = 0
    outside = 0
    missing_highway = 0
    missing_id = 0
    names: set[str] = set()

    with open(roads_path, "rb") as file:
        for feature in ijson.items(file, "features.item"):
            props = feature.get("properties") or {}
            geometry = feature.get("geometry") or {}
            if geometry.get("type") != "LineString":
                bad_type += 1
                continue

            geom = shape(geometry)
            if not geom.is_valid:
                invalid += 1
            if not geom.intersects(bbox):
                outside += 1

            highway = props.get("highway")
            if not highway:
                missing_highway += 1
            else:
                by_highway[highway] += 1
            if props.get("osm_id") is None:
                missing_id += 1

            for key in ("name", "name:en", "alt_name", "ref"):
                value = props.get(key)
                if value:
                    names.add(str(value))
            count += 1

    assert count > 0, "Roads layer contains no features."
    assert bad_type == 0, f"{bad_type} road features are not LineStrings."
    assert invalid == 0, f"{invalid} invalid road geometries."
    assert outside == 0, f"{outside} road geometries do not intersect the AOI."
    assert missing_highway == 0, f"{missing_highway} road features lack a highway tag."
    assert missing_id == 0, f"{missing_id} road features lack an osm_id."

    expected = metadata["feature_counts"]["roads"]
    assert count == expected, f"Road count {count} != metadata count {expected}."
    assert dict(by_highway) == metadata["feature_counts"]["roads_by_highway"], (
        "Road counts by highway class do not match metadata."
    )

    print(f"Road features: {count:,}")
    print(f"Road classes: {len(by_highway)}")
    print("Road geometry and tag validation: PASSED")
    return count, by_highway, names


def validate_stops(extract_dir: Path, metadata: dict):
    stops_path = extract_dir / "transport_stops.geojson"
    assert stops_path.exists(), f"Missing transport stops layer: {stops_path}"

    bbox = bbox_polygon()
    count = 0
    by_kind: Counter[str] = Counter()
    bad_type = 0
    invalid = 0
    outside = 0
    missing_kind = 0
    missing_id = 0

    with open(stops_path, "rb") as file:
        for feature in ijson.items(file, "features.item"):
            props = feature.get("properties") or {}
            geometry = feature.get("geometry") or {}
            if geometry.get("type") != "Point":
                bad_type += 1
                continue

            geom = shape(geometry)
            if not geom.is_valid:
                invalid += 1
            if not bbox.covers(geom):
                outside += 1

            kind = props.get("stop_kind")
            if not kind:
                missing_kind += 1
            else:
                by_kind[kind] += 1
            if props.get("osm_id") is None:
                missing_id += 1
            count += 1

    assert count > 0, "Transport stops layer contains no features."
    assert bad_type == 0, f"{bad_type} stop features are not Points."
    assert invalid == 0, f"{invalid} invalid stop geometries."
    assert outside == 0, f"{outside} stops are outside the AOI."
    assert missing_kind == 0, f"{missing_kind} stops lack a stop_kind tag."
    assert missing_id == 0, f"{missing_id} stops lack an osm_id."

    expected = metadata["feature_counts"]["transport_stops"]
    assert count == expected, f"Stop count {count} != metadata count {expected}."
    assert dict(by_kind) == metadata["feature_counts"]["transport_stops_by_kind"], (
        "Stop counts by kind do not match metadata."
    )

    print(f"Transport stops: {count:,}")
    print("Transport stop geometry and tag validation: PASSED")
    return count, by_kind


def validate_summary(extract_dir: Path, road_count: int, stop_count: int,
                     by_highway: Counter, by_kind: Counter):
    summary_path = extract_dir / "feature_summary.csv"
    assert summary_path.exists(), f"Missing feature summary: {summary_path}"

    with open(summary_path, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    summary_roads = {r["category"]: int(r["count"]) for r in rows if r["layer"] == "roads"}
    summary_stops = {
        r["category"]: int(r["count"]) for r in rows if r["layer"] == "transport_stops"
    }

    assert sum(summary_roads.values()) == road_count, "Summary road counts do not sum to the road layer."
    assert sum(summary_stops.values()) == stop_count, "Summary stop counts do not sum to the stop layer."
    assert summary_roads == dict(by_highway), "Summary road categories differ from the road layer."
    assert summary_stops == dict(by_kind), "Summary stop categories differ from the stop layer."
    print("Summary CSV reconciliation: PASSED")


def validate_known_roads(names: set[str]):
    text = " | ".join(sorted(names)).lower()
    known = {
        "EDSA": ("epifanio de los santos", "edsa"),
        "Quezon Avenue": ("quezon avenue", "quezon ave"),
        "Commonwealth Avenue": ("commonwealth avenue", "commonwealth ave"),
    }
    found = {
        road: any(token in text for token in tokens)
        for road, tokens in known.items()
    }
    print(
        "Known-road name checks:",
        ", ".join(f"{road}={'yes' if seen else 'no'}" for road, seen in found.items()),
    )
    missing = [road for road, seen in found.items() if not seen]
    assert not missing, f"Expected major roads not found: {missing}"
    print("Known major roads: PASSED")


def validate():
    print("OSM INGESTION VALIDATION")
    print("=" * 50)

    pbf, download_metadata = validate_download()

    extract_dir = latest_extract_dir()
    metadata_path = latest_metadata(extract_dir)
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    assert metadata["data_layer"] == DATA_LAYER
    assert metadata["license"] == LICENSE
    assert metadata["attribution"] == ATTRIBUTION
    assert metadata["crs"] == CRS
    assert metadata["source_sha256"] == download_metadata["sha256"], (
        "Extraction metadata records a different source PBF checksum."
    )
    assert metadata["study_area"]["bbox"] == METRO_MANILA_BBOX, "Unexpected study-area bbox."
    assert metadata["feature_counts"]["roads"] > 0
    assert metadata["feature_counts"]["transport_stops"] > 0

    print(f"Extraction metadata: {relative_to_project(metadata_path)}")
    print("Extraction provenance: PASSED")

    for name, info in metadata["output_files"].items():
        path = extract_dir / name
        assert path.exists(), f"Missing output file: {path}"
        assert path.stat().st_size == info["bytes"], f"Size mismatch for {name}."
        assert sha256_file(path) == info["sha256"], f"Checksum mismatch for {name}."
    print("Output file checksums: PASSED")

    road_count, by_highway, names = validate_roads(extract_dir, metadata)
    stop_count, by_kind = validate_stops(extract_dir, metadata)
    validate_summary(extract_dir, road_count, stop_count, by_highway, by_kind)
    validate_known_roads(names)

    leftovers = list(PHILIPPINES_ROOT.rglob("*.part")) + list(METRO_MANILA_ROOT.rglob("*.part"))
    assert not leftovers, f"Partial files left behind: {leftovers}"
    print("No partial files left behind: PASSED")

    print("OSM ingestion validation: PASSED")


def main():
    try:
        validate()
    except AssertionError as exc:
        print(f"\nVALIDATION FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:  # pragma: no cover - unexpected I/O or parsing error
        print(f"\nVALIDATION ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

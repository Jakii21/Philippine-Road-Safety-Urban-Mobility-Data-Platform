"""Extract the Metro Manila road network from the Geofabrik Philippines PBF.

The extractor streams the PBF once with pyosmium, keeping a node-location
index so each way can be rebuilt into a geometry. It writes a derived Bronze
snapshot:

- ``roads.geojson``          all ``highway=*`` ways intersecting the AOI
- ``transport_stops.geojson`` public transport stop nodes inside the AOI
- ``feature_summary.csv``    counts by highway class and stop kind
- ``metadata_<stamp>.json``  provenance and extraction statistics

Every original OSM tag is preserved as a GeoJSON property. Geometries are the
way's node sequence (LineString) in source order; stop nodes are Points. No
value or geometry is estimated.

Usage (from the project root):

    .\\venv\\Scripts\\python.exe ingestion\\osm\\extract_metro_manila.py

    # Use an explicit PBF and the in-memory node index (faster, more RAM):
    .\\venv\\Scripts\\python.exe ingestion\\osm\\extract_metro_manila.py ^
        --pbf data\\bronze\\openstreetmap\\philippines\\retrieved_at=YYYY-MM-DD\\philippines-latest.osm.pbf ^
        --index flex_mem
"""

from __future__ import annotations

import argparse
import csv
import gc
import json
import os
import sys
import tempfile
import time
from collections import Counter
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import osmium
from shapely.geometry import LineString, Point, mapping

from osm_common import (
    ATTRIBUTION,
    COPYRIGHT_URL,
    CRS,
    DATA_LAYER,
    LICENSE,
    METRO_MANILA_BBOX,
    METRO_MANILA_ROOT,
    PBF_URL,
    SOURCE_NAME,
    bbox_polygon,
    find_latest_pbf,
    in_bbox,
    iso_now,
    relative_to_project,
    retrieval_date_for,
    sha256_file,
    stop_kind,
    timestamp,
    write_json,
)

INDEX_CHOICES = ("flex_mem", "sparse_file_array")
# Bump when extraction logic or output semantics change, so the incremental
# skip check does not reuse outputs produced by an older extractor.
EXTRACTION_VERSION = "1"


class GeoJSONWriter:
    """Stream features to a GeoJSON FeatureCollection with bounded memory."""

    def __init__(self, path: Path):
        self.path = path
        self.part = path.with_name(path.name + ".part")
        self.file = open(self.part, "w", encoding="utf-8")
        self.file.write('{"type": "FeatureCollection", "features": [\n')
        self.first = True
        self.count = 0
        self._closed = False

    def write(self, feature: dict) -> None:
        if not self.first:
            self.file.write(",\n")
        json.dump(feature, self.file, ensure_ascii=False, separators=(",", ":"))
        self.first = False
        self.count += 1

    def close(self) -> None:
        if self._closed:
            return
        self.file.write("\n]}\n")
        self.file.close()
        self.part.replace(self.path)
        self._closed = True

    def abort(self) -> None:
        if self._closed:
            return
        self.file.close()
        if self.part.exists():
            self.part.unlink()
        self._closed = True


class MetroManilaExtractor(osmium.SimpleHandler):
    def __init__(self, road_writer: GeoJSONWriter, stop_writer: GeoJSONWriter):
        super().__init__()
        self.road_writer = road_writer
        self.stop_writer = stop_writer
        self.bbox = bbox_polygon()
        self.bbox_dict = METRO_MANILA_BBOX
        self.stats = {
            "nodes_seen": 0,
            "ways_seen": 0,
            "highway_ways_seen": 0,
            "roads_written": 0,
            "roads_skipped_outside_bbox": 0,
            "roads_skipped_missing_locations": 0,
            "roads_skipped_too_short": 0,
            "roads_skipped_degenerate": 0,
            "transport_stops_written": 0,
            "transport_stops_skipped_outside_bbox": 0,
        }
        self.by_highway: Counter[str] = Counter()
        self.by_stop_kind: Counter[str] = Counter()

    def way(self, way):
        self.stats["ways_seen"] += 1
        if self.stats["ways_seen"] % 500_000 == 0:
            print(
                f"  scanned {self.stats['nodes_seen']:,} nodes, "
                f"{self.stats['ways_seen']:,} ways",
                flush=True,
            )
        if way.tags.get("highway") is None:
            return
        self.stats["highway_ways_seen"] += 1

        try:
            coords = [(node.location.lon, node.location.lat) for node in way.nodes]
        except osmium.InvalidLocationError:
            self.stats["roads_skipped_missing_locations"] += 1
            return
        if len(coords) < 2:
            self.stats["roads_skipped_too_short"] += 1
            return

        lons = [coord[0] for coord in coords]
        lats = [coord[1] for coord in coords]
        bbox = self.bbox_dict
        if (
            max(lons) < bbox["min_lon"]
            or min(lons) > bbox["max_lon"]
            or max(lats) < bbox["min_lat"]
            or min(lats) > bbox["max_lat"]
        ):
            self.stats["roads_skipped_outside_bbox"] += 1
            return

        line = LineString(coords)
        if line.is_empty or line.length == 0:
            self.stats["roads_skipped_degenerate"] += 1
            return
        if not line.intersects(self.bbox):
            self.stats["roads_skipped_outside_bbox"] += 1
            return

        tags = dict(way.tags)
        props: dict = {"osm_id": way.id, "osm_type": "way"}
        for key, value in tags.items():
            props[key if key not in props else f"tag_{key}"] = value

        self.road_writer.write(
            {
                "type": "Feature",
                "properties": props,
                "geometry": mapping(line),
            }
        )
        self.stats["roads_written"] += 1
        self.by_highway[tags["highway"]] += 1

    def node(self, node):
        self.stats["nodes_seen"] += 1
        if self.stats["nodes_seen"] % 5_000_000 == 0:
            print(
                f"  scanned {self.stats['nodes_seen']:,} nodes, "
                f"{self.stats['ways_seen']:,} ways",
                flush=True,
            )
        kind = stop_kind(node.tags)
        if kind is None:
            return

        lon, lat = node.location.lon, node.location.lat
        if not in_bbox(lon, lat):
            self.stats["transport_stops_skipped_outside_bbox"] += 1
            return

        tags = dict(node.tags)
        props: dict = {"osm_id": node.id, "osm_type": "node", "stop_kind": kind}
        for key, value in tags.items():
            props[key if key not in props else f"tag_{key}"] = value

        self.stop_writer.write(
            {
                "type": "Feature",
                "properties": props,
                "geometry": mapping(Point(lon, lat)),
            }
        )
        self.stats["transport_stops_written"] += 1
        self.by_stop_kind[kind] += 1


def _osmium_version() -> str:
    try:
        return version("osmium")
    except PackageNotFoundError:
        return "unknown"


def _write_summary(path: Path, by_highway: Counter, by_stop_kind: Counter) -> None:
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["layer", "category", "count"])
        for category, count in sorted(by_highway.items(), key=lambda item: (-item[1], item[0])):
            writer.writerow(["roads", category, count])
        for category, count in sorted(by_stop_kind.items(), key=lambda item: (-item[1], item[0])):
            writer.writerow(["transport_stops", category, count])


def existing_outputs_valid(pbf_path: Path, output_root: Path) -> Path | None:
    """Return the metadata path if a complete, matching extraction exists."""
    output_dir = output_root / f"retrieved_at={retrieval_date_for(pbf_path)}"
    candidates = sorted(
        output_dir.glob("metadata_*.json"),
        key=lambda path: path.stat().st_mtime,
    )
    if not candidates:
        return None
    metadata_path = candidates[-1]
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

    if metadata.get("extraction_version") != EXTRACTION_VERSION:
        return None
    if metadata.get("study_area", {}).get("bbox") != METRO_MANILA_BBOX:
        return None
    if metadata.get("crs") != CRS:
        return None

    expected_sha = None
    download_metadata_path = pbf_path.parent / "metadata.json"
    if download_metadata_path.exists():
        try:
            expected_sha = json.loads(
                download_metadata_path.read_text(encoding="utf-8")
            ).get("sha256")
        except (OSError, json.JSONDecodeError):
            expected_sha = None
    if expected_sha is None:
        expected_sha = sha256_file(pbf_path)
    if metadata.get("source_sha256") != expected_sha:
        return None

    for name, info in metadata.get("output_files", {}).items():
        path = output_dir / name
        if not path.exists() or path.stat().st_size != info.get("bytes"):
            return None
    for name in ("roads.geojson", "transport_stops.geojson", "feature_summary.csv"):
        if not (output_dir / name).exists():
            return None
    return metadata_path


def extract(
    pbf_path: Path,
    index: str = "flex_mem",
    output_root: Path | None = None,
    force: bool = False,
) -> dict:
    if index not in INDEX_CHOICES:
        raise ValueError(f"Unsupported index mode: {index!r}")

    pbf_path = pbf_path.resolve()
    if not pbf_path.exists():
        raise FileNotFoundError(f"PBF not found: {pbf_path}")

    output_root = output_root or METRO_MANILA_ROOT
    if not force:
        existing = existing_outputs_valid(pbf_path, output_root)
        if existing is not None:
            metadata = json.loads(existing.read_text(encoding="utf-8"))
            print("OSM METRO MANILA EXTRACTION")
            print("=" * 50)
            print("Existing valid extraction found; skipping re-extraction.")
            print(f"Metadata: {relative_to_project(existing)}")
            print(f"Road features: {metadata['feature_counts']['roads']:,}")
            print(f"Transport stops: {metadata['feature_counts']['transport_stops']:,}")
            print("Use --force-extract to rebuild.")
            return metadata

    output_dir = output_root / f"retrieved_at={retrieval_date_for(pbf_path)}"
    output_dir.mkdir(parents=True, exist_ok=True)
    roads_path = output_dir / "roads.geojson"
    stops_path = output_dir / "transport_stops.geojson"
    summary_path = output_dir / "feature_summary.csv"
    metadata_path = output_dir / f"metadata_{timestamp()}.json"

    road_writer = GeoJSONWriter(roads_path)
    stop_writer = GeoJSONWriter(stops_path)
    handler = MetroManilaExtractor(road_writer, stop_writer)

    index_file = None
    if index == "sparse_file_array":
        # Clean indexes left by earlier runs (their process has exited and the
        # OS lock is gone), then use a per-process file for this run.
        temp_dir = Path(tempfile.gettempdir())
        for stale in temp_dir.glob("osm_metro_manila_nodes_*.idx"):
            try:
                stale.unlink()
            except PermissionError:
                pass
        index_file = temp_dir / f"osm_metro_manila_nodes_{os.getpid()}.idx"
        if index_file.exists():
            index_file.unlink()
        idx = f"sparse_file_array,{index_file}"
    else:
        idx = "flex_mem"

    started = time.time()
    try:
        handler.apply_file(str(pbf_path), locations=True, idx=idx)
        road_writer.close()
        stop_writer.close()
    except Exception:
        road_writer.abort()
        stop_writer.abort()
        raise
    elapsed = time.time() - started

    _write_summary(summary_path, handler.by_highway, handler.by_stop_kind)

    download_metadata_path = pbf_path.parent / "metadata.json"
    download_metadata = {}
    if download_metadata_path.exists():
        download_metadata = json.loads(
            download_metadata_path.read_text(encoding="utf-8")
        )

    outputs = [roads_path, stops_path, summary_path]
    metadata = {
        "source_name": SOURCE_NAME,
        "source_url": PBF_URL,
        "source_file": pbf_path.name,
        "source_path": relative_to_project(pbf_path),
        "source_retrieved_at": download_metadata.get("retrieved_at"),
        "source_last_modified": download_metadata.get("http_last_modified"),
        "source_size_bytes": pbf_path.stat().st_size,
        "source_sha256": download_metadata.get("sha256") or sha256_file(pbf_path),
        "license": LICENSE,
        "attribution": ATTRIBUTION,
        "copyright_url": COPYRIGHT_URL,
        "data_layer": DATA_LAYER,
        "crs": CRS,
        "extracted_at": iso_now(),
        "study_area": {
            "name": "Metro Manila (approximate NCR bounding box)",
            "bbox": METRO_MANILA_BBOX,
            "note": (
                "Padded bounding box, not an official administrative boundary. "
                "A way is included when its geometry intersects the box; the "
                "full way geometry is preserved."
            ),
        },
        "extraction_method": (
            "pyosmium SimpleHandler streaming with a node-location index: all "
            "highway=* ways whose geometry intersects the AOI, plus public "
            "transport stop nodes inside the AOI"
        ),
        "extraction_version": EXTRACTION_VERSION,
        "osmium_version": _osmium_version(),
        "index_mode": index,
        "elapsed_seconds": round(elapsed, 1),
        "outputs": [relative_to_project(path) for path in outputs],
        "output_files": {
            path.name: {
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
            for path in outputs
        },
        "feature_counts": {
            "roads": handler.stats["roads_written"],
            "transport_stops": handler.stats["transport_stops_written"],
            "roads_by_highway": dict(handler.by_highway),
            "transport_stops_by_kind": dict(handler.by_stop_kind),
        },
        "scan_counts": {
            key: value
            for key, value in handler.stats.items()
            if key not in ("roads_written", "transport_stops_written")
        },
        "notes": (
            "All values and geometries are transcribed from the source PBF - "
            "none estimated. Every original OSM tag is preserved as a GeoJSON "
            "property; geometry is the way's node sequence (LineString) in "
            "source order, and stop nodes are Points. "
            f"{ATTRIBUTION}, {LICENSE}."
        ),
    }
    write_json(metadata_path, metadata)

    print("OSM METRO MANILA EXTRACTION")
    print("=" * 50)
    print(f"Source PBF: {relative_to_project(pbf_path)}")
    print(f"Study area bbox: {METRO_MANILA_BBOX}")
    print(f"Road features: {handler.stats['roads_written']:,}")
    print(f"Transport stops: {handler.stats['transport_stops_written']:,}")
    print(f"Elapsed: {elapsed:.1f} s (index={index})")
    print(f"Roads saved: {relative_to_project(roads_path)}")
    print(f"Stops saved: {relative_to_project(stops_path)}")
    print(f"Summary saved: {relative_to_project(summary_path)}")
    print(f"Metadata saved: {relative_to_project(metadata_path)}")
    print("Extraction completed.")

    # pyosmium releases the node-location index when the handler is destroyed.
    del handler
    gc.collect()
    if index_file and index_file.exists():
        try:
            index_file.unlink()
        except PermissionError:
            print(
                f"Note: node index left at {index_file} (locked by the OS); "
                "it will be reused or cleaned on the next run."
            )
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pbf",
        type=Path,
        default=None,
        help="Path to the Philippines PBF (default: latest downloaded snapshot).",
    )
    parser.add_argument(
        "--index",
        choices=INDEX_CHOICES,
        default="flex_mem",
        help="Node-location index: flex_mem (default, RAM) or sparse_file_array (disk, small extracts).",
    )
    parser.add_argument(
        "--force-extract",
        action="store_true",
        help="Rebuild even if a complete extraction for this PBF already exists.",
    )
    args = parser.parse_args()

    pbf_path = args.pbf or find_latest_pbf()
    if pbf_path is None:
        print(
            "ERROR: no PBF found. Run downloading first: "
            "ingestion/osm/download_philippines_pbf.py",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        extract(pbf_path, index=args.index, force=args.force_extract)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

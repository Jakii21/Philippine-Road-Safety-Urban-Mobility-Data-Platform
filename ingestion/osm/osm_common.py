"""Shared configuration and helpers for OpenStreetMap ingestion.

Source: Geofabrik Philippines PBF extract.
License: Open Database License (ODbL) 1.0 - attribution required.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BRONZE_ROOT = PROJECT_ROOT / "data" / "bronze" / "openstreetmap"
PHILIPPINES_ROOT = BRONZE_ROOT / "philippines"
METRO_MANILA_ROOT = BRONZE_ROOT / "metro_manila"

PBF_FILENAME = "philippines-latest.osm.pbf"
PBF_URL = "https://download.geofabrik.de/asia/philippines-latest.osm.pbf"
GEOFABRIK_PAGE = "https://download.geofabrik.de/asia/philippines/index.html"
SOURCE_NAME = "OpenStreetMap Philippines extract (Geofabrik)"
LICENSE = "Open Database License (ODbL) 1.0"
ATTRIBUTION = "\u00a9 OpenStreetMap contributors"
COPYRIGHT_URL = "https://www.openstreetmap.org/copyright"
DATA_LAYER = "Bronze"
CRS = "EPSG:4326 (WGS84)"

# Approximate Metro Manila (NCR) area of interest. This is a padded bounding
# box, not an official administrative boundary. It covers all of NCR plus a
# small margin so roads that cross the boundary keep their full geometry.
METRO_MANILA_BBOX = {
    "min_lon": 120.90,
    "min_lat": 14.35,
    "max_lon": 121.15,
    "max_lat": 14.80,
}

# Node tags treated as public transport stops / station entrances.
TRANSPORT_STOP_TAGS = {
    "highway": {"bus_stop"},
    "railway": {"station", "halt", "tram_stop", "subway_entrance"},
    "public_transport": {"platform", "stop_position", "station"},
    "amenity": {"bus_station"},
}


def local_now() -> datetime:
    return datetime.now(timezone.utc).astimezone()


def iso_now() -> str:
    return local_now().isoformat()


def timestamp() -> str:
    return local_now().strftime("%Y%m%d_%H%M%S")


def retrieval_dir(root: Path) -> Path:
    return root / f"retrieved_at={local_now().date().isoformat()}"


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_latest_pbf() -> Path | None:
    candidates = sorted(
        PHILIPPINES_ROOT.glob(f"retrieved_at=*/{PBF_FILENAME}"),
        key=lambda path: path.stat().st_mtime,
    )
    return candidates[-1] if candidates else None


def retrieval_date_for(path: Path) -> str:
    for parent in path.parents:
        if parent.name.startswith("retrieved_at="):
            return parent.name.split("=", 1)[1]
    return local_now().date().isoformat()


def relative_to_project(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def bbox_polygon():
    from shapely.geometry import box

    bbox = METRO_MANILA_BBOX
    return box(bbox["min_lon"], bbox["min_lat"], bbox["max_lon"], bbox["max_lat"])


def in_bbox(lon: float, lat: float) -> bool:
    bbox = METRO_MANILA_BBOX
    return (
        bbox["min_lon"] <= lon <= bbox["max_lon"]
        and bbox["min_lat"] <= lat <= bbox["max_lat"]
    )


def stop_kind(tags) -> str | None:
    for key, values in TRANSPORT_STOP_TAGS.items():
        value = tags.get(key)
        if value in values:
            return f"{key}={value}"
    return None


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

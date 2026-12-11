"""Run the full OSM Bronze ingestion: download (if needed) then extract.

This is the single entry point registered in ``ingestion/run_ingestion.py``.
It downloads the Geofabrik Philippines PBF only when no local snapshot exists
(or when ``--force-download`` is given), then extracts the Metro Manila road
network and transport stops.

Usage (from the project root):

    .\\venv\\Scripts\\python.exe ingestion\\osm\\run_osm_ingestion.py

    # Reuse a specific local PBF and rebuild the extraction:
    .\\venv\\Scripts\\python.exe ingestion\\osm\\run_osm_ingestion.py ^
        --pbf data\\bronze\\openstreetmap\\philippines\\retrieved_at=YYYY-MM-DD\\philippines-latest.osm.pbf ^
        --force-extract

    # Force a fresh download:
    .\\venv\\Scripts\\python.exe ingestion\\osm\\run_osm_ingestion.py --force-download
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from download_philippines_pbf import download_pbf
from extract_metro_manila import INDEX_CHOICES, extract
from osm_common import PBF_URL


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pbf",
        type=Path,
        default=None,
        help="Use an existing PBF instead of downloading one.",
    )
    parser.add_argument(
        "--force-download",
        action="store_true",
        help="Download a fresh PBF even if a snapshot already exists.",
    )
    parser.add_argument(
        "--url",
        default=PBF_URL,
        help="Override the PBF download URL.",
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

    try:
        if args.pbf is not None:
            pbf_path = args.pbf.resolve()
            if not pbf_path.exists():
                raise FileNotFoundError(f"PBF not found: {pbf_path}")
        else:
            pbf_path = download_pbf(force=args.force_download, url=args.url)
        extract(pbf_path, index=args.index, force=args.force_extract)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

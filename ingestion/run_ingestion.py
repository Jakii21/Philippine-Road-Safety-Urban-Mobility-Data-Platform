"""Ingestion runner and Bronze-layer manifest.

Enumerates every configured source (PSA OpenSTAT, MMDA AADT Tables 1-7 and
OpenStreetMap/Geofabrik), optionally runs their extractors and validators, and
writes a manifest JSON recording each source's provenance and the Bronze
outputs it produced.

Usage (from the project root):

    # Build/refresh the manifest from existing Bronze outputs (no downloads):
    .\\venv\\Scripts\\python.exe ingestion\\run_ingestion.py

    # Run MMDA extractors + validators, then write the manifest:
    .\\venv\\Scripts\\python.exe ingestion\\run_ingestion.py --run

    # Run a single source by id:
    .\\venv\\Scripts\\python.exe ingestion\\run_ingestion.py --run --source mmda_aadt_table_4

    # Download/extract OSM (large ~590 MB PBF) and validate it:
    .\\venv\\Scripts\\python.exe ingestion\\run_ingestion.py --run --include-osm

    # Attempt the PSA extraction (normally skipped - PSA API returns HTTP 525):
    .\\venv\\Scripts\\python.exe ingestion\\run_ingestion.py --run --include-psa

Rules (see docs/PSA_INGESTION_STATUS.md and docs/OSM_INGESTION_STATUS.md):
- The PSA API is only contacted when --include-psa is given.
- The OSM PBF is only downloaded when --include-osm is given (or when the OSM
  entry point is run directly).
- No value is ever invented or estimated; extraction failures are recorded
  as failures in the manifest rather than being papered over.
"""

import argparse
import csv
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"

PSA_STATUS_DOC = "docs/PSA_INGESTION_STATUS.md"

SOURCES = [
    {
        "source_id": "psa_road_crashes_2018_2024",
        "provider": "Philippine Statistics Authority (PSA) OpenSTAT",
        "dataset": "Table 17.9 - Road Crash Incidents in Metro Manila: 2018 to 2024",
        "original_source": "MMDA / Metro Manila Accident Recording and Analysis System (MMARAS)",
        "extractor": "ingestion/psa/Extract_psa.py",
        "validator": None,
        "enabled_by_default": False,
        "include_flag": "psa",
        "timeout_seconds": 300,
        "blocked_reason": (
            "PSA API returns HTTP 525 (Cloudflare SSL handshake failure); "
            f"see {PSA_STATUS_DOC}"
        ),
        "output_globs": [
            "data/bronze/psa/psa_road_crashes_*.csv",
            "data/bronze/psa/psa_metadata_*.json",
        ],
    },
    *[
        {
            "source_id": f"mmda_aadt_table_{n}",
            "provider": "MMDA (via CPBRD Congress report PDF)",
            "dataset": f"MMDA AADT Report - Table {n}",
            "original_source": "MMDA AADT Report PDF (page 2 for Tables 4-7)",
            "extractor": f"ingestion/mmda/save_table_{n}_bronze.py",
            "validator": f"ingestion/mmda/validate_table_{n}.py",
            "enabled_by_default": True,
            "include_flag": None,
            "timeout_seconds": 300,
            "blocked_reason": None,
            "output_globs": [
                f"data/bronze/mmda/table_{n}_aadt_*.csv",
                f"data/bronze/mmda/table_{n}_metadata_*.json",
            ],
        }
        for n in range(1, 8)
    ],
    {
        "source_id": "osm_philippines_metro_manila",
        "provider": "OpenStreetMap contributors (Geofabrik Philippines extract)",
        "dataset": "Philippines OSM extract filtered to the Metro Manila road network",
        "original_source": "Geofabrik Philippines PBF (philippines-latest.osm.pbf)",
        "extractor": "ingestion/osm/run_osm_ingestion.py",
        "validator": "ingestion/osm/validate_osm.py",
        "enabled_by_default": False,
        "include_flag": "osm",
        # The first run downloads a ~590 MB PBF and streams it with a
        # node-location index; allow plenty of time.
        "timeout_seconds": 3600,
        "blocked_reason": None,
        "output_globs": [
            "data/bronze/openstreetmap/philippines/retrieved_at=*/philippines-latest.osm.pbf",
            "data/bronze/openstreetmap/philippines/retrieved_at=*/metadata.json",
            "data/bronze/openstreetmap/metro_manila/retrieved_at=*/roads.geojson",
            "data/bronze/openstreetmap/metro_manila/retrieved_at=*/transport_stops.geojson",
            "data/bronze/openstreetmap/metro_manila/retrieved_at=*/feature_summary.csv",
            "data/bronze/openstreetmap/metro_manila/retrieved_at=*/metadata_*.json",
        ],
    },
]


def _describe_output(path: Path) -> dict:
    info = {"path": str(path.relative_to(PROJECT_ROOT)), "bytes": path.stat().st_size}
    if path.suffix == ".csv":
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.reader(file)
            header = next(reader, None)
            info["columns"] = header
            info["data_rows"] = sum(1 for _ in reader)
    elif path.suffix == ".json":
        try:
            with open(path, encoding="utf-8") as file:
                data = json.load(file)
            for key in (
                "table_number",
                "table_description",
                "extracted_at",
                "extracted_records",
                "feature_counts",
                "study_area",
            ):
                if key in data:
                    info[key] = data[key]
        except (json.JSONDecodeError, OSError):
            info["parse_error"] = True
    elif path.suffix in (".pbf", ".geojson"):
        info["format"] = path.suffix.lstrip(".").upper()
    return info


def collect_outputs(src: dict) -> list:
    outputs = []
    for pattern in src["output_globs"]:
        for path in sorted(PROJECT_ROOT.glob(pattern)):
            outputs.append(_describe_output(path))
    return outputs


def run_script(relative_path: str, timeout_seconds: int = 300) -> dict:
    """Run an ingestion script as a subprocess; capture its outcome."""
    script = PROJECT_ROOT / relative_path
    if not script.exists():
        return {"script": relative_path, "status": "missing"}
    try:
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        return {
            "script": relative_path,
            "status": "timeout",
            "timeout_seconds": timeout_seconds,
        }
    return {
        "script": relative_path,
        "status": "passed" if result.returncode == 0 else "failed",
        "returncode": result.returncode,
        "tail": (result.stdout + result.stderr).strip().splitlines()[-5:],
    }


def build_manifest(run: bool, include_flags: set, only: list) -> dict:
    generated_at = datetime.now().isoformat()
    entries = []
    for src in SOURCES:
        if only and src["source_id"] not in only:
            continue
        entry = {
            key: value
            for key, value in src.items()
            if key not in ("enabled_by_default", "include_flag", "output_globs", "timeout_seconds")
        }

        requested = src["enabled_by_default"] or src.get("include_flag") in include_flags
        will_run = run and requested
        if src.get("blocked_reason") and not requested:
            entry["run_status"] = "skipped_blocked"
        elif will_run:
            entry["run_status"] = "not_run"
        else:
            entry["run_status"] = "not_requested"

        if will_run:
            entry["extract_result"] = run_script(
                src["extractor"], src.get("timeout_seconds", 300)
            )
            if src["validator"]:
                entry["validate_result"] = run_script(
                    src["validator"], src.get("timeout_seconds", 300)
                )
            results = [entry["extract_result"]["status"]]
            if "validate_result" in entry:
                results.append(entry["validate_result"]["status"])
            entry["run_status"] = "completed" if all(s == "passed" for s in results) else "failed"

        outputs = collect_outputs(src)
        entry["outputs"] = outputs
        entry["output_count"] = len(outputs)
        entries.append(entry)

    return {
        "generated_at": generated_at,
        "project_root": str(PROJECT_ROOT),
        "data_layer": "Bronze",
        "source_count": len(entries),
        "sources": entries,
    }


def print_summary(manifest: dict):
    print("INGESTION MANIFEST SUMMARY")
    print("=" * 72)
    for entry in manifest["sources"]:
        csvs = [o for o in entry["outputs"] if o["path"].endswith(".csv")]
        rows = sum(o.get("data_rows", 0) for o in csvs)
        print(f"{entry['source_id']:28s} run={entry['run_status']:16s} "
              f"outputs={entry['output_count']} csv_rows={rows}")
        if entry.get("blocked_reason"):
            print(f"{'':28s} blocked: {entry['blocked_reason']}")
    print("=" * 72)


def main():
    parser = argparse.ArgumentParser(description="Run ingestion sources and write the Bronze manifest.")
    parser.add_argument("--run", action="store_true", help="Execute enabled extractors and validators.")
    parser.add_argument("--include-psa", action="store_true",
                        help="Also attempt the PSA extraction (blocked by HTTP 525 by default).")
    parser.add_argument("--include-osm", action="store_true",
                        help="Also download/extract the OSM Philippines PBF (~590 MB) and validate it.")
    parser.add_argument("--source", action="append", default=[],
                        help="Limit to a source id (repeatable).")
    args = parser.parse_args()

    include_flags = set()
    if args.include_psa:
        include_flags.add("psa")
    if args.include_osm:
        include_flags.add("osm")

    manifest = build_manifest(run=args.run, include_flags=include_flags, only=args.source)

    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    manifest_path = BRONZE_DIR / f"ingestion_manifest_{timestamp}.json"
    with open(manifest_path, "w", encoding="utf-8") as file:
        json.dump(manifest, file, indent=4)

    print_summary(manifest)
    print("Manifest saved:", manifest_path)

    failed = [e for e in manifest["sources"] if e["run_status"] == "failed"]
    if failed:
        print("FAILED sources:", [e["source_id"] for e in failed])
        sys.exit(1)


if __name__ == "__main__":
    main()

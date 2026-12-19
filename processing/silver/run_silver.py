
"""Run all Silver builders and write the Silver manifest.

Usage (from the repository root or the processing/silver directory):
    python processing/silver/run_silver.py

The manifest (data/silver/silver_manifest.json) records the Bronze inputs
with SHA-256 digests so any Silver file can be traced back to exact
Bronze snapshots. This module performs no external requests.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import PROJECT_ROOT, SILVER_DIR, now_iso, sha256_file  # noqa: E402
from build_silver_psa import build_psa_silver  # noqa: E402
from build_silver_mmda import build_mmda_silver  # noqa: E402
from build_silver_osm import build_osm_silver  # noqa: E402

MANIFEST_NAME = "silver_manifest.json"


def frame_summary(frame, output_path):
    return {
        "output": output_path.relative_to(PROJECT_ROOT).as_posix(),
        "rows": int(len(frame)),
        "columns": {
            column: str(dtype)
            for column, dtype in frame.dtypes.items()
        },
        "bytes": output_path.stat().st_size,
        "sha256": sha256_file(output_path),
    }


def write_manifest(datasets):
    manifest = {
        "data_layer": "Silver",
        "built_at": now_iso(),
        "source_policy": (
            "Built exclusively from Bronze snapshots under data/bronze/. "
            "No PSA API requests, PBF downloads, or PDF re-extractions "
            "were performed."
        ),
        "datasets": datasets,
    }

    manifest_path = SILVER_DIR / MANIFEST_NAME
    manifest_path.write_text(
        json.dumps(manifest, indent=4, ensure_ascii=False), encoding="utf-8"
    )
    print(f"SILVER MANIFEST: {manifest_path}")
    return manifest_path


def run_silver():
    print("SILVER PROCESSING STARTED")
    print("=" * 50)

    print("\n[1/3] PSA road crashes")
    psa_frame, psa_info = build_psa_silver()
    psa_datasets = {
        "psa_road_crashes": {
            **frame_summary(
                psa_frame, PROJECT_ROOT / psa_info["output"]
            ),
            "bronze_input": {
                "file": psa_info["csv_file"],
                "path": f"data/bronze/psa/{psa_info['csv_file']}",
                "sha256": sha256_file(
                    SILVER_DIR.parent / "bronze" / "psa" / psa_info["csv_file"]
                ),
            },
        }
    }

    print("\n[2/3] MMDA AADT observations")
    mmda_frame = build_mmda_silver()
    mmda_datasets = {
        "mmda_aadt_observations": frame_summary(
            mmda_frame, SILVER_DIR / "mmda" / "mmda_aadt_observations.parquet"
        )
    }

    print("\n[3/3] OpenStreetMap roads and transport stops")
    osm_info = build_osm_silver()
    osm_datasets = {
        "osm_roads": frame_summary(
            osm_info["roads"]["frame"], osm_info["roads"]["output"]
        )
        | {
            "bronze_input": {
                "file": osm_info["roads"]["bronze_file"],
                "bytes": osm_info["roads"]["bytes"],
                "sha256": osm_info["roads"]["sha256"],
            }
        },
        "osm_transport_stops": frame_summary(
            osm_info["stops"]["frame"], osm_info["stops"]["output"]
        )
        | {
            "bronze_input": {
                "file": osm_info["stops"]["bronze_file"],
                "bytes": osm_info["stops"]["bytes"],
                "sha256": osm_info["stops"]["sha256"],
            }
        },
        "osm_run": osm_info["run_dir"],
    }

    print("\n" + "=" * 50)
    write_manifest({**psa_datasets, **mmda_datasets, **osm_datasets})
    print("\nSILVER PROCESSING COMPLETED")


if __name__ == "__main__":
    run_silver()

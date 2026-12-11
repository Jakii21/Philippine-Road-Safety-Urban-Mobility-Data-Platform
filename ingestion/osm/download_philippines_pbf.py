"""Download the Geofabrik Philippines PBF snapshot into the Bronze layer.

The raw PBF is preserved unmodified together with a metadata JSON that records
the source URL, retrieval time, HTTP headers, file size and SHA-256 checksum.

Usage (from the project root):

    .\\venv\\Scripts\\python.exe ingestion\\osm\\download_philippines_pbf.py

    # Re-download even if a snapshot already exists:
    .\\venv\\Scripts\\python.exe ingestion\\osm\\download_philippines_pbf.py --force

The file is large (~590 MB) and is ignored by Git; keep it locally.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import requests

from osm_common import (
    ATTRIBUTION,
    COPYRIGHT_URL,
    DATA_LAYER,
    GEOFABRIK_PAGE,
    LICENSE,
    PBF_FILENAME,
    PBF_URL,
    PHILIPPINES_ROOT,
    SOURCE_NAME,
    find_latest_pbf,
    iso_now,
    relative_to_project,
    retrieval_dir,
    sha256_file,
    write_json,
)

MAX_ATTEMPTS = 3
CHUNK_SIZE = 1024 * 1024


def _build_metadata(target: Path, retrieved_at: str, headers: dict) -> dict:
    return {
        "source_name": SOURCE_NAME,
        "source_url": PBF_URL,
        "source_page": GEOFABRIK_PAGE,
        "source_file": PBF_FILENAME,
        "source_path": relative_to_project(target),
        "retrieved_at": retrieved_at,
        "http_last_modified": headers.get("Last-Modified"),
        "content_length": headers.get("Content-Length"),
        "file_size_bytes": target.stat().st_size,
        "sha256": sha256_file(target),
        "format": "PBF (Protocolbuffer Binary Format)",
        "license": LICENSE,
        "attribution": ATTRIBUTION,
        "copyright_url": COPYRIGHT_URL,
        "data_layer": DATA_LAYER,
        "download_method": "HTTP GET streaming via requests",
        "notes": (
            "Raw Geofabrik Philippines snapshot preserved unmodified. "
            "Do not commit this file to GitHub (see .gitignore)."
        ),
    }


def download_pbf(force: bool = False, url: str = PBF_URL) -> Path:
    """Return the local PBF path, downloading it first when necessary."""
    # Reuse the newest snapshot across retrieval dates. A custom --url is
    # treated as a separate source and always downloaded.
    existing = find_latest_pbf() if (not force and url == PBF_URL) else None
    if existing is not None:
        target = existing
        target_dir = target.parent
        metadata_path = target_dir / "metadata.json"
        print(f"Existing PBF found: {relative_to_project(target)}")
        if metadata_path.exists():
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            expected = metadata.get("sha256")
            if expected and expected != sha256_file(target):
                print("WARNING: existing PBF checksum does not match metadata.")
        else:
            metadata = _build_metadata(target, retrieved_at=iso_now(), headers={})
            write_json(metadata_path, metadata)
            print(f"Wrote missing metadata: {relative_to_project(metadata_path)}")
        return target

    target_dir = retrieval_dir(PHILIPPINES_ROOT)
    target = target_dir / PBF_FILENAME
    metadata_path = target_dir / "metadata.json"

    target_dir.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    if part.exists():
        part.unlink()

    print(f"Downloading {url}")
    last_error: Exception | None = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            with requests.get(url, stream=True, timeout=(30, 300)) as response:
                response.raise_for_status()
                total = int(response.headers.get("Content-Length", 0) or 0)
                downloaded = 0
                last_percent = -1
                with open(part, "wb") as file:
                    for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                        if not chunk:
                            continue
                        file.write(chunk)
                        downloaded += len(chunk)
                        if total:
                            percent = int(downloaded / total * 100)
                            if percent >= last_percent + 10 or downloaded == total:
                                print(
                                    f"  {downloaded / 1e6:8.1f} / {total / 1e6:.1f} MB"
                                    f" ({percent:3d}%)"
                                )
                                last_percent = percent
                if total and downloaded != total:
                    raise IOError(f"Incomplete download: {downloaded} of {total} bytes")

                part.replace(target)
                metadata = _build_metadata(
                    target,
                    retrieved_at=iso_now(),
                    headers=response.headers,
                )
                write_json(metadata_path, metadata)
                print(f"PBF saved: {relative_to_project(target)}")
                print(f"Metadata saved: {relative_to_project(metadata_path)}")
                print(f"SHA-256: {metadata['sha256']}")
                return target
        except (requests.RequestException, OSError) as exc:
            last_error = exc
            print(f"Attempt {attempt} failed: {exc}")
            if part.exists():
                part.unlink()
            if attempt < MAX_ATTEMPTS:
                delay = 2 ** attempt
                print(f"Retrying in {delay} seconds...")
                time.sleep(delay)

    raise RuntimeError(f"Download failed after {MAX_ATTEMPTS} attempts: {last_error}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download even if a PBF snapshot already exists.",
    )
    parser.add_argument(
        "--url",
        default=PBF_URL,
        help="Override the PBF URL (useful for testing a smaller extract).",
    )
    args = parser.parse_args()
    try:
        download_pbf(force=args.force, url=args.url)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()


"""Shared helpers for Silver layer processing.

All Silver builders work exclusively from Bronze artifacts already present
in data/bronze/. They never call the PSA API or re-download source files.
"""

import csv
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SILVER_DIR = PROJECT_ROOT / "data" / "silver"


def sha256_file(path):
    """Return the SHA-256 hex digest of a file, read in 1 MB chunks."""

    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def parse_aadt_value(value):
    """Parse an AADT count from Bronze CSV text into a Python int.

    Handles thousands separators ("63,533"), parenthesized negatives
    ("(94)"), and float-lookalike strings from PDF word reconstruction
    ("89740.0"). Raises ValueError on anything unparseable.
    """

    text = str(value).strip().replace(",", "")
    negative = False

    if text.startswith("(") and text.endswith(")"):
        negative = True
        text = text[1:-1].strip()

    if not text:
        raise ValueError(f"Empty AADT value: {value!r}")

    number = float(text)
    if not number.is_integer():
        raise ValueError(f"Non-integer AADT value: {value!r}")

    result = int(number)
    return -result if negative else result


def parse_percentage(value):
    """Parse a growth percentage; parenthesized values are negative."""

    text = str(value).strip().replace(",", "")
    negative = text.startswith("(") and text.endswith(")")

    if negative:
        text = text[1:-1]

    result = float(text)
    return -result if negative else result


def read_bronze_rows(csv_path):
    """Read a Bronze CSV with the stdlib csv module (handles wrapped quotes)."""

    with open(csv_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file)
        header = next(reader)
        rows = [row for row in reader if row and any(cell.strip() for cell in row)]

    return header, rows


def latest_bronze(pattern, metadata_transform=None):
    """Return (data_file, metadata_file) for the newest Bronze extract.

    Selects the highest embedded timestamp so re-runs never shadow older
    snapshots. metadata_transform converts the data file name to its
    metadata file name; the default handles *_aadt_* -> *_metadata_*.
    """

    candidates = sorted(PROJECT_ROOT.glob(pattern))

    if not candidates:
        raise FileNotFoundError(f"No Bronze files match {pattern!r}")

    latest = candidates[-1]

    if metadata_transform is not None:
        metadata_name = metadata_transform(latest.name)
    else:
        metadata_name = latest.name.replace(
            "_aadt_", "_metadata_"
        ).replace(".csv", ".json")

    metadata = latest.with_name(metadata_name)

    if not metadata.exists():
        raise FileNotFoundError(
            f"Missing metadata for {latest.name}: {metadata.name}"
        )

    return latest, metadata


def read_metadata(metadata_path):
    return json.loads(metadata_path.read_text(encoding="utf-8"))


def write_parquet(frame, output_path):
    """Write a pandas DataFrame to Parquet and return its row count."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(output_path, engine="pyarrow", index=False)
    return len(frame)


def now_iso():
    return datetime.now().astimezone().isoformat()


def bronze_provenance(dataset_dir, timestamp):
    """List Bronze files for one ingestion run's timestamp, with hashes."""

    files = []
    directory = PROJECT_ROOT / "data" / "bronze" / dataset_dir

    for path in sorted(directory.glob(f"*{timestamp}*")):
        if path.suffix in {".csv", ".json"}:
            files.append(
                {
                    "file": path.as_posix(),
                    "bytes": path.stat().st_size,
                    "sha256": sha256_file(path),
                }
            )

    return files

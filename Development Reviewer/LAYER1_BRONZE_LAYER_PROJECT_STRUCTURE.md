# Layer 1: Ingestion (Bronze Layer) — Project Directory Organization & Execution

> **Role:** Senior Data Engineer & Software Architect
> **Audience:** Intermediate data engineer building a production-ready pipeline.
> **Grounding:** This document describes the *actual* layout of the Philippine Road Safety & Urban Mobility Data Platform (`ingestion/`, `data/bronze/`, `pipeline/`, `logs/`) and extracts a reusable **blueprint** from it.

---

## 1. Directory Tree Overview

```text
project_root/
│
├── ingestion/                                # ── LAYER 1 CODE (scripts + shared helpers) ──
│   │
│   ├── run_ingestion.py                       # ★ ORCHESTRATOR / ENTRY POINT
│   │      declarative SOURCES registry, subprocess runner,
│   │      per-source validators, Bronze manifest writer
│   │
│   ├── mmda/                                  # source A: MMDA AADT report (PDF → CSV)
│   │   ├── save_table_1_bronze.py             # extractor + writer (one per table, 1–7)
│   │   ├── ...
│   │   ├── save_table_7_bronze.py
│   │   ├── validate_table_1.py                # per-source validator (structural checks)
│   │   └── ...
│   │
│   ├── psa/                                   # source B: PSA OpenSTAT API (JSON → CSV)
│   │   ├── Extract_psa.py                     # API client with retry/backoff config
│   │   └── metadata.json                      # source-level metadata snapshot
│   │
│   └── osm/                                   # source C: OSM PBF (~590 MB, streaming parse)
│       ├── osm_common.py                      # ★ SHARED UTILITIES + source config
│       │      (paths, timestamps, sha256, partition dirs, json writer)
│       ├── download_philippines_pbf.py        # large-file retrieval
│       ├── extract_metro_manila.py            # PBF → GeoJSON (roads, transport stops)
│       ├── run_osm_ingestion.py               # combined entry point for this source
│       └── validate_osm.py
│
├── pipeline/
│   └── run_pipeline.ps1                       # end-to-end runner: Bronze → Silver → Gold → dbt
│
├── data/bronze/                               # ── RAW LANDING ZONE (data only, no code) ──
│   ├── mmda/
│   │   ├── table_1_aadt_20261222_234837.csv       # raw data, batch-stamped
│   │   ├── table_1_metadata_20261222_234837.json  # paired metadata envelope
│   │   └── ...
│   ├── psa/
│   │   ├── psa_road_crashes_20261211_175538.csv
│   │   └── psa_metadata_20261211_175538.json
│   ├── openstreetmap/
│   │   ├── philippines/retrieved_at=2026-12-11/   # partitioned by RETRIEVAL DATE
│   │   │   ├── philippines-latest.osm.pbf
│   │   │   └── metadata.json
│   │   └── metro_manila/retrieved_at=2026-12-11/
│   │       ├── roads.geojson
│   │       ├── transport_stops.geojson
│   │       ├── feature_summary.csv
│   │       └── metadata_20261211_172857.json
│   └── ingestion_manifest_20261222_234908.json    # run-level manifest (provenance ledger)
│
├── logs/
│   ├── pipeline_20261222_234835.log           # timestamped run log (stdout/stderr capture)
│   └── pipeline_steps.txt                     # step summary: OK / FAILED / SKIPPED per step
│
├── .env                                       # secrets (DB credentials) — gitignored, never in data/
└── venv/                                      # Python environment (python.exe used by pipeline)
```

**Key layout principles visible in this tree:**

- **Code and data are strictly separated.** `ingestion/` holds *only* executable logic; `data/bronze/` holds *only* landed artifacts. Nothing writes code into the data zone and vice versa.
- **One folder per source.** Each source directory (`mmda/`, `psa/`, `osm/`) bundles its extractor, validator, and source-specific metadata together — the natural unit for adding, deleting, or upgrading a source.
- **Every landed data file has a timestamp stamp** (`_YYYYMMDD_HHMMSS`) **and a paired metadata JSON** with the *same* stamp. Two files share a stamp only because they were written in the same run.
- **Heavy/retrieved artifacts are date-partitioned** (`retrieved_at=2026-12-11/`) so re-retrievals accumulate as new partitions instead of overwriting history.

---

## 2. Component-by-Component Breakdown

### 2.1 — Orchestrator / Entry Point: `ingestion/run_ingestion.py`

**Role:** The single place that knows *every* source and *what should happen* to each. It is deliberately thin — it contains **no extraction logic**. It does four things:

1. **Holds a declarative source registry** (`SOURCES`: a list of dicts). Each entry declares:
   - `source_id`, `provider`, `dataset`, `original_source` — *provenance facts*,
   - `extractor` + `validator` — the script paths to run,
   - `enabled_by_default` / `include_flag` — opt-in gating for expensive or blocked sources,
   - `timeout_seconds` — per-source time budget,
   - `output_globs` — expected landed artifacts (used to verify outputs exist),
   - `blocked_reason` — a documented reason a source is intentionally off (e.g., "PSA API returns HTTP 525").
2. **Runs extractors and validators as subprocesses** (`subprocess.run([sys.executable, script], timeout=...)`).
   - *Why subprocesses?* A crashing extractor **cannot take down the orchestrator** — failure is captured as a status record (`passed` / `failed` / `timeout` / `missing`) instead of an unhandled exception, and per-source timeouts are trivial to enforce.
3. **Writes the run manifest** — `data/bronze/ingestion_manifest_<timestamp>.json` recording, per source: run status, script tails (last 5 stdout lines), and the full list of landed outputs with byte sizes, CSV headers, and row counts.
4. **Fails loudly**: if any source's status is `failed`, the process **exits with code 1**, so the pipeline runner (`run_pipeline.ps1`) stops the pipeline.

**Inputs:** CLI flags (`--run`, `--include-osm`, `--include-psa`, `--source <id>`). **Outputs:** the manifest JSON, a console summary, and an exit code.

### 2.1b — Pipeline runner: `pipeline/run_pipeline.ps1`

**Role:** The human-facing entry point. Wraps every layer in a `Step` block that **tees all output to `logs/pipeline_<timestamp>.log`** and appends one line per step to `logs/pipeline_steps.txt` (`OK / FAILED / SKIPPED`). Ingestion is its step 1: `python ingestion\run_ingestion.py --run`. Options (`-SkipIngestion`, `-IncludeOsm`, `-SkipDbt`) let operators re-run downstream layers from existing Bronze snapshots without touching external sources — which is only safe *because* Bronze is a durable, replayable store.

**Inputs:** switches + a running Docker Postgres. **Outputs:** logs, step summary, pipeline exit code.

### 2.2 — Extraction Scripts (source folders)

Each source folder contains **one or more self-contained extraction scripts** plus optional validators. They differ only in *how* they get data; the contract they all share is: **read from source → write batch-stamped CSV + metadata JSON into `data/bronze/<source>/` → print a short result → exit 0/1.**

| Script | Technique | What makes it source-specific |
|---|---|---|
| `mmda/save_table_N_bronze.py` | **PDF table extraction** (`pdfplumber` against `MMDA AADT Report.pdf`) | Table index, page, header-skip rows, column names; deterministic against the same PDF (safe to re-run) |
| `psa/Extract_psa.py` | **API request** (`requests.post` to PSA OpenSTAT PXWeb) | Query payload (characteristics × year codes), **retry config** (`MAX_RETRIES=3`, `TIMEOUT=90`) for the flaky HTTP 525 endpoint |
| `osm/download_philippines_pbf.py` + `extract_metro_manila.py` | **Large-file download** then **streaming binary parse** (PBF → GeoJSON with a node-location index) | ~590 MB artifact, Metro Manila bounding box, transport-stop tag catalogue, `retrieved_at=` partition |
| `mmda/validate_table_N.py`, `osm/validate_osm.py` | **Structural validation** | Recomputes growth volumes/totals from raw values, spot-checks known figures — *checks only, never rewrites* landed data |

**Inputs:** the raw source artifact (PDF on disk, live API, PBF download) + source constants. **Outputs:** landed CSV/GeoJSON + paired metadata JSON, plus stdout captured by the orchestrator.

> Validators are part of Bronze (not Silver): they **assert** structural invariants and record pass/fail, but they do **not** transform or "fix" values. A failing validator is recorded in the manifest as a `failed` run — evidence is preserved, nothing is papered over.

### 2.3 — Configuration & Secrets

This project uses a **pragmatic split** rather than one giant `config.yaml`:

- **Source registry as code** — the `SOURCES` list in `run_ingestion.py` *is* the pipeline configuration: per-source extractor/validator paths, timeouts, gating flags, blocked reasons. Reviewing config = reviewing the diff; no separate config drift to worry about.
- **Per-source constants** at the top of each extractor (API URL, query codes, `MAX_RETRIES`, PBF URL, bounding box). For one source, a constants block beats an indirection layer; the rule is that **nothing secret and nothing source-wide** lives here.
- **Shared source config module** — `osm/osm_common.py` holds OSM-wide constants (URLs, license/attribution strings, bbox, transport-stop tags) imported by all four OSM scripts, so a URL change is a one-file edit.
- **Secrets in `.env`** — `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` (consumed by Docker/dbt/warehouse steps). `.gitignore` keeps it out of VCS; **no extractor touches `.env`** — extraction needs no secrets today, and if a future API key is required it belongs in `.env`, read via `os.environ`/`dotenv`, never hardcoded or committed.
- **Source metadata snapshot** — `psa/metadata.json` freezes what the source returned (query params, timestamps) at extraction time, so Bronze records remain self-describing years later.

### 2.4 — Shared Utilities / Helpers: `ingestion/osm/osm_common.py`

The shared-helper role, in concrete terms:

| Helper | Job |
|---|---|
| `PROJECT_ROOT`, `BRONZE_ROOT`, … | **Canonical path resolution** — every script computes locations from `Path(__file__).resolve().parents[n]`, so the tree can be cloned anywhere |
| `iso_now()` / `timestamp()` | **Batch stamping** — `20261211_172857`-style names that pair data + metadata files |
| `retrieval_dir(root)` | **Date partitioning** — returns `.../retrieved_at=YYYY-MM-DD/` so each retrieval gets its own folder |
| `sha256_file(path)` | **Integrity fingerprinting** of the ~590 MB PBF (chunked hash; result stored in metadata) |
| `find_latest_pbf()` | **Idempotent reuse** — a second run finds the existing PBF and skips the 590 MB download |
| `write_json(path, data)` | **Writer helper** — creates parent dirs, writes pretty UTF-8 JSON |
| `in_bbox()`, `stop_kind()`, `bbox_polygon()` | Domain helpers (NCR clipping, transport-stop classification) shared by extract + validate |

> **Note:** not every source folder has its own `*_common.py` — `mmda/` and `psa/` are small enough that constants stay local. **Promote to a shared module the moment two scripts need the same value** (that's exactly why `osm_common.py` exists, since four scripts share OSM constants). A central `ingestion/utils.py` (logger, retry, atomic CSV writer, metadata tagger) is the natural next step for a larger platform — see the blueprint in §4.

### 2.5 — Raw Storage / Landing Zone: `data/bronze/`

- **One subfolder per source** (`mmda/`, `psa/`, `openstreetmap/`); OSM further splits into `philippines/` (raw PBF) and `metro_manila/` (derived GeoJSON) because retrieval and extraction are distinct stages.
- **Batch-stamped filenames**: `table_1_aadt_YYYYMMDD_HHMMSS.csv` + `table_1_metadata_YYYYMMDD_HHMMSS.json` — the identical stamp is the **batch ID**: it binds data, metadata, and run together. Re-runs *append* new stamped files; history is never overwritten (the 12-10 / 12-11 / 12-22 stamps in the manifest show multiple runs coexisting).
- **Date-partitioned directories** for heavy retrievals: `openstreetmap/*/retrieved_at=2026-12-11/` — a directory-per-retrieval convention that scales to many retrievals without clobbering.
- **Run manifest** at the zone root: `ingestion_manifest_<timestamp>.json` — the **provenance ledger** of a run (who, what, status, every output with size/headers/rows). Downstream layers and auditors start here.
- **Metadata envelope content** (see `table_1_metadata_*.json`): `source_name`, `source_url`, `source_file`, `table_description`, `source_page`, `extracted_at` (ISO-8601), `extracted_records`, `columns`, `extraction_method`, `data_layer: "Bronze"`. For OSM, additionally SHA-256, license/attribution, and feature counts.

---

## 3. End-to-End Execution Flow

Step-by-step from "the operator runs the pipeline" to "raw data is safely on disk":

```text
run_pipeline.ps1 ──► run_ingestion.py ──► [per source] extractor subprocess ──► validator subprocess
      │                    │                     │                                │
      │                    │                     ▼                                ▼
      │                    │              lands CSV + metadata JSON          pass/fail recorded
      │                    ▼                                                 in the manifest
      │            writes ingestion_manifest_<ts>.json  ──►  exit 0 or 1
      ▼
logs/pipeline_<ts>.log + logs/pipeline_steps.txt
```

1. **Prerequisites (pipeline step 0).** `run_pipeline.ps1` verifies the Docker Postgres container is up and the venv `python.exe` exists. Both failures abort *before* any step runs. `$ErrorActionPreference = 'Stop'` + `Set-StrictMode` make the whole script fail-fast.
2. **Log capture starts.** `logs/pipeline_<YYYYMMDD_HHMMSS>.log` is created; every step's stdout/stderr is **teed** into it, and one `OK / FAILED / SKIPPED` line per step is appended to `logs/pipeline_steps.txt` — so "which step broke?" is answered in one file, without scrolling.
3. **Orchestrator boots.** `python ingestion\run_ingestion.py --run` loads the `SOURCES` registry and computes, for each source, whether it should run (`enabled_by_default`, opt-in `include_flag`, `--source` filter).
4. **Per source, extraction subprocess.** Each extractor is launched with the venv Python and a **per-source timeout**. Inside a typical extractor (e.g., PSA): build the API payload → POST with **retry/backoff** (`MAX_RETRIES=3`, `TIMEOUT=90`) → on success, serialize the response to CSV.
5. **Landing with batch stamp.** The extractor mints **one timestamp** (`datetime.now().strftime("%Y%m%d_%H%M%S")`) and writes the data file (`table_1_aadt_<ts>.csv`) **and** its metadata twin (`table_1_metadata_<ts>.json`) with the *same* stamp — the **batch ID**. For OSM, heavy artifacts go into a **date partition** (`retrieved_at=YYYY-MM-DD/`), and a second run **reuses** the existing PBF via `find_latest_pbf()` instead of re-downloading.
6. **Metadata enrichment happens on write.** The metadata JSON is written *in the same step, same folder* as the data: `extracted_at` (UTC/local ISO-8601), `source_url`, `source_file`, `extraction_method`, `extracted_records`, `columns`, ODbL license/attribution for OSM, SHA-256 for the PBF. The landed record is now **self-describing** — any auditor can answer "where, when, how" without touching the source.
7. **Validation subprocess (if configured).** E.g., `validate_table_1.py` recomputes growth volumes and grand totals from the *just-landed* raw values and spot-checks known figures. **Pass → recorded; fail → the source's `run_status` becomes `failed`.** Validators never edit the data; a failure is evidence, not a fix.
8. **Failure handling & isolation.** `run_script()` converts every outcome into a status dict — `passed` / `failed` (with return code + last 5 stdout lines) / `timeout` / `missing` — so **one broken source never aborts the others**; the orchestrator finishes all requested sources, then:
   - **collects outputs** via each source's `output_globs` (bytes, CSV headers, row counts),
   - **writes the manifest** `data/bronze/ingestion_manifest_<ts>.json` (the run's complete provenance ledger, including `skipped_blocked` entries and their reasons),
   - **prints a summary** and **`sys.exit(1)` if anything failed** — the pipeline runner then halts at the ingestion step, and `logs/pipeline_steps.txt` points at the exact log file.
9. **Idempotent re-runs.** Because extractors are deterministic per input artifact (PDF), or reuse existing downloads (PBF), and landed files are *stamped rather than overwritten*, re-running after a failure is safe: completed sources just add another stamped batch, and the manifest records the new run. Recovery is documented in `docs/PIPELINE_RECOVERY.md`.

**Where metadata is attached (summary):** batch stamp at *file-creation time* (step 5), enrichment fields at *write time* (step 6), run-level provenance at *manifest time* (step 8) — three layers of metadata, all machine-readable, none of it in the data columns.

---

## 4. Minimal Code Blueprint

Four short, **connected** snippets: **config drives everything, extractor fetches, writer lands, orchestrator glues**. (Production-oriented distillation of the real code — §2 documents what the repo does today, §4 shows the target shape. Main deltas: a central `ingestion/config.py` registry instead of constants scattered per script, a shared `utils.py`, and **atomic temp-file writes**.)

### 4.1 — `ingestion/config.py` — the source registry (single source of truth)

```python
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"


@dataclass(frozen=True)
class SourceConfig:
    source_id: str
    bronze_dir: Path                                # BRONZE_DIR / "mmda"
    extractor: Callable[[], list]                   # () -> rows (list of dicts)
    validator: Optional[Callable[[str], None]] = None   # raise -> failed
    max_retries: int = 3
    timeout_seconds: int = 300
    enabled_by_default: bool = True
    blocked_reason: Optional[str] = None


# The registry: adding a source = adding one entry + one extractor module.
SOURCES: list[SourceConfig] = [
    SourceConfig("mmda_aadt", BRONZE_DIR / "mmda",
                 extractor=extract_mmda, validator=validate_mmda),
    SourceConfig("psa_crashes", BRONZE_DIR / "psa",
                 extractor=extract_psa,
                 blocked_reason="PSA API returns HTTP 525 (see docs/PSA_INGESTION_STATUS.md)"),
]
```

### 4.2 — `ingestion/extractors/psa.py` — extraction with retry (source-specific)

```python
import requests
from ingestion.utils import retry_with_backoff

API_URL = "https://openstat.psa.gov.ph/PXWeb/api/v1/en/DB/3S/C17/0081H2BRCI0.px"
QUERY = {"query": [{"code": "Year", "selection": {"filter": "item", "values": ["5", "6"]}}],
         "response": {"format": "csv"}}


def extract_psa() -> list[dict]:
    """Pull the PSA road-crash table. Retries transient failures; lands nothing on total failure."""
    def fetch():
        resp = requests.post(API_URL, json=QUERY,
                             headers={"Content-Type": "application/json"}, timeout=90)
        resp.raise_for_status()
        return resp.json()

    return retry_with_backoff(fetch, attempts=3, base_delay=5.0)
```

### 4.3 — `ingestion/writers.py` — atomic landing + metadata envelope (the shared writer)

```python
import csv, json
from datetime import datetime, timezone
from pathlib import Path


def land_batch(source_dir: Path, rows: list[dict], source_meta: dict) -> dict:
    """Write data + paired metadata as ONE batch. Returns the manifest entry."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")      # the BATCH ID
    data_f = source_dir / f"data_{stamp}.csv"
    meta_f = source_dir / f"metadata_{stamp}.json"
    source_dir.mkdir(parents=True, exist_ok=True)

    tmp = data_f.with_suffix(".tmp")                       # write-then-rename: a crash
    with open(tmp, "w", newline="", encoding="utf-8") as fh:  # leaves .tmp, never a half-written
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))  # final file (atomic on same volume)
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(data_f)

    source_meta.update({"extracted_at": datetime.now(timezone.utc).isoformat(),
                        "extracted_records": len(rows), "data_layer": "Bronze"})
    meta_f.write_text(json.dumps(source_meta, indent=4), encoding="utf-8")
    return {"path": data_f.name, "bytes": data_f.stat().st_size,
            "data_rows": len(rows), "metadata_path": meta_f.name}
```

### 4.4 — `ingestion/run_ingestion.py` — the orchestrator (glue + manifest)

```python
import json
from datetime import datetime
from ingestion.config import SOURCES, BRONZE_DIR
from ingestion.writers import land_batch


def main() -> None:
    manifest = {"generated_at": datetime.now().isoformat(), "data_layer": "Bronze",
                "sources": []}
    for src in SOURCES:
        entry = {"source_id": src.source_id}
        if not src.enabled_by_default:
            entry["run_status"] = "skipped"
            if src.blocked_reason:
                entry["blocked_reason"] = src.blocked_reason
        else:
            try:
                rows = src.extractor()                               # 1. extract (retries inside)
                out = land_batch(src.bronze_dir, rows, meta_for(src))  # 2. land (stamp + envelope)
                if src.validator:
                    src.validator(out["path"])                        # 3. validate (raise -> failed)
                entry.update({"run_status": "completed", "outputs": [out]})
            except Exception as exc:                                 # isolate: record, don't die
                entry.update({"run_status": "failed", "error": str(exc)})
        manifest["sources"].append(entry)

    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    (BRONZE_DIR / f"ingestion_manifest_{stamp}.json").write_text(
        json.dumps(manifest, indent=4), encoding="utf-8")
    raise SystemExit(1 if any(s["run_status"] == "failed" for s in manifest["sources"]) else 0)
```

### How the pieces interact

```text
config.py (registry)  ──source specs──►  run_ingestion.py  ──calls──►  extractors/<source>.py
                                              │                              │ rows
                                              │                              ▼
                                              │                     writers.land_batch()
                                              │                     (batch stamp + metadata
                                              │                      envelope + atomic write)
                                              ▼
                              data/bronze/<source>/ + ingestion_manifest_<ts>.json
```

- **Config is data, not logic**: the registry *declares* who/what/when; only extractors contain *how*. A new source touches at most two files.
- **The writer is the auditability seam**: batch ID, metadata envelope, and atomicity all live in exactly one place, so no extractor can "forget" provenance.
- **The orchestrator is the failure boundary**: exceptions per source become manifest entries, and a single non-zero exit code keeps the PowerShell pipeline (or a CI runner) honest.



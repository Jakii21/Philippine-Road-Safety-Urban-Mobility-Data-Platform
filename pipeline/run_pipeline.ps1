# Pipeline runner: Bronze -> Silver -> Gold -> dbt (analytics)
#
# Repeatable end-to-end sequence for the Philippine Road Safety & Urban
# Mobility Data Platform. Every step fails fast and logs to
# logs/pipeline_<timestamp>.log. See docs/PIPELINE_RECOVERY.md for
# how to recover from a failed step.
#
# Usage (from the repository root, with the Docker PostgreSQL running):
#
#     powershell -File pipeline/run_pipeline.ps1
#
# Options:
#     -SkipIngestion   Rebuild Silver/Gold/dbt from the existing Bronze
#                     snapshots without touching any external source.
#     -IncludeOsm     Let ingestion download/extract the OSM PBF
#                     (~590 MB, first run only).
#     -SkipDbt        Stop after the Gold load.
#
# Notes:
#   - The PSA extractor is blocked by an upstream HTTP 525, so PSA
#     Bronze uses the available fallback dataset (see
#     docs/PSA_INGESTION_STATUS.md). Ingestion therefore re-runs only
#     the MMDA extractors + validators and refreshes the Bronze
#     manifest; it never invents values.
#   - The MMDA AADT extraction is deterministic against the PDF, so
#     re-running it is safe.

param(
    [switch]$SkipIngestion,
    [switch]$IncludeOsm,
    [switch]$SkipDbt
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $Root 'venv\Scripts\python.exe'
$Dbt = Join-Path $Root 'venv\Scripts\dbt.exe'
$LogDir = Join-Path $Root 'logs'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$LogFile = Join-Path $LogDir ("pipeline_{0}.log" -f (Get-Date -Format 'yyyyMMdd_HHmmss'))
$StepLog = Join-Path $LogDir 'pipeline_steps.txt'
Set-Content -Path $StepLog -Value "pipeline run started $(Get-Date -Format ISO8601LongTime)"

function Step {
    param([string]$Name, [scriptblock]$Command)
    $sw = [Diagnostics.Stopwatch]::StartNew()
    Write-Host "=== STEP: $Name ===" | Tee-Object -FilePath $LogFile -Append
    try {
        & $Command 2>&1 | Tee-Object -FilePath $LogFile -Append
        if ($LASTEXITCODE -ne 0) {
            throw "Step '$Name' exited with code $LASTEXITCODE"
        }
        $sw.Stop()
        Write-Host ("STEP {0} OK ({1:N0} s)" -f $Name, $sw.Elapsed.TotalSeconds) | Tee-Object -FilePath $LogFile -Append
        Add-Content -Path $StepLog -Value ("OK       {0,-12} {1:N0}s" -f $Name, $sw.Elapsed.TotalSeconds)
    }
    catch {
        $sw.Stop()
        Add-Content -Path $StepLog -Value ("FAILED   {0,-12} {1}" -f $Name, $_.Exception.Message)
        Add-Content -Path $StepLog -Value "full log: $LogFile"
        throw "Pipeline stopped at step '$Name': $($_.Exception.Message)"
    }
}

Push-Location $Root
try {
    # 0. Prerequisites ------------------------------------------------
    Step 'docker-check' {
        docker ps --format '{{.Names}}' | Where-Object { $_ -eq 'road_safety_postgres' } |
            ForEach-Object { 'road_safety_postgres running' }
        if (-not (docker ps --format '{{.Names}}' | Where-Object { $_ -eq 'road_safety_postgres' })) {
            throw 'road_safety_postgres is not running. Start it with: docker compose up -d'
        }
        Test-Path $Py
    }

    # 1. Ingestion (Bronze refresh) -----------------------------------
    if (-not $SkipIngestion) {
        $osmFlag = if ($IncludeOsm) { '--include-osm' } else { @() }
        Step 'ingestion' {
            & $Py 'ingestion\run_ingestion.py' '--run' @osmFlag
        }
    } else {
        Write-Host '=== STEP: ingestion (skipped) ==='
        Add-Content -Path $StepLog -Value 'SKIPPED  ingestion'
    }

    # 2. Silver -------------------------------------------------------
    Step 'silver' {
        & $Py 'processing\silver\run_silver.py'
    }

    # 3. Gold (DDL + loaders) ----------------------------------------
    Step 'gold-ddl' {
        & $Py 'warehouse\ddl\apply_gold_ddl.py'
    }
    Step 'gold-load-psa' {
        & $Py 'warehouse\loading\load_psa_crash_statistics.py'
    }
    Step 'gold-load-mmda' {
        & $Py 'warehouse\loading\load_mmda_aadt_observations.py'
    }
    Step 'gold-load-osm' {
        & $Py 'warehouse\loading\load_osm_dimensions.py'
    }

    # 4. dbt (staging + marts + tests) ------------------------------
    if (-not $SkipDbt) {
        Step 'dbt-build' {
            Set-Location (Join-Path $Root 'road_safety_analytics')
            & $Dbt 'build'
        }
    } else {
        Write-Host '=== STEP: dbt-build (skipped) ==='
        Add-Content -Path $StepLog -Value 'SKIPPED  dbt-build'
    }

    Write-Host ""
    Write-Host "PIPELINE COMPLETED successfully. Logs: $LogFile" | Tee-Object -FilePath $LogFile -Append
}
finally {
    Pop-Location
}

# OpenStreetMap Ingestion Status

## 1. Data source

- **Provider:** OpenStreetMap contributors
- **Extract:** Geofabrik Philippines PBF (`philippines-latest.osm.pbf`)
- **Download URL:** https://download.geofabrik.de/asia/philippines-latest.osm.pbf
- **Source page:** https://download.geofabrik.de/asia/philippines/index.html
- **Format:** PBF (Protocolbuffer Binary Format)
- **License:** Open Database License (ODbL) 1.0
- **Attribution:** © OpenStreetMap contributors
- **Copyright:** https://www.openstreetmap.org/copyright

OpenStreetMap is a geographic reference source. It supplies mapped roads,
classifications, names, geometries and transport stops; it does **not** supply
observed crashes, traffic volume or vehicle speeds.

## 2. Study area

The ingestion uses an approximate Metro Manila (NCR) bounding box:

| Bound | Value |
|---|---|
| `min_lon` | 120.90 |
| `min_lat` | 14.35 |
| `max_lon` | 121.15 |
| `max_lat` | 14.80 |

This is a padded area of interest, **not** an official administrative
boundary. A way is included when its geometry intersects the box, and its full
geometry is preserved even if it extends past the edge. Transport stops are
included when their node falls inside the box. Refining the study area to the
NCR boundary relation is a Silver-layer task.

Coordinates use **EPSG:4326 (WGS84)**.

## 3. Pipeline

1. Download the Geofabrik Philippines PBF into the Bronze layer.
2. Record source URL, retrieval timestamp, HTTP headers, file size and SHA-256
   checksum in `metadata.json`.
3. Stream the PBF once with `pyosmium`, building a node-location index so each
   way can be reconstructed into a geometry.
4. Write every `highway=*` way whose geometry intersects the study area, plus
   public transport stop nodes inside the study area.
5. Preserve every original OSM tag as a GeoJSON property.
6. Write counts, provenance and output checksums to metadata.

No value or geometry is estimated. The raw PBF is preserved unmodified.

## 4. Outputs

| Path | Description |
|---|---|
| `data/bronze/openstreetmap/philippines/retrieved_at=YYYY-MM-DD/philippines-latest.osm.pbf` | Raw Geofabrik snapshot (not committed to Git) |
| `data/bronze/openstreetmap/philippines/retrieved_at=YYYY-MM-DD/metadata.json` | Download provenance, size and SHA-256 |
| `data/bronze/openstreetmap/metro_manila/retrieved_at=YYYY-MM-DD/roads.geojson` | `highway=*` ways intersecting the study area |
| `data/bronze/openstreetmap/metro_manila/retrieved_at=YYYY-MM-DD/transport_stops.geojson` | Public transport stop nodes inside the study area |
| `data/bronze/openstreetmap/metro_manila/retrieved_at=YYYY-MM-DD/feature_summary.csv` | Counts by highway class and stop kind |
| `data/bronze/openstreetmap/metro_manila/retrieved_at=YYYY-MM-DD/metadata_YYYYMMDD_HHMMSS.json` | Extraction provenance, counts and output checksums |

Road geometries are `LineString` features in the way's source node order.
Stop geometries are `Point` features. A tag key that would collide with the
generated `osm_id`, `osm_type` or `stop_kind` properties is preserved with a
`tag_` prefix.

## 5. Commands

Run from the project root:

```powershell
# Full OSM ingestion (download only if no snapshot exists, then extract):
.\venv\Scripts\python.exe ingestion\osm\run_osm_ingestion.py

# Download only:
.\venv\Scripts\python.exe ingestion\osm\download_philippines_pbf.py

# Extract from an existing snapshot (default in-memory index):
.\venv\Scripts\python.exe ingestion\osm\extract_metro_manila.py

# Rebuild even when a valid extraction already exists:
.\venv\Scripts\python.exe ingestion\osm\extract_metro_manila.py --force-extract

# Validate the downloaded PBF and extracted layers:
.\venv\Scripts\python.exe ingestion\osm\validate_osm.py

# Run OSM through the shared ingestion runner/manifest:
.\venv\Scripts\python.exe ingestion\run_ingestion.py --run --include-osm
```

The first run downloads roughly 590 MB and takes about 16 minutes to extract on the current machine. Subsequent runs skip a valid extraction automatically; pass `--force-extract` to rebuild. The PBF and derived GeoJSON files are excluded by `.gitignore`; obtain the source independently when reviewing.

## 6. Validation

`ingestion/osm/validate_osm.py` checks:

- The PBF exists and matches its recorded size and SHA-256.
- Download metadata records the Geofabrik URL, ODbL license and attribution.
- Extraction metadata matches the PBF checksum, CRS and study-area bounds.
- Every output file matches its recorded size and SHA-256.
- `roads.geojson` is non-empty, contains only valid `LineString` geometries,
  every feature intersects the study area, and every feature has `osm_id` and
  `highway`.
- `transport_stops.geojson` contains only valid `Point` geometries inside the
  study area, each with `osm_id` and `stop_kind`.
- `feature_summary.csv` reconciles with the GeoJSON feature counts.
- Expected major roads (EDSA, Quezon Avenue, Commonwealth Avenue) are present
  by name.
- No `.part` files are left behind.

## 7. Status

| Step | Status |
|---|---|
| Dependency check (`osmium`, `shapely`, `ijson`) | Complete |
| Download + checksum metadata | Complete |
| Metro Manila road extraction | Complete |
| Transport stop extraction | Complete |
| Validation | Complete — all checks passed |
| Ingestion runner/manifest registration | Complete |

### First full run (2026-12-11)

| Item | Result |
|---|---|
| PBF size | 616,693,704 bytes (588.1 MB) |
| PBF SHA-256 | `7d01504f16cdcb29cdca11a28d878e04d4cea1bc65af0e23cf3e0b979bb046d1` |
| Road features | 218,966 |
| Road classes | 36 |
| Transport stops | 5,139 |
| Extraction time | 939.3 s (`flex_mem`) |
| Validator result | PASSED |

Largest road classes: residential (84,592), service (73,844), footway (22,854), tertiary (8,063), secondary (6,540) and primary (4,749). Transport stops are mostly `highway=bus_stop` (4,120), plus stop positions (516), platforms (222), stations (110) and related nodes.

`flex_mem` is the default because global OSM node IDs make a sparse disk index impractical for the full Philippines PBF. Use `--index sparse_file_array` only for small or renumbered extracts.

## 8. Licensing and repository rules

- OpenStreetMap data is © OpenStreetMap contributors and is available under
  the ODbL 1.0. Attribution is required and must be retained in derived
  products.
- The raw PBF and derived GeoJSON files are large local artifacts and are
  ignored by Git. The metadata JSON files are small and can be committed.
- Do not present OSM mapped features as observed traffic or crash data.

## 9. Limitations and next steps

- The bounding box is a pragmatic Metro Manila area of interest; refine it to
  the NCR administrative boundary in the Silver layer.
- Road classes are preserved exactly as tagged. Normalizing OSM classes to the
  project's analysis categories is a Silver-layer task.
- Intersections, traffic signals and corridor matching are not derived yet.
- OSM is a geographic reference only; any join to AADT or crash data must be
  documented and must not imply that the sources share a reporting grain.

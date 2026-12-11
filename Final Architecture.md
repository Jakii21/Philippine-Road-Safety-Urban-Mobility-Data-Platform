
# Philippine Road Safety & Urban Mobility Data Platform

This Mermaid graph is the architecture and lineage view for the Metro Manila pilot. The status colours distinguish repository evidence from planned platform components.

```mermaid
flowchart LR
    subgraph SOURCES[Official and open sources]
        S1[PSA OpenSTAT<br/>Road crash statistics<br/>2018-2024]
        S2[MMDA AADT PDF<br/>Traffic volume statistics<br/>2013 vs 2023]
        S3[OpenStreetMap / Geofabrik<br/>Road network reference]
    end

    subgraph INGESTION[Python ingestion]
        I1[PSA extractor<br/>POST API -> CSV]
        I2[MMDA extractor<br/>pdfplumber -> tables]
        I3[OSM extractor<br/>pyosmium -> GeoJSON]
    end

    subgraph BRONZE[Bronze: immutable source snapshots]
        B1[PSA metadata +<br/>test response]
        B2[MMDA Table 1<br/>AADT by thoroughfare]
        B3[MMDA Table 2<br/>AADT by vehicle type]
        B5[MMDA Table 3<br/>AADT by vehicle type overall]
        B6[MMDA Table 4<br/>AADT by vehicle purpose]
        B7[MMDA Table 5<br/>AADT Commonwealth Ave]
        B8[MMDA Table 6<br/>AADT EDSA]
        B9[MMDA Table 7<br/>AADT Quezon Ave]
        B4[OSM Philippines PBF +<br/>Metro Manila roads/stops]
    end

    subgraph QUALITY[Quality and provenance gates]
        Q1[Schema, metadata,<br/>row-count and CSV checks]
        Q2[MMDA structure,<br/>growth and subtotal checks]
        Q3[PSA seven-year completeness<br/>Pending: API Error 525]
        Q4[OSM checksum, geometry<br/>and feature-count checks]
    end

    subgraph SILVER[Silver: standardized analytical inputs]
        V1[Normalized Parquet datasets<br/>Planned]
    end

    subgraph WAREHOUSE[Warehouse and transformation]
        W1[PostgreSQL + PostGIS<br/>staging<br/>Planned]
        T1[dbt staging models<br/>and tests<br/>Planned]
        T2[dbt analytical models<br/>and lineage<br/>Planned]
    end

    subgraph GOLD[Gold: business-facing marts]
        G1[Crash trend mart<br/>PSA aggregates]
        G2[AADT comparison mart<br/>MMDA historical volumes]
        G3[Road network dimension<br/>OSM mapped features]
    end

    BI[Power BI Desktop<br/>Planned dashboard]
    ORCH[Apache Airflow<br/>Planned orchestration]

    S1 --> I1 --> B1
    S2 --> I2
    I2 --> B2 & B3 & B5 & B6 & B7 & B8 & B9
    S3 --> I3 --> B4

    B1 --> Q1 --> Q3
    B2 & B3 & B5 & B6 & B7 & B8 & B9 --> Q2
    B4 --> Q4
    Q2 --> V1
    Q3 --> V1
    Q1 --> V1
    Q4 --> V1

    V1 --> W1 --> T1 --> T2
    T2 --> G1
    T2 --> G2
    T2 --> G3
    G1 --> BI
    G2 --> BI
    G3 --> BI

    ORCH -. orchestrates .-> I1
    ORCH -. orchestrates .-> I2
    ORCH -. orchestrates .-> I3
    ORCH -. orchestrates .-> V1
    ORCH -. orchestrates .-> T2

    classDef complete fill:#dcfce7,stroke:#15803d,color:#14532d,stroke-width:2px
    classDef partial fill:#fef3c7,stroke:#b45309,color:#78350f,stroke-width:2px
    classDef planned fill:#dbeafe,stroke:#2563eb,color:#1e3a8a,stroke-width:2px
    classDef boundary fill:#f3f4f6,stroke:#6b7280,color:#1f2937,stroke-width:2px

    class S1,S2,S3,I1,I2,I3,B1,B2,B3,B4,B5,B6,B7,B8,B9,Q1,Q2,Q4 complete
    class Q3 partial
    class V1,W1,T1,T2,G1,G2,G3,BI,ORCH planned
    class SOURCES,INGESTION,BRONZE,QUALITY,SILVER,WAREHOUSE,GOLD boundary
```

## Status legend

- **Green — complete/evidenced:** PSA metadata and test response, MMDA Tables 1–7 Bronze extracts, the OSM Philippines PBF snapshot with the Metro Manila roads/transport-stops extraction, and local validation scripts for every source (with the ingestion runner/manifest at `ingestion/run_ingestion.py`).
- **Amber — partial/pending:** PSA extraction is configured for 2018–2024, but the multi-year request is pending while the PSA server returns HTTP 525.
- **Blue — planned:** Silver Parquet processing, PostgreSQL/PostGIS, dbt, Airflow, Gold marts, and Power BI delivery.

## Analytical guardrails

- PSA data is aggregated road-crash statistics, not individual geocoded crash events.
- MMDA AADT values are historical comparison figures, not a real-time congestion feed.
- OpenStreetMap supplies mapped geographic features; it does not supply observed crashes, traffic volume, or vehicle speed.
- Cross-source comparisons must respect time period, geography, classification, and aggregation level. The graph therefore shows pipeline lineage, not a causal relationship between crashes and traffic.

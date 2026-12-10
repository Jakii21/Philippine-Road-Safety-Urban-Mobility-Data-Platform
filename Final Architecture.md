
flowchart TD
    A[PSA OpenSTAT API]
    B[MMDA AADT PDF]
    C[OpenStreetMap PBF]

    A --> D1[Python PSA Ingestion]
    B --> D2[Python MMDA Ingestion]
    C --> D3[Python OSM Ingestion]

    D1 --> E[BRONZE: Raw Data]
    D2 --> E
    D3 --> E

    E --> F[Python Processing and Validation]
    F --> G[SILVER: Cleaned Parquet Data]

    G --> H[PostgreSQL + PostGIS Staging]
    H --> I[dbt Core Transformations and Tests]
    I --> J[GOLD: Analytical Data Marts]

    J --> K[Power BI Desktop]

    L[Apache Airflow] -. Orchestrates .-> D1
    L -. Orchestrates .-> D2
    L -. Orchestrates .-> D3
    L -. Orchestrates .-> F
    L -. Orchestrates .-> I

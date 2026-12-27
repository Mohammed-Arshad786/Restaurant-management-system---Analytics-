# Project architecture and data flow

This diagram describes the components present in this repository. It is a logical view of the project, not a deployed production architecture.

```mermaid
flowchart TD
    A[Eight source CSV files<br/>data/raw] --> B[Polars inspection]
    B --> C[Polars exact-row deduplication]
    C --> D[data/cleaned<br/>generated locally]
    A --> E[Python demand forecasting]
    E --> F[Backtesting and evaluation]
    F --> G[Forecast results and chart]
    A --> H[MySQL and Snowflake SQL]
    A --> I[dbt delivered revenue model]
    A --> J[Local Python API]
    J --> K[Postman collection]
    A --> L[Tableau workbook]
    H --> M[Business analysis]
    I --> M
    G --> M
    K --> M
    L --> M
```

## Component responsibilities

| Component | Responsibility | Current scope |
|---|---|---|
| `data/raw/` | Original source data | Eight synthetic CSV files |
| `scripts/` | Data inspection and exact duplicate removal | Polars scripts; cleaning output is generated in `data/cleaned/` |
| `forecast.py` | Item-level demand forecast | Four baseline methods, rolling-origin validation, seven-day horizon |
| `results/` | Reproducible sample outputs | Metrics, backtest, grouped metrics, forecast and chart |
| `sql/` | Relational analysis | MySQL and Snowflake query examples; assumes tables already exist |
| `dbt/` | Warehouse transformation | One delivered revenue model; dbt tests remain a next step |
| `api/` and `postman/` | API demonstration | Local read-only endpoints and Postman collection |
| `tableau/` | Dashboard communication | Packaged Tableau workbook |

## Important boundary

No cloud ingestion/orchestration or production deployment is implemented in this repository. The diagram must not be presented as an AWS Glue, PySpark, or live production pipeline.

# Restaurant Orders and Sales Analysis · Technical notes

A data analytics internship project on restaurant orders and sales. The main part forecasts **daily delivered units per menu item** with a simple and transparent baseline method written in Python. The repository also holds a dbt model, SQL scripts, a Postman collection with a local API, and a Tableau workbook.

> The dataset is synthetic (artificial). It contains no real customer information. See `data/DATASET_INFO.txt`.

## 1. Objective

- Read restaurant order data (June to November 2026).
- Build a daily demand history for each menu item (delivered orders only).
- Compare four simple forecasting methods using rolling-origin backtesting.
- Forecast the next 7 days and report honest accuracy metrics.

## 2. Dataset

Eight CSV files in `data/raw/`:

| File | Rows | Columns | Description |
|---|---:|---:|---|
| customers.csv | 250 | 4 | Customer profile and segment |
| deliveries.csv | 1,800 | 4 | Delivery time and status |
| inventory.csv | 10 | 9 | Ingredient stock snapshot |
| menu.csv | 12 | 5 | Menu items, price, food cost |
| orders.csv | 1,800 | 9 | Order-level transactions |
| order_items.csv | 3,602 | 6 | Items and quantities per order |
| payments.csv | 1,800 | 4 | Payment method and amount |
| promotions.csv | 3 | 5 | Promotion definitions |

The forecast uses only `orders.csv`, `order_items.csv` and `menu.csv`.

Entity-relationship diagram (made with dbdiagram.io, also in `diagrams/er_diagram.pdf`):

![ER diagram](diagrams/er_diagram.png)

## 3. Technologies

| Technology | Used for |
|---|---|
| Python 3.9 or newer (standard library) | Forecast script, tests, local API |
| Polars | Data cleaning and inspection scripts (`scripts/`) |
| Matplotlib | Forecast chart |
| dbt Core | One model: revenue by customer segment (`dbt/`) |
| Snowflake SQL and MySQL | Query scripts (`sql/`) |
| Postman | API collection and screenshot (`postman/`, `api/`) |
| Tableau | Workbook with 4 dashboards (`tableau/`) |

## 4. Folder structure

```
restaurant-analytics/
    api/                     local API for the Postman demo
    assets/                  dashboard summaries and workflow diagram
    data/
        raw/                 8 original CSV files
        DATASET_INFO.txt     dataset description
    dbt/restaurant_analytics_dbt/   dbt project (1 model)
    diagrams/                ER diagram (PNG and PDF)
    docs/                    channel views, data dictionary, KPI catalogue,
                             model card, governance checklist, runbook,
                             test evidence
    postman/                 Postman collection and response screenshot
    results/                 sample outputs from one forecast run
    scripts/                 Polars cleaning and inspection scripts
    sql/                     MySQL and Snowflake scripts
    tableau/                 Tableau workbook
    tests/                   3 unit tests for the forecast
    forecast.py              main forecasting script
    requirements.txt
    PROJECT_NOTES.md         detailed project notes
    README.md                dashboard overview
```

## 5. Installation (Windows 11, VS Code terminal)

```
git clone <repository-url>
cd restaurant-analytics
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

If script activation is unavailable, use the commands in the [quick start](README.md#run-the-forecast).

## 6. How to run

```
python forecast.py --data-dir data/raw
```

Outputs are saved in the `results/` folder (or use `--output-dir` to choose another folder).

| Output file | Content |
|---|---|
| metrics.json | Selected method, date ranges, test metrics |
| model_comparison.csv | Validation score of the 4 methods |
| test_backtest.csv | Forecast vs actual on the test window |
| test_metrics_by_item / category / horizon.csv | Metrics grouped three ways |
| forecast_next_7_days.csv | Forecast for 2026-12-01 to 2026-12-07 |
| daily_demand.csv | Daily delivered units per item |
| forecast_chart.png | Chart for the 3 highest-demand items |

### Data cleaning and inspection (Polars)

```
python scripts/clean_data.py
python scripts/data_inspection.py
python scripts/inspect_all_datasets.py
```

`clean_data.py` removes exact duplicate rows from each raw file and saves the result in `data/cleaned/` (created when the script runs; the raw files are not changed). On the supplied data it removed no rows. `data_inspection.py` prints the shape, types, missing values and duplicate checks for `orders.csv`; a saved run is in `docs/data_inspection_output.txt`. `inspect_all_datasets.py` checks all 8 files: shape, types, missing values, duplicates, the 5 ID relationships, duplicate IDs, and amount and quantity values; a saved run is in `docs/inspect_all_datasets_output.txt`.

## 7. How to run the tests

```
python -m unittest discover -s tests -t . -v
```

Expected: `Ran 3 tests ... OK`. The tests check that (1) predictions use only past data, (2) metrics handle zero actual values, (3) forecast bounds are never negative.

## 8. Forecast methodology

- **Target:** daily delivered units per menu item (cancelled orders are excluded).
- **Horizon:** 7 days.
- **Methods compared:** `mean_7d`, `mean_28d`, `mean_56d` (trailing averages) and `weekday_mean_8w` (average of the same weekday over the last 8 weeks).
- **Backtesting:** the last 56 days are split into a validation window (2026-10-06 to 2026-11-02) and a test window (2026-11-03 to 2026-11-30). The method with the lowest validation WAPE is selected.
- **Target band:** an 80% band per item, calibrated on validation errors only. The test window is not used for this.

## 9. Results (one run on the supplied data)

Selected method: `mean_56d`. Test window: 336 item-day predictions, 1,002 observed units.

| Metric | Value |
|---|---:|
| MAE | 2.10 units |
| RMSE | 2.61 units |
| WAPE | 70.40% |
| Target-band coverage | 83.04% |

The validation scores of the methods are close (WAPE 69.2% to 72.2%), so the choice of `mean_56d` over `mean_28d` is not a strong difference.

## 10. Limitations

This is a **basic baseline prototype, not a production model**. A WAPE of 70.40% means forecast errors are large compared with actual demand, because daily demand per item is small (about 3 units) and noisy.

The model does not use:
- outlet information (the data has no outlet ID)
- stockout history
- supplier lead times
- holidays
- promotions (only promotion definitions exist, with no order-to-promotion link)

Possible improvements: add these features, try weekly aggregation, or test stronger models.

## 11. Data notes

- Cancelled orders are excluded from the forecast target.
- Missing `delivery_time_minutes` values in `deliveries.csv` are not used by the forecast.
- Checks on `orders.csv` found no missing values, no duplicate rows and no duplicate order IDs. `clean_data.py` removed no rows from any of the 8 files.
- All 5 ID relationship checks found 0 unmatched IDs, and no file has duplicate IDs. No order amount is zero or negative, and no order item has a zero or negative quantity or price.
- The 1,225 missing delivery times are all `Not Applicable` deliveries: Dine-in 815, Takeaway 366, and Online 44 (all 44 online ones are cancelled orders). They are not replaced with zero.

## 12. Project deliverables status

| Deliverable (from the project guide) | Where | Status |
|---|---|---|
| Visual overview | [Project overview](README.md) | Includes four summaries |
| Source datasets | `data/raw/` | Done |
| Data dictionary | `docs/data_dictionary.csv` | Done |
| KPI catalogue | `docs/kpi_catalogue.md` | Partly done: some definitions still to be confirmed |
| Governance checklist and access matrix | `docs/governance_checklist.md` | Done (access matrix is a proposal) |
| Demand-forecasting model, metrics, segment error review | `forecast.py`, `results/`, `docs/model_card.md` | Done |
| Model card and manager-review rules | `docs/model_card.md` | Done (rules are a proposal) |
| Tests and test evidence | `tests/`, `docs/test_evidence.txt` | Done |
| Runbook and setup steps | `docs/runbook.md`, sections 5 to 7 | Done |
| dbt Core project | `dbt/` | One model; no dbt tests yet |
| MySQL and Snowflake SQL scripts | `sql/` | Queries only; no table creation scripts |
| Postman collection and sample responses | `postman/`, `api/` | Done (local API) |
| Tableau dashboard and KPI definitions | `tableau/` | Workbook added; two KPI definitions not yet confirmed |
| Polars cleaning and inspection scripts | `scripts/` | Done |
| dbdiagram.io ER diagram | `diagrams/` | Done |
| Architecture and data-flow documentation | `docs/architecture.md` | Done (logical view; no deployed pipeline) |


## 13. Architecture and data flow

The project flow is documented in [`docs/architecture.md`](docs/architecture.md). In brief: raw CSVs are inspected and cleaned into a separate folder; the forecast reads the raw orders, order items and menu files; SQL/dbt provide delivered-revenue analysis; the local API serves sample order and delivered-sales responses; Tableau is the presentation layer.

## 14. Known limitations and next steps

- The dbt project has one model and does not yet include dbt schema tests or source freshness checks.
- MySQL and Snowflake query files assume that the source tables have already been created and loaded; table DDL and ingestion scripts are not included.
- The Tableau workbook is included, but the two KPI definitions mentioned in the deliverables table still need mentor/business-rule confirmation.
- Architecture/data-flow documentation is included as a logical project view; it is not evidence of a deployed cloud pipeline.
- The forecast has high error (WAPE 70.40%) and is a baseline prototype, not a production model.
- The saved forecast output is based on data ending 2026-11-30 and covers 2026-12-01 to 2026-12-07. It is a historical sample output, not a current forecast. Add newer source data and rerun `forecast.py` before operational use.



# Restaurant Orders and Sales Analysis

**Tableau · Python · Polars · SQL · dbt · Postman** &nbsp; | &nbsp; Data analytics internship project

August had the highest total sales, but the three channels peaked in different months. Dine-in sales peaked in July, takeaway in August and online sales in September. The dashboards below show how that timing affects what a restaurant manager might check before planning the next shift.

[Open the Tableau workbook](tableau/restaurant_orders_sales_analysis.twbx) · [Explore the data model](diagrams/er_diagram.png) · [Run the forecast](#run-the-forecast) · [View test results](docs/test_evidence.txt)

## 01 · Orders and sales

**Choose a channel** &nbsp; All channels &nbsp; / &nbsp; [Dine-in](docs/channels/dine-in.md) &nbsp; / &nbsp; [Online](docs/channels/online.md) &nbsp; / &nbsp; [Takeaway](docs/channels/takeaway.md)

![Sales dashboard showing ₹7,18,616 in net sales on 1,660 delivered orders. August led the six months and dine-in accounted for 45.1% of sales.](assets/01-sales.png)

The eight [practice datasets](data/DATASET_INFO.txt) cover **1 June to 30 November 2026** and contain synthetic records. Net sales equal ₹7,57,960 in delivered order subtotals less ₹39,344 in discounts. Figures in the charts are rounded individually.

> **Using the dashboards**  
> The four images on this page are summaries calculated from the CSV files. The channel links open separate views with monthly sales and payment methods. For interactive analysis, choose **Code → Download ZIP**, extract the folder, then open the [packaged workbook](tableau/restaurant_orders_sales_analysis.twbx) in Tableau Desktop or Tableau Reader. Its layout and measures differ from the summaries here.

## 02 · Customers and discounts

![Customer dashboard showing 250 customers, 1,410 repeat orders, 68% June-to-November retention and 809 full-price orders.](assets/02-customers.png)

**84.9% of orders were repeat purchases.** An order counts as a repeat when the customer has already placed a delivered order during the study period. Retention uses customers as the denominator. Of 172 June customers, 117 ordered again in November. The data has no link between individual orders and campaigns, so it cannot identify which promotion brought someone back.

## 03 · Menu and ingredients

![Menu dashboard comparing servings by dish and ingredient stock with reorder levels. Idli led with 583 servings. Chicken and paneer were below their thresholds.](assets/03-menu.png)

**Idli led Veg Biryani by just five servings.** The stock snapshot also flags two different issues. Chicken is below its reorder level. Paneer has a negative recorded balance, so the kitchen should check the stock count and receipts before purchasing more.

## 04 · Staffing and delivery

![Operations dashboard showing 1,800 orders placed, 140 cancellations, 11.1 Sunday orders on average and 295 of 575 timed deliveries on time.](assets/04-decisions.png)

**Plan for Sunday demand.** Check delivery delays separately. There were 1,800 orders placed and 140 cancellations, leaving 1,660 delivered orders for the sales analysis. The on-time rate uses just the 575 online orders with recorded delivery times.

## How the data flows

![The synthetic CSV files feed data checks, Python forecasting and the local API. Tableau reads five packaged summary extracts.](assets/data-flow.png)

[Entity relationship diagram](diagrams/er_diagram.png) · [Data dictionary](docs/data_dictionary.csv) · [Metric definitions](docs/kpi_catalogue.md) · [Architecture](docs/architecture.md)

### Seven-day demand forecast

The [forecast script](forecast.py) compares three trailing averages and a same-weekday average. The **56-day average** narrowly beat the 28-day average on validation error, 69.19% versus 69.29%. Both were evaluated using only data available before each prediction.

| Test metric | Result |
| --- | ---: |
| Test period | 3–30 November 2026 |
| Observations | 336 item-days |
| Actual units sold | 1,002 |
| Mean absolute error per item per day | 2.10 units |
| Weighted absolute percentage error (WAPE) | 70.40% |

The forecast missed the test period's total by fewer than four servings. That small difference hides larger errors for individual dishes because overestimates and underestimates cancel out. Use the estimate to start a kitchen planning discussion and check demand for each dish before ordering ingredients.

<details>
<summary><b>See the forecast chart and supporting results</b></summary>

![Daily sales history and seven-day estimates for the three highest-volume items in the last 28 days](results/forecast_chart.png)

The saved [1–7 December 2026 forecast](results/forecast_next_7_days.csv) contains 84 estimates for 12 dishes, totalling about 254 servings. This is a historical example.

[Model comparison](results/model_comparison.csv) · [Test metrics](results/metrics.json) · [Errors by category](results/test_metrics_by_category.csv) · [Model card](docs/model_card.md)

</details>

## Run the forecast

Download and extract the repository. Open a terminal in the folder containing `forecast.py`. The example uses Python 3.12 and saves new runs in `local-results/` so the supplied files in `results/` stay unchanged.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe forecast.py --data-dir data/raw --output-dir local-results
.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v
```

<details>
<summary><b>macOS and Linux</b></summary>

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python forecast.py --data-dir data/raw --output-dir local-results
.venv/bin/python -m unittest discover -s tests -t . -v
```

</details>

Check `local-results/forecast_chart.png` and `local-results/metrics.json`. With the supplied data, expect `mean_56d` as the selected method. The [three tests](tests/test_forecast.py) cover use of historical data, zero sales and nonnegative forecast bounds.

## Explore the project

| Area | What to open |
| --- | --- |
| Data quality | [Polars scripts](scripts/) and [saved inspection results](docs/inspect_all_datasets_output.txt) |
| SQL | [MySQL and Snowflake queries](sql/README.md) for tables loaded separately |
| Transformation | [dbt model](dbt/restaurant_analytics_dbt/README.md) for delivered sales by customer segment |
| Local API | [Setup instructions](api/README.md) and [Postman collection](postman/restaurant_analytics_api.postman_collection.json) |
| Tableau | [Workbook guide](tableau/README.md) with the four tabs and extract limitations |
| Project notes | [Detailed technical notes](PROJECT_NOTES.md) and [runbook](docs/runbook.md) |

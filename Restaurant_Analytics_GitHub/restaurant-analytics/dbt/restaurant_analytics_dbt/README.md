# dbt project: restaurant_analytics_dbt

A dbt Core project with one model.

| Model | What it does |
|---|---|
| `models/customer_segment_revenue.sql` | Total revenue for each customer segment, from `RESTAURANT_ANALYTICS.PUBLIC.ORDERS` joined to `CUSTOMERS` |

## Run

1. Install dbt Core with the adapter for your warehouse.
2. Create a profile named `restaurant_analytics_dbt` in your own `profiles.yml`. This file stays on your computer, outside this repository, and must never be uploaded because it holds your login details.
3. From this folder run `dbt run`.

## Status and limits

- The project contains one model. No dbt tests or documentation blocks have been written yet.
- The model reads the tables by their full names. It does not use `source()` or `ref()` yet.
- The model filters to `order_status = 'Delivered'` so cancelled orders are excluded from delivered revenue.
- `dbt_project.yml` still carries the starter `example` setting. The starter example models are not part of this repository.

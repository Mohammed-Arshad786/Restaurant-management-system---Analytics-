# Tableau workbook

Download and extract the repository. Open [restaurant_orders_sales_analysis.twbx](restaurant_orders_sales_analysis.twbx) in Tableau Desktop or Tableau Reader. The workbook contains nine worksheets and four dashboard tabs.

| Tableau tab | What to explore |
| --- | --- |
| Order and Sales Analysis | Monthly revenue by channel, delivered order counts and cancellations |
| Customer and Promotion Analysis | Revenue by customer segment |
| Menu and Ingredient Analysis | Estimated gross profit by dish and stock remaining by ingredient |
| Decision Support | Order volume by day and channel |

## Data sources

The workbook includes five embedded Hyper extracts for sales, customers, menu items, inventory and decision support. The original summary CSV files used to build those extracts are outside the repository. You can explore the saved data without regenerating it. A refresh would require the original summaries and a new connection to their location.

The [repository dashboard images](../README.md) summarise the raw CSV files. They have a different layout and include calculations that extend beyond the workbook. The Python forecast also runs independently of Tableau.

The estimated gross profit formula and the workbook's stock status thresholds need confirmation. The GitHub inventory panel directly compares remaining stock with the reorder level from the inventory snapshot.

[Back to restaurant analytics](../README.md)

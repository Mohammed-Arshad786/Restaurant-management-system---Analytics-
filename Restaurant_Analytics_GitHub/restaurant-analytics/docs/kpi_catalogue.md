# KPI catalogue

Only definitions that can be checked against the code and data are marked **Confirmed**.

| KPI | Definition | Source | Status |
|---|---|---|---|
| Delivered orders | Count of orders with `order_status = 'Delivered'` | `orders.csv` | Confirmed: 1,660 |
| Cancelled orders | Count of orders with `order_status = 'Cancelled'` | `orders.csv` | Confirmed: 140 |
| Delivered revenue | Sum of `total_amount` (value after discount) for delivered orders | `orders.csv` | Confirmed: 718,616.00 |
| Revenue by channel | Delivered revenue grouped by `order_channel` | `orders.csv`, local API | Confirmed: Dine-in 323,860.00; Online 245,030.50; Takeaway 149,725.50 |
| Daily delivered units per item | Sum of `quantity` of delivered order items per menu item per day | `order_items.csv`, `orders.csv` | Confirmed (forecast target) |
| Delivery status split | Count of deliveries by `delivery_status` | `deliveries.csv` | Confirmed: Not Applicable 1,225; On Time 295; Delayed 280 |
| Revenue by customer segment | Revenue grouped by `customer_segment` | dbt model, Snowflake SQL, Tableau | The dbt and Snowflake queries filter to delivered orders. Check the Tableau extract separately. |
| Estimated gross profit | Defined in the Tableau summary data | Tableau | Not verified. The unit basis of `food_cost` is not confirmed |
| Stock status | Defined in the Tableau summary data | Tableau | Not verified |


## GitHub dashboard summaries

| Metric | Definition |
| --- | --- |
| Average order value | Net sales after discounts divided by the number of delivered orders |
| Repeat order share | Delivered orders after each customer's first delivered order in the study period divided by all delivered orders |
| June to November retention | Distinct June customers with a delivered order in November divided by distinct June customers |
| Discount rate | Discount amount divided by the order subtotal |
| Servings sold | Quantity from order items joined to delivered orders |
| Below reorder level | Remaining stock is less than the reorder level in the inventory snapshot |
| Orders per weekday | All placed orders for a weekday divided by occurrences of that weekday in the study period |
| On-time delivery | On-time deliveries divided by the 575 online orders with a recorded delivery time |
| Forecast | Sum of the unrounded predicted units across all items and all seven days |

The four GitHub dashboard images use the raw CSVs. A change to local data does not update these images or the Tableau extracts.

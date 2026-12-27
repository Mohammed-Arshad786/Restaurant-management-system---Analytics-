# SQL scripts

| File | Database | Content |
|---|---|---|
| `mysql/restaurant_analytics_queries.sql` | MySQL | Creates the database, then runs row-count checks, order and customer joins, order items with menu names, and a monthly sales summary by channel |
| `snowflake/customer_segment_revenue.sql` | Snowflake | Revenue by customer segment from `RESTAURANT_ANALYTICS.PUBLIC.ORDERS` and `CUSTOMERS` |

## Notes

- The scripts contain queries only. The table creation (DDL) and the CSV loading steps are not included, so the tables must already exist before the queries are run.
- `snowflake/customer_segment_revenue.sql` filters to delivered orders, excluding cancelled orders from delivered revenue.

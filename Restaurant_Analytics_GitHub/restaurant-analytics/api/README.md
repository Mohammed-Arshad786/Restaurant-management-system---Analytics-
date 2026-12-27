# Restaurant Analytics API (local Postman demo)

A small local API built with the Python standard library. It serves two JSON responses calculated from `data/raw/orders.csv`.

| Route | Returns |
|---|---|
| `/orders` | Five sample orders (customer IDs are left out) |
| `/sales-by-channel` | Delivered orders and revenue for each order channel |

This is a local demonstration. It does not use AWS or a cloud service.

## Run

From the repository root:

    python api/restaurant_api.py

Keep the terminal open. The API runs at `http://127.0.0.1:8000`. Stop it with `Ctrl + C`. To use another file, run `python api/restaurant_api.py --csv "C:\path\to\orders.csv"`.

## Use with Postman

1. Open Postman Desktop and choose Import.
2. Select `postman/restaurant_analytics_api.postman_collection.json`.
3. Send "Get five sample orders" and "Get delivered sales by channel".

`postman/postman_orders_response.png` is a screenshot of one response.

## Note

The saved Postman examples were created from the cleaned copy of `orders.csv`, so the five sample orders differ from the first five rows of the raw file. The sales-by-channel result is the same for both files (checked: 1,660 delivered orders, revenue 718,616.00).

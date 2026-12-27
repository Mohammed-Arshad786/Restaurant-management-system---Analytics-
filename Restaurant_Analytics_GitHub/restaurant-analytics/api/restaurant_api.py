"""Local restaurant data API for the Postman internship demonstration."""

import argparse
import csv
import json
from collections import defaultdict
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit


DEFAULT_CSV = Path(__file__).resolve().parent.parent / "data" / "raw" / "orders.csv"
BASE_URL = "http://127.0.0.1:8000"


def load_responses(csv_path):
    with csv_path.open(encoding="utf-8-sig", newline="") as source:
        orders = list(csv.DictReader(source))

    sample = [
        {
            "order_id": row["order_id"],
            "order_date": row["order_date"],
            "order_channel": row["order_channel"],
            "order_status": row["order_status"],
            "total_amount": float(Decimal(row["total_amount"])),
        }
        for row in orders[:5]
    ]
    channels = defaultdict(lambda: {"orders": 0, "revenue": Decimal("0")})
    for row in orders:
        if row["order_status"].strip().lower() == "delivered":
            channel = channels[row["order_channel"]]
            channel["orders"] += 1
            channel["revenue"] += Decimal(row["total_amount"])

    sales = [
        {
            "order_channel": name,
            "orders": values["orders"],
            "total_revenue": float(round(values["revenue"], 2)),
        }
        for name, values in sorted(channels.items())
    ]
    return {
        "/orders": {"count": len(sample), "orders": sample},
        "/sales-by-channel": {"status": "Delivered", "sales_by_channel": sales},
    }


def export_collection(responses):
    names = {
        "/orders": "Get five sample orders",
        "/sales-by-channel": "Get delivered sales by channel",
    }
    items = []
    for route, payload in responses.items():
        request = {
            "method": "GET",
            "header": [],
            "url": "{{base_url}}" + route,
        }
        items.append(
            {
                "name": names[route],
                "request": request,
                "response": [
                    {
                        "name": "Sample response",
                        "originalRequest": request,
                        "status": "OK",
                        "code": 200,
                        "header": [{"key": "Content-Type", "value": "application/json"}],
                        "body": json.dumps(payload, indent=2),
                    }
                ],
            }
        )
    collection = {
        "info": {
            "name": "Restaurant Analytics API",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [{"key": "base_url", "value": BASE_URL}],
        "item": items,
    }
    target = Path(__file__).with_name("restaurant_postman_collection.json")
    target.write_text(json.dumps(collection, indent=2), encoding="utf-8")
    print(f"Collection saved to {target}")


def run_server(responses):
    class RestaurantHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            route = urlsplit(self.path).path.rstrip("/")
            payload = responses.get(route)
            status = 200 if payload is not None else 404
            body = json.dumps(
                payload if payload is not None else {"message": "Route not found"},
                indent=2,
            ).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with HTTPServer(("127.0.0.1", 8000), RestaurantHandler) as server:
        print(f"Restaurant API running at {BASE_URL}")
        print("Keep this terminal open. Press Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nRestaurant API stopped.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Path to orders.csv")
    parser.add_argument("--export-collection", action="store_true")
    args = parser.parse_args()
    if not args.csv.is_file():
        parser.error(f"orders.csv not found at {args.csv}. Use --csv with its path.")
    responses = load_responses(args.csv)
    if args.export_collection:
        export_collection(responses)
    else:
        run_server(responses)


if __name__ == "__main__":
    main()

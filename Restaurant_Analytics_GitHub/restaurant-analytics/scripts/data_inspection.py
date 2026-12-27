"""Inspect data/raw/orders.csv: shape, columns, types, missing values and duplicates."""
from pathlib import Path

import polars as pl

orders_file = Path(__file__).resolve().parent.parent / "data" / "raw" / "orders.csv"

if not orders_file.is_file():
    raise SystemExit(f"Orders dataset not found: {orders_file}")

df = pl.read_csv(orders_file)

print("\n--- RESTAURANT ORDERS ANALYSIS ---")

print("\nFirst 5 rows:")
print(df.head())

print("\nDataset shape:")
print(df.shape)

print("\nColumn names:")
print(df.columns)

print("\nData types:")
print(df.dtypes)

print("\nSummary statistics:")
print(df.describe())

# --- DATA QUALITY CHECKING ---

print("\n--- MISSING VALUES ---")
print(df.null_count())

print("\n--- DUPLICATE ROWS ---")
print(df.is_duplicated().sum())

print("\n--- DUPLICATE ORDER IDs ---")
print(df["order_id"].is_duplicated().sum())

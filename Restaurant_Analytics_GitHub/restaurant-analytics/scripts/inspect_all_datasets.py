"""Inspect all 8 raw datasets and validate IDs, relationships and values.

Reads data/raw/*.csv and prints the results. Nothing is changed or saved.
"""
from pathlib import Path

import polars as pl

raw = Path(__file__).resolve().parent.parent / "data" / "raw"


def load(name):
    """Read one raw CSV file by name, for example load("orders.csv")."""
    return pl.read_csv(raw / name)


# --- 1. BASIC INSPECTION OF EVERY FILE ---

for file in sorted(raw.glob("*.csv")):

    print("\n==============================")
    print("FILE NAME:", file.name)
    print("==============================")

    df = pl.read_csv(file)

    print("\nDataset Shape:")
    print(df.shape)

    print("\nColumn Names:")
    print(df.columns)

    print("\nMissing Values:")
    print(df.null_count())

    print("\nDuplicate Rows:")
    print(df.is_duplicated().sum())

    print("\nData Types:")
    print(df.dtypes)


# --- 2. DELIVERIES: STATUS AND MISSING DELIVERY TIME ---

df = load("deliveries.csv")

print("\n--- FIRST 10 DELIVERY ROWS ---")
print(df.head(10))

print("\n--- DELIVERY STATUS COUNTS ---")
print(df["delivery_status"].value_counts())

print("\n--- ORDER STATUS COUNTS ---")
print(df["order_status"].value_counts())

print("\n--- MISSING DELIVERY TIME ---")
print(
    df.filter(
        pl.col("delivery_time_minutes").is_null()
    ).select("delivery_status", "order_status")
)

deliveries = load("deliveries.csv")
orders = load("orders.csv")

check = deliveries.join(
    orders.select(["order_id", "order_channel"]),
    on="order_id",
    how="left"
)

print("\n--- MISSING DELIVERY TIME BY ORDER CHANNEL ---")

print(
    check.filter(
        pl.col("delivery_time_minutes").is_null()
    )
    .group_by(["order_channel", "delivery_status"])
    .agg(
        pl.len().alias("records")
    )
    .sort("records", descending=True)
)
print("\n--- ONLINE ORDERS WITH MISSING DELIVERY TIME ---")

print(
    check.filter(
        (pl.col("order_channel") == "Online") &
        (pl.col("delivery_time_minutes").is_null())
    )
    .select([
        "order_id",
        "order_status",
        "delivery_status",
        "delivery_time_minutes"
    ])
)
print("\n--- ONLINE MISSING TIME BY ORDER STATUS ---")

print(
    check.filter(
        (pl.col("order_channel") == "Online") &
        (pl.col("delivery_time_minutes").is_null())
    )
    .group_by("order_status")
    .agg(
        pl.len().alias("records")
    )
)

# --- 3. ID RELATIONSHIP VALIDATION ---

customers = load("customers.csv")
orders = load("orders.csv")
menu = load("menu.csv")
order_items = load("order_items.csv")
deliveries = load("deliveries.csv")
payments = load("payments.csv")

checks = [
    ("Orders -> Customers",
     orders.select("customer_id").join(
         customers.select("customer_id"),
         on="customer_id", how="anti")),

    ("Order Items -> Orders",
     order_items.select("order_id").join(
         orders.select("order_id"),
         on="order_id", how="anti")),

    ("Order Items -> Menu",
     order_items.select("menu_item_id").join(
         menu.select("menu_item_id"),
         on="menu_item_id", how="anti")),

    ("Deliveries -> Orders",
     deliveries.select("order_id").join(
         orders.select("order_id"),
         on="order_id", how="anti")),

    ("Payments -> Orders",
     payments.select("order_id").join(
         orders.select("order_id"),
         on="order_id", how="anti"))
]

print("\n--- ID RELATIONSHIP VALIDATION ---")

for name, unmatched in checks:
    print(f"\n{name}")
    print("Unmatched records:", unmatched.height)
    print(unmatched.head(5))

# --- 4. DUPLICATE ID VALIDATION ---

print("\n--- DUPLICATE ID VALIDATION ---")

id_checks = [
    ("customers.csv", "customer_id"),
    ("orders.csv", "order_id"),
    ("order_items.csv", "order_item_id"),
    ("menu.csv", "menu_item_id"),
    ("payments.csv", "payment_id"),
    ("deliveries.csv", "order_id"),
    ("inventory.csv", "ingredient_id"),
    ("promotions.csv", "promotion_id")
]

for filename, id_column in id_checks:

    df = load(filename)

    duplicates = (
        df.group_by(id_column)
        .agg(pl.len().alias("count"))
        .filter(pl.col("count") > 1)
    )

    print(f"\n{filename} - {id_column}")
    print("Duplicate IDs:", duplicates.height)
    print(duplicates)

# --- 5. VALUE CHECKS ---

orders = load("orders.csv")

print("\n--- ORDER AMOUNT CHECK ---")

print("Negative amounts:", orders.filter(
    pl.col("total_amount") < 0
).height)

print("Zero amounts:", orders.filter(
    pl.col("total_amount") == 0
).height)

items = load("order_items.csv")

print("\n--- ORDER ITEMS CHECK ---")

print("Zero quantity:", items.filter(
    pl.col("quantity") == 0
).height)

print("Negative quantity:", items.filter(
    pl.col("quantity") < 0
).height)

print("Negative price:", items.filter(
    pl.col("unit_price") < 0
).height)

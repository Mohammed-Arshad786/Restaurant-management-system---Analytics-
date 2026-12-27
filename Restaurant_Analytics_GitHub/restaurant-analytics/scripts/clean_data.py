"""Remove exact duplicate rows from every raw CSV file.

Reads data/raw/*.csv and saves the result in data/cleaned/.
The raw files are never changed. Missing values are kept as they are.
"""
from pathlib import Path

import polars as pl

base = Path(__file__).resolve().parent.parent
folder = base / "data" / "raw"
output = base / "data" / "cleaned"

output.mkdir(parents=True, exist_ok=True)

for file in sorted(folder.glob("*.csv")):
    data = pl.read_csv(file)
    rows_before = data.height
    data = data.unique()
    data.write_csv(output / file.name)
    print(f"Saved: {file.name} ({rows_before} rows read, {data.height} rows saved)")

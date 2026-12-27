"""Forecast daily delivered units by menu item using rolling-origin validation."""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean


METHODS = ("mean_7d", "mean_28d", "mean_56d", "weekday_mean_8w")
HORIZON = 7
INTERVAL_LEVEL = 0.80


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def unique_index(rows: list[dict[str, str]], key: str) -> dict[str, dict[str, str]]:
    result = {}
    for row in rows:
        value = row[key].strip()
        if not value or value in result:
            raise ValueError(f"Missing or duplicate {key}: {value!r}")
        result[value] = row
    return result


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No rows to write: {path}")
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def prepare(data_dir: Path):
    orders = unique_index(read_csv(data_dir / "orders.csv"), "order_id")
    items = unique_index(read_csv(data_dir / "order_items.csv"), "order_item_id")
    menu = unique_index(read_csv(data_dir / "menu.csv"), "menu_item_id")
    if not orders or not items or not menu:
        raise ValueError("Orders, order items and menu must all contain data.")
    order_dates = {key: date.fromisoformat(row["order_date"]) for key, row in orders.items()}
    first, last = min(order_dates.values()), max(order_dates.values())
    dates = [first + timedelta(days=i) for i in range((last - first).days + 1)]
    if set(dates) != set(order_dates.values()):
        raise ValueError("Some dates have no orders. Confirm data coverage before treating them as zero.")
    if len(dates) < 112:
        raise ValueError("At least 112 daily observations are needed for this backtest.")
    item_ids = sorted(menu)
    series = {item: [0] * len(dates) for item in item_ids}
    delivered_rows = 0
    for row in items.values():
        order_id, item_id = row["order_id"].strip(), row["menu_item_id"].strip()
        if order_id not in orders or item_id not in menu:
            raise ValueError(f"Unmatched order or menu item: {order_id}, {item_id}")
        qty = int(row["quantity"])
        if qty <= 0:
            raise ValueError(f"Nonpositive quantity for {row['order_item_id']}")
        if orders[order_id]["order_status"].strip().lower() != "delivered":
            continue
        series[item_id][(order_dates[order_id] - first).days] += qty
        delivered_rows += 1
    if not delivered_rows:
        raise ValueError("No delivered order items found.")
    return dates, item_ids, menu, series


def predict(method: str, values: list[int], dates: list[date], origin: int) -> list[float]:
    # All inputs precede the first forecast day. Each horizon uses the same origin.
    if origin < 56:
        raise ValueError("Insufficient history at forecast origin.")
    if method.startswith("mean_"):
        window = int(method.removeprefix("mean_").removesuffix("d"))
        return [mean(values[origin-window:origin])] * HORIZON
    if method == "weekday_mean_8w":
        return [mean(values[j] for j in range(origin-56, origin)
                     if dates[j].weekday() == (dates[origin-1] + timedelta(days=h+1)).weekday())
                for h in range(HORIZON)]
    raise ValueError(method)


def backtest(method, origins, dates, item_ids, menu, series):
    rows = []
    for origin in origins:
        for item in item_ids:
            values = series[item]
            estimates = predict(method, values, dates, origin)
            for h, estimate in enumerate(estimates):
                rows.append({"origin": dates[origin].isoformat(), "date": dates[origin+h].isoformat(),
                             "horizon_day": h+1, "menu_item_id": item, "item_name": menu[item]["item_name"],
                             "category": menu[item]["category"], "actual_units": values[origin+h],
                             "forecast_units": estimate})
    return rows


def metrics(rows, bounds=False):
    actual = [r["actual_units"] for r in rows]
    error = [r["forecast_units"] - r["actual_units"] for r in rows]
    total = sum(actual)
    nonzero = [(abs(e), a) for e, a in zip(error, actual) if a > 0]
    result = {"observations": len(rows), "actual_units": total,
              "mae": mean(map(abs, error)), "rmse": math.sqrt(mean(e*e for e in error)),
              "wape_pct": 100*sum(map(abs, error))/total if total else None,
              "mape_pct_nonzero": 100*mean(abs(e)/a for e, a in nonzero) if nonzero else None,
              "mape_zero_rows_excluded": len(rows)-len(nonzero),
              "bias_units_forecast_minus_actual": sum(error),
              "bias_pct": 100*sum(error)/total if total else None}
    if bounds:
        result["interval_coverage_pct"] = 100*mean(r["lower_units"] <= r["actual_units"] <= r["upper_units"] for r in rows)
    return result


def add_bounds(rows, widths):
    for r in rows:
        width = widths[r["menu_item_id"]]
        r["lower_units"] = max(0.0, r["forecast_units"] - width)
        r["upper_units"] = r["forecast_units"] + width


def group_metrics(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    return [{key: k, **metrics(v, bounds=True)} for k, v in sorted(groups.items())]


def chart(path, dates, item_ids, menu, series, forecasts):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.dates import AutoDateLocator, ConciseDateFormatter

    totals = {i: sum(series[i][-28:]) for i in item_ids}
    chosen = sorted(item_ids, key=lambda i: (-totals[i], i))[:3]
    fig, axes = plt.subplots(len(chosen), 1, figsize=(11, 9), sharex=True, squeeze=False)
    for ax, item in zip(axes[:, 0], chosen):
        rows = [r for r in forecasts if r["menu_item_id"] == item]
        future = [date.fromisoformat(r["date"]) for r in rows]
        ax.plot(dates[-56:], series[item][-56:], color="#285378", label="Observed delivered units")
        ax.plot(future, [r["forecast_units"] for r in rows], color="#008779", marker="o", label="Forecast")
        ax.fill_between(future, [r["lower_units"] for r in rows], [r["upper_units"] for r in rows],
                        color="#008779", alpha=.20, label="80% target band")
        ax.axvline(dates[-1], color="#777777", linestyle="--", linewidth=1)
        ax.set_title(menu[item]["item_name"], loc="left", fontsize=11, fontweight="bold")
        ax.set_ylabel("Units / day")
        ax.grid(alpha=.2)
        ax.set_ylim(bottom=0)
    axes[0, 0].legend(loc="upper left", fontsize=8, ncol=3)
    locator = AutoDateLocator()
    axes[-1, 0].xaxis.set_major_locator(locator)
    axes[-1, 0].xaxis.set_major_formatter(ConciseDateFormatter(locator))
    fig.suptitle(f"Restaurant item demand forecast | as of {dates[-1]}", fontsize=15, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, .96))
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", required=True, type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).parent / "results")
    args = parser.parse_args()
    dates, item_ids, menu, series = prepare(args.data_dir)
    n = len(dates)
    validation_origins = list(range(n-56, n-28, HORIZON))
    test_origins = list(range(n-28, n, HORIZON))
    validation = {m: backtest(m, validation_origins, dates, item_ids, menu, series) for m in METHODS}
    comparison = [{"method": m, **metrics(validation[m])} for m in METHODS]
    chosen = min(comparison, key=lambda r: (r["wape_pct"] if r["wape_pct"] is not None else r["mae"], r["mae"]))["method"]
    # Calibrate per-item bands using validation errors only. The final test window stays unseen.
    widths = {}
    for item in item_ids:
        residuals = sorted(abs(r["forecast_units"] - r["actual_units"])
                           for r in validation[chosen] if r["menu_item_id"] == item)
        rank = min(len(residuals), math.ceil((len(residuals)+1)*INTERVAL_LEVEL))
        widths[item] = residuals[rank-1]
    test = backtest(chosen, test_origins, dates, item_ids, menu, series)
    add_bounds(test, widths)
    future = []
    for item in item_ids:
        for h, estimate in enumerate(predict(chosen, series[item], dates, n), 1):
            future.append({"date": (dates[-1]+timedelta(days=h)).isoformat(), "horizon_day": h,
                           "menu_item_id": item, "item_name": menu[item]["item_name"], "category": menu[item]["category"],
                           "forecast_units": estimate})
    add_bounds(future, widths)
    future.sort(key=lambda r: (r["date"], r["menu_item_id"]))
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "model_comparison.csv", comparison)
    write_csv(out / "test_backtest.csv", test)
    write_csv(out / "test_metrics_by_item.csv", group_metrics(test, "menu_item_id"))
    write_csv(out / "test_metrics_by_category.csv", group_metrics(test, "category"))
    write_csv(out / "test_metrics_by_horizon.csv", group_metrics(test, "horizon_day"))
    write_csv(out / "forecast_next_7_days.csv", future)
    write_csv(out / "daily_demand.csv", [{"date": d.isoformat(), "menu_item_id": i,
              "item_name": menu[i]["item_name"], "delivered_units": series[i][k]}
              for k, d in enumerate(dates) for i in item_ids])
    summary = {"selected_method": chosen, "selection_metric": "validation WAPE, then MAE",
               "data_start": str(dates[0]), "data_end": str(dates[-1]), "menu_items": len(item_ids),
               "validation_start": str(dates[validation_origins[0]]),
               "validation_end": str(dates[validation_origins[-1]+HORIZON-1]),
               "test_start": str(dates[test_origins[0]]), "test_end": str(dates[-1]),
               "forecast_start": str(dates[-1]+timedelta(days=1)),
               "forecast_end": str(dates[-1]+timedelta(days=HORIZON)),
               "interval_target": INTERVAL_LEVEL, "test_metrics": metrics(test, bounds=True)}
    (out / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    chart(out / "forecast_chart.png", dates, item_ids, menu, series, future)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

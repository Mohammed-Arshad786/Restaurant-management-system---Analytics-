# Model Card: Daily Menu Item Demand Forecast

## Purpose
Forecast daily delivered units for each of the 12 menu items for the next 7 days. The forecast is **decision support** for kitchen planning. It is not an automatic ordering system.

## Method
Baseline model: trailing average. Four versions were compared (7-day, 28-day, 56-day average and same-weekday average over 8 weeks). The best validation WAPE was chosen: **mean_56d**. The 80% target band is built from validation errors only.

## Data
- Source: `orders.csv`, `order_items.csv`, `menu.csv` (synthetic data)
- History: 2026-06-01 to 2026-11-30. Only delivered orders count.
- Validation window: 2026-10-06 to 2026-11-02. Test window: 2026-11-03 to 2026-11-30.
- Forecast window: 2026-12-01 to 2026-12-07.

## Test results (overall)
| Metric | Value |
|---|---:|
| Observations | 336 |
| Actual units | 1,002 |
| MAE | 2.10 |
| RMSE | 2.61 |
| WAPE | 70.40% |
| Bias (forecast minus actual) | -3.4 units (-0.3%) |
| Target-band coverage | 83.04% |

## Segment error review
By category:

| Category | Observations | Actual units | MAE | WAPE |
|---|---:|---:|---:|---:|
| Beverages | 56 | 140 | 1.76 | 70.5% |
| Biryani | 56 | 150 | 2.37 | 88.7% |
| Desserts | 28 | 104 | 2.27 | 61.1% |
| Meals | 28 | 79 | 2.19 | 77.6% |
| North Indian | 56 | 172 | 2.08 | 67.8% |
| South Indian | 56 | 166 | 1.92 | 64.8% |
| Starters | 56 | 191 | 2.22 | 65.2% |

By forecast day (1 = next day):

| Horizon day | Observations | Actual units | MAE | WAPE |
|---|---:|---:|---:|---:|
| 1 | 48 | 168 | 2.32 | 66.2% |
| 2 | 48 | 150 | 1.80 | 57.5% |
| 3 | 48 | 125 | 2.16 | 83.1% |
| 4 | 48 | 128 | 2.34 | 87.7% |
| 5 | 48 | 123 | 1.85 | 72.3% |
| 6 | 48 | 168 | 2.29 | 65.5% |
| 7 | 48 | 140 | 1.94 | 66.4% |

Per-item results are in `results/test_metrics_by_item.csv`.

## Limitations
- Error is large (WAPE 70.4%). Daily demand per item is small and noisy. This is a baseline prototype, not a production model.
- No outlet ID, stockout history, supplier lead times, holidays or promotion features.
- The data is synthetic, so results do not describe a real restaurant.

## Proposed manager-review rules
These rules are a proposal for the internship and should be confirmed with the mentor.
1. A manager reviews every forecast before it is used for planning or purchasing.
2. The forecast must not trigger automatic ingredient orders.
3. If the target band is wide compared with the forecast, the manager treats the number as a rough guide only.
4. A manager can override a forecast, and the reason should be written down.
5. Re-run the forecast and check the metrics whenever new data is added.

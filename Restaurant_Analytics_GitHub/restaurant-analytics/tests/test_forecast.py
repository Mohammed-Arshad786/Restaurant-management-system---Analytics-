import unittest
from datetime import date, timedelta

from forecast import add_bounds, metrics, predict


class ForecastTests(unittest.TestCase):
    def test_prediction_uses_only_past(self):
        dates = [date(2026, 1, 1) + timedelta(days=i) for i in range(90)]
        values = [2] * 70 + [999] * 20
        for method in ("mean_7d", "mean_28d", "mean_56d", "weekday_mean_8w"):
            self.assertEqual(predict(method, values, dates, 70), [2] * 7)

    def test_metrics_and_zero_actual(self):
        rows = [{"actual_units": 0, "forecast_units": 2}, {"actual_units": 4, "forecast_units": 3}]
        result = metrics(rows)
        self.assertEqual(result["mae"], 1.5)
        self.assertEqual(result["wape_pct"], 75)
        self.assertEqual(result["mape_zero_rows_excluded"], 1)
        self.assertEqual(result["mape_pct_nonzero"], 25)

    def test_bounds_are_nonnegative(self):
        rows = [{"menu_item_id": "M001", "forecast_units": 2}]
        add_bounds(rows, {"M001": 5})
        self.assertEqual(rows[0]["lower_units"], 0)
        self.assertEqual(rows[0]["upper_units"], 7)


if __name__ == "__main__":
    unittest.main()

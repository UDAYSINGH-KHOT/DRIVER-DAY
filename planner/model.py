"""Predict what a driver would earn on a given weekday.

expected earnings = driver's hourly rate x weekday factor x driver's usual shift

The weekday factor is pooled across drivers and shrunk toward 1.0, so a weekday
seen only once or twice cannot swing the answer much.
"""
import pandas as pd

from .data import worked

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


class EarningsModel:
    def __init__(self, shrinkage: float = 3.0):
        self.shrinkage = shrinkage  # acts like this many "average" days

    def fit(self, df: pd.DataFrame) -> "EarningsModel":
        w = worked(df)
        if len(w) < 5:
            raise ValueError("Need at least 5 worked days")
        self.rate = w.groupby("driver")["per_hour"].mean()
        self.shift = w.groupby("driver")["hours"].median()
        w["relative"] = w["per_hour"] / w["driver"].map(self.rate)
        stats = w.groupby("weekday")["relative"].agg(["sum", "count"]).reindex(range(7), fill_value=0)
        self.count = stats["count"].astype(int)
        self.factor = (stats["sum"] + self.shrinkage) / (stats["count"] + self.shrinkage)
        # typical miss, as a fraction of the hourly rate
        self.spread = float((w["relative"] - w["weekday"].map(self.factor)).std())
        return self

    def predict(self, weekday: int, driver: str | None = None) -> dict:
        if driver is None:
            driver = self.rate.index[0]
        # a new driver with no history borrows the fleet average
        rate = self.rate.get(driver, self.rate.mean())
        shift = self.shift.get(driver, self.shift.median())
        per_hour = rate * self.factor[weekday]
        n = int(self.count[weekday])
        return {
            "per_hour": per_hour,
            "expected": per_hour * shift,
            "low": max(per_hour * (1 - self.spread), 0) * shift,
            "high": per_hour * (1 + self.spread) * shift,
            "samples": n,
            "confidence": "low" if n < 4 else "medium" if n < 8 else "good",
        }

    def weekday_table(self, driver: str | None = None) -> pd.DataFrame:
        rows = [{"day": DAYS[d], **self.predict(d, driver)} for d in range(7)]
        return pd.DataFrame(rows).sort_values("expected").reset_index(drop=True)


def backtest(df: pd.DataFrame, min_train: int = 7) -> dict:
    """Predict each day using only earlier days; compare with a flat average."""
    w = worked(df).sort_values("date")
    model_err, flat_err = [], []
    for date in w["date"].unique():
        train, test = w[w["date"] < date], w[w["date"] == date]
        if len(train) < min_train:
            continue
        model = EarningsModel().fit(train)
        for row in test.itertuples():
            guess = model.predict(row.weekday, row.driver)["per_hour"]
            flat = model.rate.get(row.driver, model.rate.mean())
            model_err.append(abs(row.per_hour - guess))
            flat_err.append(abs(row.per_hour - flat))
    if not model_err:
        return {"tested": 0}
    mae = sum(model_err) / len(model_err)
    base = sum(flat_err) / len(flat_err)
    return {"tested": len(model_err), "model_mae": mae, "baseline_mae": base,
            "beats_baseline": mae < base}

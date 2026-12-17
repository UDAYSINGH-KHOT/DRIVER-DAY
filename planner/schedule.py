"""Turn predictions into decisions: when to rest, service, or approve leave."""
import pandas as pd

from .model import EarningsModel


def forecast(model: EarningsModel, start, horizon: int = 14, driver=None, avoid=()) -> pd.DataFrame:
    """One row per upcoming date. `avoid` = festivals or surge days to keep working."""
    avoid = {pd.Timestamp(a).normalize() for a in avoid}
    rows = []
    for date in pd.date_range(pd.Timestamp(start).normalize(), periods=horizon):
        p = model.predict(date.dayofweek, driver)
        rows.append({"date": date, "day": date.day_name()[:3], "avoid": date in avoid, **p})
    return pd.DataFrame(rows)


def best_window(table: pd.DataFrame, length: int = 1, top: int = 3) -> list[dict]:
    """Cheapest blocks of `length` consecutive days (2+ for major repairs)."""
    options = []
    for i in range(len(table) - length + 1):
        block = table.iloc[i:i + length]
        if block["avoid"].any():
            continue
        options.append({"start": block["date"].iloc[0], "end": block["date"].iloc[-1],
                        "days": "+".join(block["day"]), "loss": float(block["expected"].sum())})
    return sorted(options, key=lambda o: (o["loss"], o["start"]))[:top]


def review_leave(model: EarningsModel, driver: str, date, approved=(), max_off: int = 1,
                 tolerance: float = 0.0, avoid=()) -> dict:
    """Fleet rule: approve if the day is no costlier than an average day
    (plus `tolerance`) and not too many drivers are already off.

    `approved` is a list of (driver, date) pairs already granted.
    """
    date = pd.Timestamp(date).normalize()
    avoid = {pd.Timestamp(a).normalize() for a in avoid}
    taken = [pd.Timestamp(d).normalize() for _, d in approved]
    average = sum(model.predict(d, driver)["expected"] for d in range(7)) / 7
    limit = average * (1 + tolerance)
    cost = model.predict(date.dayofweek, driver)["expected"]

    reasons = []
    if date in avoid:
        reasons.append("marked as a high-demand date")
    if taken.count(date) >= max_off:
        reasons.append(f"{max_off} driver(s) already off")
    if cost > limit:
        reasons.append("above-average earning day")

    alternative = None
    if reasons:
        nearby = sorted((date + pd.Timedelta(days=k) for k in range(-3, 4) if k),
                        key=lambda d: (model.predict(d.dayofweek, driver)["expected"], abs((d - date).days)))
        for d in nearby:
            value = model.predict(d.dayofweek, driver)["expected"]
            if d not in avoid and taken.count(d) < max_off and value <= limit:
                alternative = d
                break
    return {"approve": not reasons, "expected_loss": cost, "average_day": average,
            "reasons": reasons, "alternative": alternative}

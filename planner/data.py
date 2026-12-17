"""Load and validate the trip log."""
import pandas as pd

REQUIRED = ["date", "online_hours", "gross_earnings", "status"]


def hmm_to_hours(value: float) -> float:
    """Convert H.MM (6.38 = 6h 38m) to decimal hours."""
    hours = int(value)
    minutes = round((value - hours) * 100)
    if minutes >= 60:
        raise ValueError(f"{value} is not a valid H.MM time; use decimal hours instead")
    return hours + minutes / 60


def load(source, hmm: bool = True) -> pd.DataFrame:
    """Read a CSV (path or file object). Dates are dd-mm-yy.

    A 'driver' column is optional and only needed for fleets.
    """
    df = pd.read_csv(source)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    df = df.dropna(subset=REQUIRED).copy()
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%y")
    df["status"] = df["status"].str.strip().str.lower()
    if "driver" not in df.columns:
        df["driver"] = "me"
    if df.duplicated(["driver", "date"]).any():
        raise ValueError("The same driver has two rows for one date")
    if (df[["online_hours", "gross_earnings"]] < 0).any().any():
        raise ValueError("Hours and earnings cannot be negative")
    df["hours"] = df["online_hours"].map(hmm_to_hours) if hmm else df["online_hours"].astype(float)
    df["weekday"] = df["date"].dt.dayofweek  # Monday = 0
    return df.sort_values(["driver", "date"]).reset_index(drop=True)


def worked(df: pd.DataFrame) -> pd.DataFrame:
    """Only days actually driven. A day off says nothing about demand."""
    w = df[(df["status"] == "worked") & (df["hours"] > 0)].copy()
    w["per_hour"] = w["gross_earnings"] / w["hours"]
    return w

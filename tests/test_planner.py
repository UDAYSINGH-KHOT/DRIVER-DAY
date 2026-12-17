import pandas as pd
import pytest

from planner.data import hmm_to_hours, load, worked
from planner.model import EarningsModel
from planner.schedule import best_window, forecast, review_leave


@pytest.fixture
def df():
    return load("data/data.csv")


def test_hmm():
    assert hmm_to_hours(6.30) == 6.5
    with pytest.raises(ValueError):
        hmm_to_hours(6.75)


def test_days_off_excluded(df):
    assert len(df) == 15 and len(worked(df)) == 12


def test_monday_has_lowest_rate(df):
    m = EarningsModel().fit(df)
    assert m.factor.idxmin() == 0


def test_window_skips_avoided(df):
    m = EarningsModel().fit(df)
    t = forecast(m, "2026-12-18", 14, avoid=["2026-12-21"])
    top = best_window(t, 1)[0]
    assert top["start"] == pd.Timestamp("2026-12-28")


def test_leave_capacity(df):
    m = EarningsModel().fit(df)
    r = review_leave(m, "me", "2026-12-21", approved=[("x", "2026-12-21")])
    assert not r["approve"] and r["alternative"] is not None

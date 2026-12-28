import pandas as pd

from src.evaluate import HORIZON_DAYS, complete, precision_at_k


def tiny():
    return pd.DataFrame({
        "snap_date": pd.to_datetime(["2020-01-31"] * 4 + ["2020-02-29"] * 2),
        "score": [5, 4, 3, 2, 9, 1],
        "recalled_in_180d": [True, False, True, False, True, False],
    })


def test_precision_at_1():
    # January's top signal was recalled, and so was February's
    assert precision_at_k(tiny(), "score", k=1) == 1.0


def test_precision_at_2():
    # One of the top two each month was recalled
    assert precision_at_k(tiny(), "score", k=2) == 0.5


def test_recent_snapshots_are_dropped():
    # The data ends one day before February's answer window closes,
    # so January is finished and February is not, whatever HORIZON_DAYS is
    end = pd.Timestamp("2020-02-29") + pd.Timedelta(days=HORIZON_DAYS - 1)
    kept = complete(tiny(), end=end)
    assert set(kept["snap_date"]) == {pd.Timestamp("2020-01-31")}

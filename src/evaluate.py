"""Shared helpers for measuring how well a ranking works."""
import duckdb
import pandas as pd

HORIZON_DAYS = 365   # how far ahead the label looks. Use 365 if you widened it on Day 7

# Time periods from the plan. Each gap is at least as long as the label window,
# so labels from one period can't reach into the next. The test years are
# opened once, in week 5.
if HORIZON_DAYS <= 183:
    PERIODS = {
        "train": ("2016-01-01", "2021-12-31"),
        "validate": ("2022-07-01", "2023-06-30"),
        "test": ("2024-01-01", "2099-12-31"),
    }
    EXPLORE_BEFORE = "2023-07-01"   # week 2 looks only at snapshots before this
else:   # a 365-day window needs one-year gaps
    PERIODS = {
        "train": ("2016-01-01", "2020-12-31"),
        "validate": ("2022-01-01", "2022-12-31"),
        "test": ("2024-01-01", "2099-12-31"),
    }
    EXPLORE_BEFORE = "2023-01-01"


def data_end():
    """The newest complaint date in the data."""
    return duckdb.sql("SELECT max(known_on) FROM 'data/clean/complaints.parquet'").fetchall()[0][0]


def load_signals(path="data/clean/signals.parquet"):
    signals = pd.read_parquet(path)
    signals["snap_date"] = pd.to_datetime(signals["snap_date"])
    return signals


def complete(signals, end=None):
    """Keep only snapshots whose answer window has fully passed."""
    end = pd.Timestamp(end if end is not None else data_end())
    return signals[signals["snap_date"] <= end - pd.Timedelta(days=HORIZON_DAYS)]


def explore(signals, end=None):
    """Complete snapshots up to the end of the validation period: what week 2 may look at."""
    signals = complete(signals, end)
    return signals[signals["snap_date"] < EXPLORE_BEFORE]


def period(signals, name, end=None):
    """Complete snapshots inside one period: 'train', 'validate' or 'test'."""
    start, stop = PERIODS[name]
    signals = complete(signals, end)
    return signals[(signals["snap_date"] >= start) & (signals["snap_date"] <= stop)]


def precision_at_k(signals, score, k=20, seed=0):
    """Of the top k signals each month, the average share that were recalled.

    `score` is the name of the column to rank by, highest first. Ties are
    broken at random, but the same way on every run.
    """
    keys = [c for c in ["snap_date", "make", "model", "model_year", "component"] if c in signals.columns]
    in_order = signals.sort_values(keys, kind="stable")   # same starting order on every run
    shuffled = in_order.sample(frac=1, random_state=seed)
    top = shuffled.sort_values(score, ascending=False, kind="stable").groupby("snap_date").head(k)
    return top.groupby("snap_date")["recalled_in_180d"].mean().mean()

"""Prove that the features use only what was public on the snapshot date."""
from pathlib import Path

import duckdb
import pandas as pd
import pytest

from src.evaluate import HORIZON_DAYS
from src.inputs import load_inputs

QUERY = Path("sql/signals.sql").read_text().rstrip().rstrip(";")
KEYS = ["snap_date", "make", "model", "model_year", "component"]
LABEL = "recalled_in_180d"


def signals_on(day, complaints_until=None, recalls_until=None):
    """Build the signals for one snapshot date, optionally hiding later data."""
    con = duckdb.connect()
    load_inputs(con, complaints_until, recalls_until)
    con.execute("CREATE TABLE snapshots AS SELECT CAST(? AS DATE) AS snap_date", [day])
    return con.execute(QUERY).df().sort_values(KEYS).reset_index(drop=True)


@pytest.mark.parametrize("day", ["2018-06-30", "2021-12-31", "2024-06-30"])
def test_features_ignore_the_future(day):
    everything = signals_on(day)
    past_only = signals_on(day, complaints_until=day, recalls_until=day)
    assert len(everything) > 0, "No signals on this date, so the test proves nothing"
    features = [c for c in everything.columns if c != LABEL]
    pd.testing.assert_frame_equal(everything[features], past_only[features])


def test_label_looks_only_one_horizon_ahead():
    day = "2021-12-31"
    last_day = (pd.Timestamp(day) + pd.Timedelta(days=HORIZON_DAYS)).date().isoformat()
    everything = signals_on(day)
    limited = signals_on(day, recalls_until=last_day)
    assert everything[LABEL].sum() > 0, "No recalls follow this date, so the test proves nothing"
    pd.testing.assert_series_equal(everything[LABEL], limited[LABEL])




def test_label_looks_the_whole_horizon_ahead():
    """signals.sql and HORIZON_DAYS must agree. A shorter label window in the SQL fails here."""
    day = "2021-12-31"
    almost = (pd.Timestamp(day) + pd.Timedelta(days=HORIZON_DAYS - 90)).date().isoformat()
    everything = signals_on(day)
    cut_short = signals_on(day, recalls_until=almost)
    assert everything[LABEL].sum() > cut_short[LABEL].sum(), (
        f"Recalls in the last 90 days of the {HORIZON_DAYS}-day window change no label. "
        "Check that the label interval in sql/signals.sql matches HORIZON_DAYS in src/evaluate.py")
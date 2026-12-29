"""Checks every published list in ledger/. Runs before each weekly ranking."""
from pathlib import Path

import pandas as pd
import pytest

from src.scores import TOP

LISTS = sorted(Path("ledger").glob("*.csv"))
NEEDED = ["published_utc", "data_through", "rank", "make", "model", "model_year", "component", "score_used"]


@pytest.mark.parametrize("path", LISTS, ids=[p.name for p in LISTS])
def test_published_list_is_well_formed(path):
    lst = pd.read_csv(path)
    assert set(NEEDED) <= set(lst.columns), "a column is missing"
    assert 1 <= len(lst) <= TOP
    assert list(lst["rank"]) == list(range(1, len(lst) + 1)), "ranks must run 1, 2, 3, ..."
    assert (lst["published_utc"].str[:10] == path.stem).all(), "the file name must be the publishing date"
    assert not lst.duplicated(["make", "model", "model_year", "component"]).any(), "a signal appears twice"

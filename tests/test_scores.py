import math

import pandas as pd
import pytest

from src.scores import add_scores


def signal(n_180d, vehicle_total, market_share, n_90d=None, n_prev_90d=None, snap="2022-01-31"):
    n_90d = n_180d if n_90d is None else n_90d
    return {"snap_date": pd.Timestamp(snap), "n_180d": n_180d,
            "share_in_vehicle": n_180d / vehicle_total, "share_in_market": market_share,
            "n_90d": n_90d, "n_prev_90d": n_180d - n_90d if n_prev_90d is None else n_prev_90d}


def test_excess_score_matches_hand_calculation():
    # 3 complaints where 1 was expected: P(X >= 3) = 1 - e^-1 (1 + 1 + 1/2) = 0.0803
    s = add_scores(pd.DataFrame([signal(3, vehicle_total=10, market_share=0.1)]))
    assert s.loc[0, "expected"] == pytest.approx(1.0)
    assert s.loc[0, "excess_score"] == pytest.approx(-math.log10(0.0803), abs=0.001)


def test_growth_score_matches_hand_calculation():
    # 8 of 10 complaints in the last 90 days: P(X >= 8) = (45 + 10 + 1) / 1024
    s = add_scores(pd.DataFrame([signal(10, vehicle_total=100, market_share=0.05, n_90d=8)]))
    assert s.loc[0, "growth_score"] == pytest.approx(-math.log10(56 / 1024), abs=0.001)


def test_shrinking_stops_tiny_vehicles_from_winning():
    tiny = signal(3, vehicle_total=3, market_share=0.01)       # every complaint about one rare part
    large = signal(50, vehicle_total=1000, market_share=0.01)  # 5 times the usual rate, on lots of data
    raw = [t["share_in_vehicle"] / t["share_in_market"] for t in (tiny, large)]
    assert raw[0] > raw[1]                                     # the raw ratio prefers the tiny one
    s = add_scores(pd.DataFrame([tiny, large]), prior=5)
    assert s.loc[1, "ratio_shrunk"] > s.loc[0, "ratio_shrunk"]  # the shrunk ratio prefers the large one


def test_only_clear_signals_are_flagged():
    rows = [signal(60, vehicle_total=1000, market_share=0.01)] + \
           [signal(3, vehicle_total=300, market_share=0.01) for _ in range(50)]
    s = add_scores(pd.DataFrame(rows))
    assert s.loc[0, "flagged"]                 # 60 where 10 were expected
    assert not s.loc[1:, "flagged"].any()      # 3 where 3 were expected

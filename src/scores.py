"""Statistical scores that don't trust small numbers.

Every score here is "higher is more worrying", so they can all be ranked the same way.
"""
import numpy as np
from scipy import stats

LIVE_SCORE = "excess_and_growth"   # the score the weekly list uses. Set it on Day 17
TOP = 20                           # how many signals each weekly list holds
PRIOR = 5   # pretend every vehicle part starts with this many complaints at the usual rate. Tuned on Day 17


def add_scores(signals, prior=PRIOR):
    """Return a copy of the signals with the statistical scores added."""
    s = signals.copy()

    # How many complaints this part would get if it failed as often as it does on other vehicles
    vehicle_total = s["n_180d"] / s["share_in_vehicle"]
    s["vehicle_total"] = vehicle_total
    s["expected"] = vehicle_total * s["share_in_market"]

    # 1. The reporting ratio, pulled towards 1 when the numbers are small
    s["ratio_shrunk"] = (s["n_180d"] + prior) / (s["expected"] + prior)

    # 2. How surprising is this many complaints, if the part were as faulty as usual?
    #    log P(X >= n) for a Poisson count with mean `expected`
    log_p_excess = stats.poisson.logsf(s["n_180d"] - 1, s["expected"])
    s["p_excess"] = np.exp(log_p_excess)
    s["excess_score"] = -log_p_excess / np.log(10)          # 2 means p = 0.01, 3 means p = 0.001

    # 3. How surprising is the last 90 days, compared with the 90 days before?
    #    If nothing changed, each complaint is equally likely to fall in either half
    total = s["n_90d"] + s["n_prev_90d"]
    log_p_growth = stats.binom.logsf(s["n_90d"] - 1, total, 0.5)
    s["growth_score"] = -log_p_growth / np.log(10)

    # 4. Both at once: unusually many complaints, and rising
    s["excess_and_growth"] = s["excess_score"] + s["growth_score"]

    # Thousands of signals are tested each month, so some look surprising by chance alone.
    # Benjamini-Hochberg keeps the share of false alarms among the flagged ones near 5%.
    s["q_excess"] = s.groupby("snap_date")["p_excess"].transform(
        lambda p: stats.false_discovery_control(p, method="bh"))
    s["flagged"] = s["q_excess"] < 0.05
    return s


def top_k(signals, score, k=TOP, seed=0):
    """Each snapshot's k highest-scoring signals, with ties broken at random but repeatably.

    This picks rows exactly the way precision_at_k in evaluate.py counts them,
    so a list you publish and the score you measured always agree.
    """
    keys = [c for c in ["snap_date", "make", "model", "model_year", "component"] if c in signals.columns]
    shuffled = signals.sort_values(keys, kind="stable").sample(frac=1, random_state=seed)
    return shuffled.sort_values(score, ascending=False, kind="stable").groupby("snap_date").head(k)

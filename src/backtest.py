"""Write practice lists for each month of the validation period, as if published then.

These go in backtest/, never in ledger/: they were made after the fact, so they prove nothing.
They show what the scorecard will look like once real lists have aged.
Run with: python -m src.backtest
"""
from pathlib import Path

from src.evaluate import load_signals, period
from src.scores import LIVE_SCORE, add_scores, top_k

COLUMNS = ["published_utc", "data_through", "rank", "make", "model", "model_year", "component",
           "n_90d", "n_prev_90d", "n_180d", "n_severe", "expected", LIVE_SCORE, "flagged", "score_used"]

signals = add_scores(period(load_signals(), "validate"))
out = Path("backtest")
out.mkdir(exist_ok=True)
for snap, top in top_k(signals, LIVE_SCORE).groupby("snap_date"):
    top = top.reset_index(drop=True)
    top["published_utc"] = "backtest, not published"
    top["data_through"] = snap.date().isoformat()
    top["rank"] = range(1, len(top) + 1)
    top["score_used"] = LIVE_SCORE
    top[list(dict.fromkeys(COLUMNS))].round(3).to_csv(out / f"{snap.date()}.csv", index=False)
print(f"Wrote {signals['snap_date'].nunique()} practice lists to {out}/ using '{LIVE_SCORE}'.")

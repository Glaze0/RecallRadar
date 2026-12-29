"""Rank this week's signals and add the top 20 to the ledger.

Run with: python -m src.rank_this_week
A published list is never changed: if today's file already exists, nothing is written.
"""
from datetime import datetime, timezone
from pathlib import Path

import duckdb

from src.inputs import load_inputs
from src.scores import LIVE_SCORE, add_scores, top_k

LEDGER = Path("ledger")
COLUMNS = ["published_utc", "data_through", "rank", "make", "model", "model_year", "component",
           "n_90d", "n_prev_90d", "n_180d", "n_severe", "expected", LIVE_SCORE, "flagged", "score_used"]

published = datetime.now(timezone.utc)
out = LEDGER / f"{published:%Y-%m-%d}.csv"
if out.exists():
    print(f"{out} already exists. A published list is never changed, so nothing was written.")
    raise SystemExit(0)

con = duckdb.connect()
load_inputs(con)
data_through = con.execute("SELECT max(known_on) FROM complaints").fetchall()[0][0]
con.execute("CREATE TABLE snapshots AS SELECT CAST(? AS DATE) AS snap_date", [data_through])
query = Path("sql/signals.sql").read_text().rstrip().rstrip(";")
signals = add_scores(con.execute(query).df())

top = top_k(signals, LIVE_SCORE).reset_index(drop=True)
top["published_utc"] = published.strftime("%Y-%m-%d %H:%M")
top["data_through"] = data_through
top["rank"] = range(1, len(top) + 1)
top["score_used"] = LIVE_SCORE

LEDGER.mkdir(exist_ok=True)
top[list(dict.fromkeys(COLUMNS))].round(3).to_csv(out, index=False)
print(f"Ranked {len(signals):,} signals using data up to {data_through}.")
print(f"Saved the top {len(top)} to {out}:\n")
print(top[["rank", "make", "model", "model_year", "component", "n_180d", LIVE_SCORE, "flagged"]]
      .round(2).to_string(index=False))

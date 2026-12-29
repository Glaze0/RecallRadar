"""Check every published list against the recalls announced since it was published.

Run with: python -m src.score_ledger            (the real ledger)
          python -m src.score_ledger backtest   (the practice lists from Day 20)
"""
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.evaluate import HORIZON_DAYS
from src.inputs import load_inputs

folder = Path(sys.argv[1] if len(sys.argv) > 1 else "ledger")
files = sorted(folder.glob("*.csv"))
if not files:
    raise SystemExit(f"No lists in {folder}/ yet.")

con = duckdb.connect()
load_inputs(con)
newest_recall = pd.Timestamp(con.execute("SELECT max(reported_on) FROM recalls").fetchall()[0][0])

lists = pd.concat([pd.read_csv(f).assign(list_file=f.name) for f in files], ignore_index=True)
con.register("lists", lists)
rows = con.execute(f"""
    SELECT l.list_file, CAST(l.data_through AS DATE) AS data_through, l.rank,
           l.make, l.model, l.model_year, l.component,
           min(r.reported_on) AS recalled_on
    FROM lists l
    LEFT JOIN recalls r
      ON (r.make, r.model, r.model_year, r.component) = (l.make, l.model, l.model_year, l.component)
     AND r.reported_on >  CAST(l.data_through AS DATE)
     AND r.reported_on <= CAST(l.data_through AS DATE) + INTERVAL {HORIZON_DAYS} DAY
    GROUP BY ALL
    ORDER BY l.list_file, l.rank""").df()

window_ends = pd.to_datetime(rows["data_through"]) + pd.Timedelta(days=HORIZON_DAYS)
rows["status"] = np.where(rows["recalled_on"].notna(), "recalled",
                          np.where(window_ends > newest_recall, "still open", "not recalled"))
rows["days_to_recall"] = (pd.to_datetime(rows["recalled_on"]) - pd.to_datetime(rows["data_through"])).dt.days

summary = (rows.groupby(["list_file", "data_through"])["status"].value_counts().unstack(fill_value=0)
           .reindex(columns=["recalled", "not recalled", "still open"], fill_value=0).reset_index())
# A list's hit rate is final only once its whole window has passed. Until then it stays blank.
finished = summary["still open"] == 0
summary["hit_rate_pct"] = (100 * summary["recalled"] / (summary["recalled"] + summary["not recalled"])
                           ).round(1).where(finished)

Path("reports").mkdir(exist_ok=True)
rows.to_csv(f"reports/scorecard_{folder.name}.csv", index=False)
print(f"Recalls known up to {newest_recall.date()}. Each list is checked {HORIZON_DAYS} days ahead.\n")
print(summary.to_string(index=False, na_rep="-"))
if finished.any():
    print(f"\nFinished lists: {finished.sum()}. Average hit rate: {summary['hit_rate_pct'].mean():.1f}%")
else:
    print("\nNo list has finished its window yet, so there is no hit rate yet. Recalls so far:",
          summary["recalled"].sum())
hits = rows[rows["status"] == "recalled"]
if len(hits):
    print(f"Median days from publishing to recall: {hits['days_to_recall'].median():.0f}")
print(f"\nSaved every row to reports/scorecard_{folder.name}.csv")

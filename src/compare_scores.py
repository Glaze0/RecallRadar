"""Tune the shrunk ratio on the training months, then compare every score on the validation months.

Run with: python -m src.compare_scores
"""
import matplotlib
matplotlib.use("Agg")   # save the chart without opening a window
import matplotlib.pyplot as plt
import pandas as pd

from src.evaluate import load_signals, period, precision_at_k
from src.scores import add_scores, top_k

PRIORS = [1, 2, 5, 10, 20, 50, 100]
SCORES = {
    "n_180d": "complaint count (week 2)",
    "reporting_ratio": "raw reporting ratio (week 2)",
    "ratio_shrunk": "shrunk reporting ratio",
    "excess_score": "more complaints than expected",
    "growth_score": "complaints rising",
    "excess_and_growth": "both added together",
}

signals = load_signals()
train, validate = period(signals, "train"), period(signals, "validate")

# 1. Choose PRIOR using the training months only, so the validation months stay a fair test
print("Shrunk ratio, Precision@20 in the training months:")
tuning = pd.Series({p: 100 * precision_at_k(add_scores(train, prior=p), "ratio_shrunk") for p in PRIORS})
tuning.index.name = "PRIOR"
print(tuning.round(1).to_string())
best_prior = int(tuning.idxmax())
print(f"Best PRIOR on the training months: {best_prior}\n")

# 2. Compare every score on the validation months
scored = add_scores(validate, prior=best_prior)
rows = []
for score, meaning in SCORES.items():
    top = top_k(scored, score)
    rows.append({"score": score, "meaning": meaning,
                 "p20_pct": round(100 * precision_at_k(scored, score), 1),
                 "median_vehicle_total": int(top["vehicle_total"].median()),
                 "flagged_in_top20_pct": round(100 * top["flagged"].mean(), 1)})
table = pd.DataFrame(rows).sort_values("p20_pct", ascending=False)

print(f"Validation months: {scored.snap_date.nunique()}. "
      f"A random pick of 20 would score about {100 * scored.recalled_in_180d.mean():.1f}%.")
print(table.to_string(index=False))
flagged = scored[scored["flagged"]]
print(f"\nFlagged signals per month (q < 0.05): {len(flagged) / scored.snap_date.nunique():.0f} on average,"
      f" and {100 * flagged.recalled_in_180d.mean():.1f}% of them were recalled.")

table.assign(prior=best_prior).to_csv("reports/score_comparison.csv", index=False)

ax = table.iloc[::-1].plot(x="meaning", y="p20_pct", kind="barh", color="#7f9fbf", legend=False, figsize=(8, 3.5))
ax.axvline(100 * scored.recalled_in_180d.mean(), color="black", linestyle="--", label="random pick")
ax.set_xlabel("Precision@20 in the validation period (%)")
ax.set_ylabel("")
ax.set_title("Week 3 scores against the week 2 rules")
ax.legend()
plt.tight_layout()
plt.savefig("reports/score_comparison.png", dpi=150)
print("Saved reports/score_comparison.csv and reports/score_comparison.png")

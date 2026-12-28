"""Do complaints before a recall land in the same group as the recall?

For each recall group, looks at the vehicles' complaints in the 180 days before
the recall and compares each complaint group's share with its usual share.
Uses recalls before 2022 only (the training years), so later years stay unseen.
"""
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

from src.inputs import load_inputs

BEFORE = "2022-01-01"

con = duckdb.connect()
load_inputs(con)

cells = con.execute("""
    WITH recalled AS (
        SELECT make, model, model_year, component AS recall_group, min(reported_on) AS reported_on
        FROM recalls GROUP BY ALL
        HAVING min(reported_on) >= DATE '2016-01-01' AND min(reported_on) < CAST(? AS DATE)
    )
    SELECT r.recall_group, c.component AS complaint_group, count(DISTINCT c.odino) AS complaints
    FROM recalled r
    JOIN complaints c
      ON c.make = r.make AND c.model = r.model AND c.model_year = r.model_year
     AND c.known_on <  r.reported_on
     AND c.known_on >= r.reported_on - INTERVAL 180 DAY
    GROUP BY ALL""", [BEFORE]).df()
usual = con.execute("""
    SELECT component AS complaint_group, count(DISTINCT odino) AS n
    FROM complaints WHERE known_on < CAST(? AS DATE) GROUP BY ALL""", [BEFORE]).df()

table = cells.pivot_table(index="recall_group", columns="complaint_group", values="complaints", fill_value=0)
share = table.div(table.sum(axis=1), axis=0)
usual_share = usual.set_index("complaint_group")["n"] / usual["n"].sum()
lift = (share / usual_share.reindex(share.columns)).round(2)

rows = []
for group in lift.index:
    others = lift.loc[group].drop(group, errors="ignore")
    rows.append({
        "recall_group": group,
        "complaints_before": int(table.loc[group].sum()),
        "same_group_pct": round(100 * share.loc[group].get(group, 0), 1),
        "same_group_lift": lift.loc[group].get(group, float("nan")),
        "strongest_other_group": others.idxmax(),
        "its_lift": others.max(),
    })
report = pd.DataFrame(rows).sort_values("complaints_before", ascending=False)
print("Complaints in the 180 days before recalls, by recall group (recalls before 2022):\n")
print(report.to_string(index=False))

Path("reports").mkdir(exist_ok=True)
lift.to_csv("reports/component_lift.csv")
fig, ax = plt.subplots(figsize=(11, 8))
image = ax.imshow(lift.clip(upper=5).values, cmap="Blues", vmin=0, vmax=5)
ax.set_xticks(range(len(lift.columns)), lift.columns, rotation=60, ha="right", fontsize=8)
ax.set_yticks(range(len(lift.index)), lift.index, fontsize=8)
ax.set_xlabel("Group of the complaints filed before the recall")
ax.set_ylabel("Group of the recall")
ax.set_title("How much more common each complaint group was before recalls (1 = usual)")
fig.colorbar(image, label="Lift, capped at 5")
fig.tight_layout()
fig.savefig("reports/component_lift.png", dpi=150)
print("\nSaved reports/component_lift.csv and reports/component_lift.png")

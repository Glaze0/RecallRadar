"""Record the key numbers after each change, so you can see what every change did.

Run with: python -m src.summary "what you changed"
Numbers use data up to the end of the validation period only. The test years stay unseen.
"""
import sys
from datetime import datetime
from pathlib import Path

import duckdb
import pandas as pd

from src.evaluate import EXPLORE_BEFORE, HORIZON_DAYS, explore, load_signals, period, precision_at_k
from src.inputs import load_inputs

LOG = Path("reports/progress.csv")
label = " ".join(sys.argv[1:]) or "no description"

con = duckdb.connect()
load_inputs(con)

match_pct = con.execute("""
    SELECT round(100 * avg((m.make IS NOT NULL)::INT), 1)
    FROM recalls r
    LEFT JOIN (SELECT DISTINCT make, model FROM complaints) m USING (make, model)
    WHERE r.reported_on >= DATE '2016-01-01' AND r.reported_on < CAST(? AS DATE)""",
    [EXPLORE_BEFORE]).fetchall()[0][0]

ceiling_pct = con.execute(f"""
    WITH pairs AS (
      SELECT make, model, model_year, component, min(reported_on) AS reported_on
      FROM recalls GROUP BY ALL
      HAVING min(reported_on) >= DATE '2016-01-01' AND min(reported_on) < CAST(? AS DATE)
    ),
    prior AS (
      SELECT p.*, count(DISTINCT c.odino) AS n
      FROM pairs p LEFT JOIN complaints c
        ON (c.make, c.model, c.model_year, c.component) = (p.make, p.model, p.model_year, p.component)
       AND c.known_on < p.reported_on
       AND c.known_on >= p.reported_on - INTERVAL {HORIZON_DAYS} DAY
      GROUP BY ALL
    )
    SELECT round(100 * avg((n >= 3)::INT), 1) FROM prior""", [EXPLORE_BEFORE]).fetchall()[0][0]

signals = load_signals()
seen = explore(signals)
validate = period(signals, "validate")

row = {
    "when": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "change": label,
    "recall_match_pct": match_pct,
    "signal_rows": len(seen),
    "base_rate_pct": round(100 * seen["recalled_in_180d"].mean(), 2),
    "recalled_pairs": seen.loc[seen["recalled_in_180d"], ["make", "model", "model_year", "component"]]
                          .drop_duplicates().shape[0],
    "ceiling_pct": ceiling_pct,
    "p20_count_pct": round(100 * precision_at_k(validate, "n_180d"), 1),
    "p20_ratio_pct": round(100 * precision_at_k(validate, "reporting_ratio"), 1),
}

LOG.parent.mkdir(exist_ok=True)
log = pd.concat([pd.read_csv(LOG), pd.DataFrame([row])]) if LOG.exists() else pd.DataFrame([row])
log.to_csv(LOG, index=False)
print(f"\nProgress so far (saved in {LOG}):")
print(log.to_string(index=False))

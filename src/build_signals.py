"""Apply the hand-made maps, run the feature and label query, save the result.

Run with: python -m src.build_signals
"""
from pathlib import Path

import duckdb

from src.evaluate import HORIZON_DAYS
from src.inputs import load_inputs

START = "2016-01-01"   # first snapshot. Use "2020-01-01" if your laptop runs out of memory

con = duckdb.connect()
load_inputs(con)

# One snapshot at the end of every month, up to the newest complaint
con.execute("""CREATE TABLE snapshots AS
    SELECT last_day(d::DATE) AS snap_date
    FROM range(CAST(? AS DATE), (SELECT max(known_on) FROM complaints), INTERVAL 1 MONTH) t(d)
    WHERE last_day(d::DATE) <= (SELECT max(known_on) FROM complaints)""", [START])

query = Path("sql/signals.sql").read_text().rstrip().rstrip(";")
con.execute(f"CREATE TABLE signals AS {query}")
con.execute("COPY signals TO 'data/clean/signals.parquet' (FORMAT parquet)")


def show(title, sql):
    print(f"\n{title}")
    print(con.execute(sql).df().to_string(index=False))


show("Snapshots", """
    SELECT min(snap_date) AS first_snapshot, max(snap_date) AS last_snapshot, count(*) AS snapshots
    FROM snapshots""")
show(f"Signals and base rate (snapshots whose {HORIZON_DAYS}-day answer is known)", f"""
    SELECT count(*) AS signal_rows,
           round(100 * avg(recalled_in_180d::INT), 2) AS base_rate_pct,
           count(DISTINCT (make, model, model_year, component))
             FILTER (WHERE recalled_in_180d) AS recalled_pairs
    FROM signals
    WHERE snap_date <= (SELECT max(known_on) FROM complaints) - INTERVAL {HORIZON_DAYS} DAY""")
show("Coverage ceiling", Path("sql/coverage.sql").read_text())
show("Recalled models never seen in complaints", Path("sql/unmatched_models.sql").read_text())

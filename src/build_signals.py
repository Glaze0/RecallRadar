"""Apply the component map, run the feature and label query, save the result."""
from pathlib import Path
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE cmap AS SELECT component_raw AS prefix, component "
            "FROM read_csv('data/component_map.csv', header=true, all_varchar=true) WHERE component <> ''")

for table in ("complaints", "recalls"):
    con.execute(f"""CREATE TABLE {table} AS
        SELECT t.*, m.component FROM 'data/clean/{table}.parquet' t
        JOIN cmap m ON m.prefix = split_part(t.component_raw, ':', 1)""")

con.execute("""CREATE TABLE snapshots AS
    SELECT last_day(d::DATE) AS snap_date
    FROM range(DATE '2016-01-01', DATE '2026-06-01', INTERVAL 1 MONTH) t(d)""")

query = Path("sql/signals.sql").read_text().rstrip().rstrip(";")
con.execute(f"CREATE TABLE signals AS {query}")
con.execute("COPY signals TO 'data/clean/signals.parquet' (FORMAT parquet)")



def show(title, sql):
    print(f"\n{title}")
    print(con.execute(sql).df().to_string(index=False))


show("Signals and base rate", """
    SELECT count(*) AS signal_rows,
           round(100 * avg(recalled_in_180d::INT), 2) AS base_rate_pct,
           count(DISTINCT (make, model, model_year, component))
             FILTER (WHERE recalled_in_180d) AS recalled_pairs
    FROM signals""")
show("Coverage ceiling", Path("sql/coverage.sql").read_text())
show("Recalled models never seen in complaints", Path("sql/unmatched_models.sql").read_text())

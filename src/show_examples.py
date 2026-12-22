"""Pick three signals that were followed by a recall, and print the SQL to check each in Workbench."""
import duckdb

con = duckdb.connect()
dupes = con.execute("""
    SELECT count(*) - count(DISTINCT (snap_date, make, model, model_year, component))
    FROM 'data/clean/signals.parquet'""").fetchall()[0][0]
print(f"Repeated rows in the signals table: {dupes} (should be 0)\n")

rows = con.execute("""
    SELECT CAST(snap_date AS DATE)::VARCHAR AS snap, make, model, model_year, component, n_180d
    FROM 'data/clean/signals.parquet'
    WHERE recalled_in_180d AND n_180d BETWEEN 3 AND 40
    QUALIFY row_number() OVER (PARTITION BY component ORDER BY n_180d DESC, snap_date) = 1
    ORDER BY n_180d DESC LIMIT 3""").fetchall()

for n, (snap, make, model, year, part, expected) in enumerate(rows, 1):
    names = [r[0] for r in con.execute(
        "SELECT component_raw FROM read_csv('data/component_map.csv', header=true, all_varchar=true) "
        "WHERE component = ?", [part]).fetchall()]
    q = lambda s: "'" + s.replace("'", "''") + "'"
    where = f"make = {q(make)} AND model = {q(model)} AND model_year = {year}\n" \
            f"  AND SUBSTRING_INDEX(component_raw, ':', 1) IN ({', '.join(map(q, names))})"
    print(f"-- SIGNAL {n}: {year} {make} {model}, {part}, on {snap}")
    print(f"-- The complaint count below should be {expected}")
    print(f"SELECT COUNT(DISTINCT odino) AS complaints FROM complaints\nWHERE {where}\n"
          f"  AND known_on <= '{snap}' AND known_on > '{snap}' - INTERVAL 180 DAY;\n")
    print(f"-- The first date below should fall within 180 days after {snap}")
    print(f"SELECT campaign, reported_on, DATEDIFF(reported_on, '{snap}') AS days_later FROM recalls\nWHERE {where}\n"
          f"  AND reported_on > '{snap}' ORDER BY reported_on LIMIT 1;\n")

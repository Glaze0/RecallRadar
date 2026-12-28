"""Load the clean tables and apply your hand-made maps.

Used by build_signals, summary, the audits and the tests, so every part of the
project reads the data in exactly the same way.
"""
from pathlib import Path

COMPONENT_MAP = Path("data/component_map.csv")
MODEL_MAP = Path("data/model_map.csv")          # optional: made on Day 9
TEXT_COLUMN = {"complaints": "story", "recalls": "defect"}   # long text, not needed here


def _read_map(con, name, path, key_cols, value_col):
    """Load a hand-made CSV, drop blank rows, and stop if a key appears twice."""
    cols = ", ".join(f"upper(trim({c})) AS {c}" for c in key_cols + [value_col])
    con.execute(f"""CREATE OR REPLACE TABLE {name} AS
        SELECT DISTINCT {cols}
        FROM read_csv('{path.as_posix()}', header=true, all_varchar=true)
        WHERE coalesce(trim({value_col}), '') <> ''""")
    keys = ", ".join(key_cols)
    clashes = con.execute(f"""SELECT {keys}, string_agg({value_col}, ' / ') AS values
        FROM {name} GROUP BY {keys} HAVING count(*) > 1""").df()
    if len(clashes):
        raise SystemExit(f"{path} gives two different answers for the same name. Fix these rows:\n"
                         + clashes.to_string(index=False))


def load_inputs(con, complaints_until=None, recalls_until=None):
    """Create the tables `complaints` and `recalls` in the connection `con`.

    Each row gets its component group, and recall model names are fixed with
    data/model_map.csv if it exists. The two `until` dates are for the leakage
    tests: they keep only rows that were public by that date.
    """
    _read_map(con, "component_map", COMPONENT_MAP, ["component_raw"], "component")
    if MODEL_MAP.exists():
        _read_map(con, "model_map", MODEL_MAP, ["make", "model_raw"], "model")
    else:
        con.execute("CREATE OR REPLACE TABLE model_map (make VARCHAR, model_raw VARCHAR, model VARCHAR)")

    date_column = {"complaints": "known_on", "recalls": "reported_on"}
    until = {"complaints": complaints_until, "recalls": recalls_until}
    for table in ("complaints", "recalls"):
        cutoff = f"AND t.{date_column[table]} <= DATE '{until[table]}'" if until[table] else ""
        con.execute(f"""CREATE OR REPLACE TABLE {table} AS
            SELECT t.* EXCLUDE ({TEXT_COLUMN[table]}, model),
                   coalesce(mm.model, t.model) AS model,
                   cm.component
            FROM 'data/clean/{table}.parquet' t
            JOIN component_map cm ON cm.component_raw = trim(split_part(t.component_raw, ':', 1))
            LEFT JOIN model_map mm ON mm.make = t.make AND mm.model_raw = t.model
            WHERE true {cutoff}""")

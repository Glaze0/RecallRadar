"""Show which rules the data breaks, how often, and with which values."""
import duckdb
import pandera.pandas as pa
from src.schema import complaints_schema

cols = ", ".join(complaints_schema.columns)
df = duckdb.sql(f"SELECT {cols} FROM 'data/clean/complaints.parquet'").df()

try:
    complaints_schema.validate(df, lazy=True)
    print(f"All {len(df):,} rows pass every rule.")
except pa.errors.SchemaErrors as err:
    bad = err.failure_cases
    print(bad.groupby(["column", "check"], dropna=False).size().to_string())
    print("\nExamples:")
    print(bad[["column", "check", "failure_case", "index"]].groupby("check").head(3).to_string(index=False))

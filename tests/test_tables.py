import duckdb
import pandera.pandas as pa
import pytest
from src.schema import complaints_schema

COLS = "odino, make, model_year, received_on, known_on, miles, injured"


@pytest.fixture(scope="module")
def sample():
    return duckdb.sql(
        f"SELECT {COLS} FROM 'data/clean/complaints.parquet' USING SAMPLE 50000 ROWS"
    ).df()


def test_real_data_passes(sample):
    complaints_schema.validate(sample, lazy=True)


def test_bad_year_is_rejected(sample):
    bad = sample.copy()
    bad.loc[bad.index[0], "model_year"] = 1492
    with pytest.raises(pa.errors.SchemaErrors):
        complaints_schema.validate(bad, lazy=True)

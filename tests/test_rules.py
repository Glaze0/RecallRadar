import pandera.pandas as pa
import pytest

from src.build_tables import CMPL, check_width
from src.schema import complaints_schema
from tests.test_tables import sample


def test_future_date_is_rejected(sample):
    bad = sample.copy()
    bad.loc[bad.index[0], ["received_on", "known_on"]] = "2099-01-01"
    with pytest.raises(pa.errors.SchemaErrors):
        complaints_schema.validate(bad, lazy=True)


def test_blank_odino_is_rejected(sample):
    bad = sample.copy()
    bad.loc[bad.index[0], "odino"] = ""
    with pytest.raises(pa.errors.SchemaErrors):
        complaints_schema.validate(bad, lazy=True)


def test_missing_column_stops_the_run(tmp_path):
    short_file = tmp_path / "bad.txt"
    short_file.write_text("\t".join(["x"] * (len(CMPL) - 1)) + "\n")
    with pytest.raises(SystemExit):
        check_width(short_file, CMPL)
import pandas as pd
import pandera.pandas as pa

TODAY = pd.Timestamp.today()

complaints_schema = pa.DataFrameSchema(
    {
        # NEW: the incident number is never blank
        "odino": pa.Column(str, pa.Check.str_length(min_value=1), nullable=False),
        "make": pa.Column(str, nullable=False),
        "model_year": pa.Column("Int64", pa.Check.in_range(1950, 2028), coerce=True),
        # NEW: a complaint can't arrive in the future
        "received_on": pa.Column(
            "datetime64[ns]",
            [pa.Check.ge("2015-01-01"), pa.Check.le(TODAY)],
            coerce=True,
        ),
        "known_on": pa.Column("datetime64[ns]", pa.Check.ge("2015-01-01"), coerce=True),
        "miles": pa.Column("Int64", pa.Check.ge(0), nullable=True, coerce=True),
        # NEW: injuries are between 0 and 99
        "injured": pa.Column("Int64", pa.Check.in_range(0, 99), nullable=True, coerce=True),
    },
    checks=pa.Check(lambda df: df["known_on"] >= df["received_on"],
                    error="known_on is earlier than received_on"),
)
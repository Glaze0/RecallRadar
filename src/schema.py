import pandera.pandas as pa

complaints_schema = pa.DataFrameSchema(
    {
        "odino": pa.Column(str, nullable=False),
        "make": pa.Column(str, nullable=False),
        "model_year": pa.Column("Int64", pa.Check.in_range(1950, 2028), coerce=True),
        "received_on": pa.Column("datetime64[ns]", pa.Check.ge("2015-01-01"), coerce=True),
        "known_on": pa.Column("datetime64[ns]", pa.Check.ge("2015-01-01"), coerce=True),
        "miles": pa.Column("Int64", pa.Check.ge(0), nullable=True, coerce=True),
    },
    checks=pa.Check(lambda df: df["known_on"] >= df["received_on"],
                    error="known_on is earlier than received_on"),
)

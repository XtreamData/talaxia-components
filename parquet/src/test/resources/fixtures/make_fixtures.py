"""Parquet files written by another tool (pyarrow), read by the tests (ForeignFilesTest). Run again with pyarrow installed:
python3 make_fixtures.py (writes the .parquet files next to it)."""
import datetime as dt
import decimal as d
import os

import pyarrow as pa
import pyarrow.parquet as pq

here = os.path.dirname(os.path.abspath(__file__))
D = d.Decimal
utc = dt.timezone.utc

t = pa.table({
    "id": pa.array([1, 2, 3], pa.int64()),
    "city": ["Lyon", None, "Malmö"],
    "price": pa.array([D("10.50"), D("-3.20"), None], pa.decimal128(10, 2)),
    "huge": pa.array([D("12345678901234567890.123456"), None, D("-0.000001")], pa.decimal128(38, 6)),
    "day": pa.array([dt.date(2026, 12, 4), dt.date(1969, 7, 20), None], pa.date32()),
    "at_us": pa.array([dt.datetime(2026, 12, 4, 20, 15, 30, 123456, tzinfo=utc), None, dt.datetime(1970, 1, 1, tzinfo=utc)], pa.timestamp("us", tz="UTC")),
    "at_local": pa.array([dt.datetime(2026, 12, 4, 20, 15, 30), None, None], pa.timestamp("ms")),
    "small": pa.array([1, -2, None], pa.int16()),
    "u32": pa.array([4_000_000_000, 0, None], pa.uint32()),
    "ratio": pa.array([0.5, None, 1e300], pa.float64()),
    "flag": pa.array([True, False, None]),
    "blob": pa.array([b"\x00\x01", None, b""], pa.binary()),
    "tags": pa.array([["a", "b"], [], None], pa.list_(pa.string())),
    "point": pa.array([{"x": 1, "y": "one"}, None, {"x": None, "y": "q\"uote"}], pa.struct([("x", pa.int32()), ("y", pa.string())])),
    "attrs": pa.array([[("k1", 1)], None, []], pa.map_(pa.string(), pa.int32())),
})
pq.write_table(t, os.path.join(here, "pyarrow.parquet"), compression="zstd")
# decimals stored as integers (INT32 / INT64), as Spark does for small ones
pq.write_table(pa.table({"p9": pa.array([D("1234567.89"), None], pa.decimal128(9, 2)), "p18": pa.array([D("-123456789012.345678"), D("0")], pa.decimal128(18, 6))}),
               os.path.join(here, "int_decimals.parquet"), store_decimal_as_integer=True)
# INT96 timestamps, as Hive, Impala and older Spark wrote them
pq.write_table(pa.table({"ts": pa.array([dt.datetime(2026, 12, 4, 20, 15, 30, 500000), dt.datetime(1999, 12, 31, 23, 59, 59)], pa.timestamp("us"))}),
               os.path.join(here, "int96.parquet"), use_deprecated_int96_timestamps=True)

# Parquet components

**Parquet Input** (tFileInputParquet) and **Parquet Output** (tFileOutputParquet) read and write Apache Parquet files,
the column file format of Spark, Snowflake exports, pandas and most data lakes. They are Talaxia's own components,
written with the Talend Component Kit (1.62.1), in the component package **talaxia-parquet**. In the palette under
Files > Parquet.

They replace the Talaxie Parquet plugin (`talaxieParquet` 0.0.5), which could not write decimals and read them as empty
values. Needs Talaxia Web Studio 0.54.0 or later (Read columns from file…).

| Component | Does |
| --- | --- |
| tFileOutputParquet | Writes its input rows to a Parquet file, one Parquet column per schema column (`NB_LINE`, `FILE_NAME`) |
| tFileInputParquet | Reads a Parquet file's rows into the schema's columns (`NB_LINE`) |

The files are on the Job Engine's machine (local disk or a folder mounted there), not in cloud storage.

## Parquet Output

- **File name**: the file to write, as Java (`context.out_dir + "/sales.parquet"`).
- **Compression**: Snappy (the default), Gzip, Zstandard or None.
- **If the file exists**: *Keep it, write a numbered new file* (the default): sales.parquet stays, the new file is
  sales_1.parquet, then sales_2.parquet...; *Delete it and write a new one*; or *Stop with an error*.
  The global variable `FILE_NAME` (Ctrl+Space) is the file written; `NB_LINE` the number of rows.
- **Create the folder if it does not exist** (on by default).
- Advanced settings: **Timestamp unit** (milliseconds or microseconds), **Decimals with more digits** (stop, or round
  half up to the column's Precision), **Row group size**, **Page size** and **Use dictionary encoding**.

The file is made when the job starts, so with no rows it holds the columns only. If the job stops on an error, the
file holds the rows written before it.

## Parquet Input

- **File name**: the file to read. **Read columns from file…**, next to it, reads the file's columns (from its footer,
  on the server) and shows them with their Parquet type and the Talaxia type each becomes; tick the ones wanted, then
  **Add to the schema** or **Replace the schema**. The file must be in the Job Engine's folder (`/files`), as for
  Read the file of file schemas. Each read is in the studio's audit trail (*file.columns*).
- Columns are found in the file by name (the column's *DB column* name when it has one, so a file column such as
  `Job Name` can be read into `Job_Name`); the case of the name does not matter when only one column matches.
- **Missing columns**: a schema column the file does not have stops the job (the message lists the file's columns),
  or is given an empty value.
- Advanced settings, **Nested columns**: a list, a map or a structure stops the job, or is read as JSON text into a
  String column (`["a","b"]`, `{"x":1,"y":"one"}`).

## Types

| Talaxia column | Written as | Read from |
| --- | --- | --- |
| String, Character | STRING | STRING, ENUM, JSON, UUID; BINARY with no type is read as UTF-8 text |
| Integer, Short, Byte | INT32 (INT16, INT8) | INT32, INT8, INT16, unsigned INT8 and INT16 |
| Long | INT64 | INT64, INT32, unsigned INT32 |
| Float, Double | FLOAT, DOUBLE | FLOAT, DOUBLE, and the other numbers |
| Boolean | BOOLEAN | BOOLEAN |
| **BigDecimal** | **DECIMAL(Length, Precision)**: stored as INT32 up to 9 digits, INT64 up to 18, else a fixed-length binary. An empty Length is 38, an empty Precision 10 | **every DECIMAL** (INT32, INT64, BINARY or fixed), exactly; unsigned INT64 |
| Date | **DATE** when the column's date pattern has no time (`"yyyy-MM-dd"`), else **TIMESTAMP** in UTC | DATE, TIMESTAMP (ms, µs, ns; UTC or local), INT96 (Hive, Impala, older Spark) |
| byte[] | BINARY | BINARY, fixed-length binary |

A date-only value stays the same day in every tool (4 December is 4 December), whatever the time zone of the job.
Read columns from file gives date-only columns the pattern `"yyyy-MM-dd"` and timestamps `"yyyy-MM-dd HH:mm:ss"`.

**Nothing is lost silently.** A value that does not fit its column stops the job with a message that names the row and
the column: a decimal with more digits than the column's Length, or more after the point than its Precision (unless
rounding is chosen); a number too big for an Integer; text read into a number column. Object, List and Document columns
cannot be written or read.

## Libraries and tests

The package carries Apache Parquet 1.15.2 and the few Hadoop classes it needs (16 files, about 27 MB).

Unit tests are in `src/test` (run by `tools/package.py` and CI). End-to-end checks against a running studio:
`checks/parquet.py` (see the repository's README).

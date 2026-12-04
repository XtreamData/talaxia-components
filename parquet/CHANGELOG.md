# Parquet components: changes

## 1.0.1 (2026-12-04)

- New icons, in the style of the other file components: a page with a blue PARQ label; Parquet Input with a purple
  arrow out of the file (read), Parquet Output with a green arrow into it (write). Nothing else changes: jobs need no
  change.

## 1.0.0 (2026-12-04)

- Parquet Input (tFileInputParquet) and Parquet Output (tFileOutputParquet): Apache Parquet files with exact decimals,
  DATE for date-only columns, INT96 and every Parquet type read, nested columns as JSON, numbered files when the file
  exists, Read columns from file. Needs Talaxia Web Studio 0.54.0.

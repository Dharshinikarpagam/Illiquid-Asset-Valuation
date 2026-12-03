
import duckdb

input_file = "data/processed/model_features.parquet"

train_file = "data/processed/train.parquet"
calibration_file = "data/processed/calibration.parquet"
test_file = "data/processed/test.parquet"

con = duckdb.connect()

con.execute("SET memory_limit = '2GB'")
con.execute("SET temp_directory = 'data/processed/duckdb_temp'")

print("Finding chronological split dates...")

dates = con.execute(f"""
    SELECT
        quantile_cont(trd_exctn_dt, 0.70) AS train_end,
        quantile_cont(trd_exctn_dt, 0.85) AS calibration_end
    FROM read_parquet('{input_file}')
""").fetchone()

train_end = dates[0]
calibration_end = dates[1]

print("Training ends:", train_end)
print("Calibration ends:", calibration_end)

print("\nCreating training dataset...")

con.execute(f"""
COPY (
    SELECT *
    FROM read_parquet('{input_file}')
    WHERE trd_exctn_dt <= DATE '{train_end}'
)
TO '{train_file}'
(FORMAT PARQUET, COMPRESSION ZSTD)
""")

print("Creating calibration dataset...")

con.execute(f"""
COPY (
    SELECT *
    FROM read_parquet('{input_file}')
    WHERE trd_exctn_dt > DATE '{train_end}'
      AND trd_exctn_dt <= DATE '{calibration_end}'
)
TO '{calibration_file}'
(FORMAT PARQUET, COMPRESSION ZSTD)
""")

print("Creating testing dataset...")

con.execute(f"""
COPY (
    SELECT *
    FROM read_parquet('{input_file}')
    WHERE trd_exctn_dt > DATE '{calibration_end}'
)
TO '{test_file}'
(FORMAT PARQUET, COMPRESSION ZSTD)
""")

print("\nDATA SPLIT RESULTS")
print("------------------")

for name, path in [
    ("Training", train_file),
    ("Calibration", calibration_file),
    ("Testing", test_file)
]:
    count = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{path}')"
    ).fetchone()[0]

    print(f"{name} records: {count}")

print("\nChronological split completed successfully!")

con.close()

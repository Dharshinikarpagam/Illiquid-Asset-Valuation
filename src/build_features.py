
import duckdb
import os

# Input dataset
input_file = "data/raw/daily_panel_2026_2017_2025.parquet"

# Output dataset
output_file = "data/processed/model_features.parquet"

# Create output folder if it does not exist
os.makedirs("data/processed", exist_ok=True)

# Connect to DuckDB
con = duckdb.connect()

# Set memory limit
con.execute("SET memory_limit = '2GB'")

# Temporary storage
con.execute("SET temp_directory = 'data/processed/duckdb_temp'")

print("Building historical features...")

query = f"""
SELECT
    *,

    -- Calculate days between previous and current trade
    DATE_DIFF(
        'day',
        previous_trade_date,
        trd_exctn_dt
    ) AS days_since_previous_trade

FROM (
    SELECT
        cusip_id,
        trd_exctn_dt,

        -- Target: price we want to predict
        pr,

        -- Bond characteristics
        bond_age,
        bond_maturity,
        bond_amt_outstanding,
        ff12num,

        -- Previous recorded information for the same bond
        LAG(pr) OVER (
            PARTITION BY cusip_id
            ORDER BY trd_exctn_dt
        ) AS previous_price,

        LAG(trd_exctn_dt) OVER (
            PARTITION BY cusip_id
            ORDER BY trd_exctn_dt
        ) AS previous_trade_date,

        LAG(trade_count) OVER (
            PARTITION BY cusip_id
            ORDER BY trd_exctn_dt
        ) AS previous_trade_count,

        LAG(qvolume) OVER (
            PARTITION BY cusip_id
            ORDER BY trd_exctn_dt
        ) AS previous_qvolume,

        LAG(dvolume) OVER (
            PARTITION BY cusip_id
            ORDER BY trd_exctn_dt
        ) AS previous_dvolume

    FROM read_parquet('{input_file}')
)

WHERE previous_price IS NOT NULL
  AND previous_trade_date IS NOT NULL
"""

# Save the prepared dataset as Parquet
con.execute(f"""
COPY ({query})
TO '{output_file}'
(FORMAT PARQUET, COMPRESSION ZSTD)
""")

print("Historical features created successfully!")

# Check the output
result = con.execute(f"""
SELECT COUNT(*)
FROM read_parquet('{output_file}')
""").fetchone()

print("Total prepared records:", result[0])

print("\nFirst 10 prepared records:")

sample = con.execute(f"""
SELECT
    cusip_id,
    trd_exctn_dt,
    previous_trade_date,
    previous_price,
    days_since_previous_trade,
    pr
FROM read_parquet('{output_file}')
LIMIT 10
""").df()

print(sample)

# Check the new feature statistics
print("\nDays Since Previous Trade Statistics:")

stats = con.execute(f"""
SELECT
    MIN(days_since_previous_trade) AS minimum_days,
    AVG(days_since_previous_trade) AS average_days,
    MEDIAN(days_since_previous_trade) AS median_days,
    MAX(days_since_previous_trade) AS maximum_days
FROM read_parquet('{output_file}')
""").df()

print(stats)

con.close()

print("\nSaved to:", output_file)

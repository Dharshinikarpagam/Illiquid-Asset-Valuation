
import duckdb

# Connect to DuckDB
con = duckdb.connect()

# Read the training dataset and calculate liquidity for each bond
query = """
SELECT
    cusip_id,
    COUNT(DISTINCT trd_exctn_dt) AS trading_days,

    DATE_DIFF(
        'day',
        MIN(trd_exctn_dt),
        MAX(trd_exctn_dt)
    ) + 1 AS observed_span_days,

    COUNT(DISTINCT trd_exctn_dt) * 1.0 /
    (
        DATE_DIFF(
            'day',
            MIN(trd_exctn_dt),
            MAX(trd_exctn_dt)
        ) + 1
    ) AS trading_frequency

FROM 'data/processed/train.parquet'

GROUP BY cusip_id
"""

liquidity_df = con.execute(query).df()

# Assign liquidity groups
def classify_liquidity(row):

    if row["trading_days"] < 5 or row["trading_frequency"] < 0.05:
        return "Illiquid"

    elif row["trading_frequency"] < 0.20:
        return "Moderately Liquid"

    else:
        return "Liquid"


liquidity_df["liquidity_group"] = liquidity_df.apply(
    classify_liquidity,
    axis=1
)

# Display the number of bonds in each group
print("\nLiquidity Classification Results")
print("--------------------------------")

print(
    liquidity_df.groupby("liquidity_group").agg(
        number_of_bonds=("cusip_id", "count"),
        avg_trading_days=("trading_days", "mean"),
        avg_trading_frequency=("trading_frequency", "mean")
    )
)

# Save the result
liquidity_df.to_parquet(
    "data/processed/liquidity_groups.parquet",
    index=False
)

print("\nLiquidity groups saved successfully!")

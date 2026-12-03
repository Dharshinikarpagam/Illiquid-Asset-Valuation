import pandas as pd

file_path = "data/raw/daily_panel_2026_2017_2025.parquet"

columns = [
    "cusip_id",
    "trd_exctn_dt",
    "pr",
    "bond_age",
    "bond_maturity",
    "bond_amt_outstanding",
    "ff12num",
    "trade_count",
    "qvolume",
    "dvolume"
]

df = pd.read_parquet(
    file_path,
    columns=columns
)

print("Dataset shape:", df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nDate range:")
print(df["trd_exctn_dt"].min())
print(df["trd_exctn_dt"].max())

print("\nSample records:")
print(df.head(10))
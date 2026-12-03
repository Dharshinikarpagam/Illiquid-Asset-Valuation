
import os
import json
import joblib
import duckdb
import pandas as pd
import numpy as np

from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Dataset paths
train_file = "data/processed/train.parquet"
calibration_file = "data/processed/calibration.parquet"
test_file = "data/processed/test.parquet"
liquidity_file = "data/processed/liquidity_groups.parquet"

# Model output folder
os.makedirs("models", exist_ok=True)

# Prediction features
features = [
    "previous_price",
    "previous_trade_count",
    "previous_qvolume",
    "previous_dvolume",
    "bond_age",
    "bond_maturity",
    "bond_amt_outstanding",
    "ff12num",
    "days_since_previous_trade"
]

target = "pr"
confidence_level = 0.95
minimum_calibration_records = 100

# Connect to DuckDB
con = duckdb.connect()
con.execute("SET memory_limit = '2GB'")
con.execute("SET temp_directory = 'data/processed/duckdb_temp'")

print("Loading training sample...")

train_df = con.execute(f"""
    SELECT {', '.join(features + [target])}
    FROM read_parquet('{train_file}')
    USING SAMPLE 300000 ROWS (reservoir, 42)
""").df()

print("Training records:", len(train_df))

print("\nLoading calibration sample...")

calibration_df = con.execute(f"""
    SELECT cusip_id, {', '.join(features + [target])}
    FROM read_parquet('{calibration_file}')
    USING SAMPLE 100000 ROWS (reservoir, 42)
""").df()

print("Calibration records:", len(calibration_df))

print("\nLoading testing sample...")

test_df = con.execute(f"""
    SELECT cusip_id, {', '.join(features + [target])}
    FROM read_parquet('{test_file}')
    USING SAMPLE 100000 ROWS (reservoir, 42)
""").df()

print("Testing records:", len(test_df))

print("\nLoading liquidity classifications...")

liquidity_df = con.execute(f"""
    SELECT cusip_id, liquidity_group
    FROM read_parquet('{liquidity_file}')
""").df()

con.close()

# Attach historical liquidity classifications
calibration_df = calibration_df.merge(
    liquidity_df,
    on="cusip_id",
    how="left",
    validate="many_to_one"
)

test_df = test_df.merge(
    liquidity_df,
    on="cusip_id",
    how="left",
    validate="many_to_one"
)

calibration_df["liquidity_group"] = (
    calibration_df["liquidity_group"]
    .fillna("No Training Classification")
)

test_df["liquidity_group"] = (
    test_df["liquidity_group"]
    .fillna("No Training Classification")
)

# Prepare training data
X_train = train_df[features]
y_train = train_df[target]

X_calibration = calibration_df[features]
y_calibration = calibration_df[target]

X_test = test_df[features]
y_test = test_df[target]

# Train model
print("\nTraining the model...")

model = HistGradientBoostingRegressor(
    max_iter=100,
    max_leaf_nodes=31,
    learning_rate=0.1,
    random_state=42
)

model.fit(X_train, y_train)

print("Model training completed!")

# Save trained model
joblib.dump(
    model,
    "models/valuation_model.joblib"
)

print("Trained model saved successfully!")

# Calculate calibration errors
print("\nCalculating calibration errors...")

calibration_predictions = model.predict(X_calibration)

calibration_df["calibration_error"] = np.abs(
    y_calibration.to_numpy() - calibration_predictions
)

# Calculate conformal threshold
def conformal_threshold(errors, confidence):
    errors = np.sort(np.asarray(errors))
    n = len(errors)

    if n == 0:
        return np.nan

    rank = int(np.ceil((n + 1) * confidence))

    if rank > n:
        return np.inf

    return float(errors[rank - 1])


global_threshold = conformal_threshold(
    calibration_df["calibration_error"],
    confidence_level
)

# Calculate liquidity-wise thresholds
thresholds = {}

print("\nLIQUIDITY-WISE CALIBRATION THRESHOLDS")
print("-------------------------------------")

for group, group_data in calibration_df.groupby("liquidity_group"):

    errors = group_data["calibration_error"].to_numpy()

    if len(errors) >= minimum_calibration_records:
        threshold = conformal_threshold(
            errors,
            confidence_level
        )
        method = "Group calibration"
    else:
        threshold = global_threshold
        method = "Global fallback"

    thresholds[group] = threshold

    print(
        f"{group}: "
        f"Records = {len(errors)}, "
        f"Threshold = {threshold:.4f}, "
        f"Method = {method}"
    )

# Save calibration configuration
model_config = {
    "features": features,
    "target": target,
    "confidence_level": confidence_level,
    "global_threshold": float(global_threshold),
    "liquidity_thresholds": {
        group: float(threshold)
        for group, threshold in thresholds.items()
    }
}

with open("models/calibration_thresholds.json", "w") as file:
    json.dump(model_config, file, indent=4)

print("\nCalibration thresholds saved successfully!")

# Predict test prices
print("\nGenerating testing predictions...")

predictions = model.predict(X_test)

test_df["predicted_price"] = predictions

# Assign appropriate calibration threshold
test_df["calibration_threshold"] = (
    test_df["liquidity_group"]
    .map(thresholds)
    .fillna(global_threshold)
)

# Generate prediction intervals
test_df["lower_bound"] = (
    test_df["predicted_price"] -
    test_df["calibration_threshold"]
)

test_df["upper_bound"] = (
    test_df["predicted_price"] +
    test_df["calibration_threshold"]
)

# Check interval coverage
test_df["interval_covered"] = (
    (test_df[target] >= test_df["lower_bound"]) &
    (test_df[target] <= test_df["upper_bound"])
)

test_df["absolute_error"] = np.abs(
    test_df[target] - test_df["predicted_price"]
)

test_df["interval_width"] = (
    test_df["upper_bound"] - test_df["lower_bound"]
)

# Overall metrics
actual = test_df[target].to_numpy()
predicted = test_df["predicted_price"].to_numpy()

print("\nOVERALL MODEL PERFORMANCE")
print("-------------------------")
print("MAE:", round(mean_absolute_error(actual, predicted), 4))
print(
    "RMSE:",
    round(np.sqrt(mean_squared_error(actual, predicted)), 4)
)
print("R2:", round(r2_score(actual, predicted), 4))
print(
    "Interval coverage:",
    round(test_df["interval_covered"].mean() * 100, 2),
    "%"
)
print(
    "Average interval width:",
    round(test_df["interval_width"].mean(), 4)
)

# Liquidity-wise evaluation
print("\nLIQUIDITY-WISE CONFORMAL EVALUATION")
print("-----------------------------------")

group_results = test_df.groupby(
    "liquidity_group"
).agg(
    number_of_predictions=(target, "count"),
    MAE=("absolute_error", "mean"),
    RMSE=("absolute_error", lambda x: np.sqrt(np.mean(x ** 2))),
    interval_coverage=("interval_covered", "mean"),
    average_interval_width=("interval_width", "mean"),
    calibration_threshold=("calibration_threshold", "first")
).reset_index()

group_results["interval_coverage"] *= 100

print(group_results.to_string(index=False))

# Save individual predictions
results = test_df[[
    "cusip_id",
    "liquidity_group",
    target,
    "predicted_price",
    "calibration_threshold",
    "lower_bound",
    "upper_bound",
    "interval_covered"
]].rename(columns={target: "actual_price"})

results.to_csv(
    "data/processed/conformal_predictions.csv",
    index=False
)

group_results.to_csv(
    "data/processed/liquidity_interval_evaluation.csv",
    index=False
)

print("\nAll results saved successfully!")
print("Model: models/valuation_model.joblib")
print("Calibration: models/calibration_thresholds.json")

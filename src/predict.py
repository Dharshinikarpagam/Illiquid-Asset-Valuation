
import json
import joblib
import numpy as np
import pandas as pd
from pathlib import Path


# Get the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]


# Load the trained model
MODEL_PATH = PROJECT_ROOT / "models" / "valuation_model.joblib"
model = joblib.load(MODEL_PATH)


# Load calibration settings
CONFIG_PATH = PROJECT_ROOT / "models" / "calibration_thresholds.json"

with open(CONFIG_PATH, "r") as file:
    config = json.load(file)


# Extract model configuration
FEATURES = config["features"]
CONFIDENCE_LEVEL = config["confidence_level"]
THRESHOLDS = config["liquidity_thresholds"]


def predict_bond(bond_data, liquidity_group="No Training Classification"):

    # Check for missing features
    missing_features = [
        feature for feature in FEATURES
        if feature not in bond_data
    ]

    if missing_features:
        raise ValueError(f"Missing features: {missing_features}")

    # Arrange features in the correct order
    input_data = pd.DataFrame(
        [[bond_data[feature] for feature in FEATURES]],
        columns=FEATURES
    )

    # Validate input values
    if not np.isfinite(input_data.to_numpy(dtype=float)).all():
        raise ValueError("Feature values must be finite numbers.")

    # Select the calibration threshold
    if liquidity_group not in THRESHOLDS:
        liquidity_group = "No Training Classification"

    threshold = THRESHOLDS[liquidity_group]

    # Predict bond price
    predicted_price = float(model.predict(input_data)[0])

    # Calculate prediction interval
    lower_bound = predicted_price - threshold
    upper_bound = predicted_price + threshold

    return {
        "predicted_price": predicted_price,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "uncertainty_width": upper_bound - lower_bound,
        "confidence_level": CONFIDENCE_LEVEL,
        "liquidity_group": liquidity_group
    }


# Test the prediction module
if __name__ == "__main__":

    sample_bond = {
        "previous_price": 100.5,
        "previous_trade_count": 5,
        "previous_qvolume": 10000,
        "previous_dvolume": 1000000,
        "bond_age": 3.5,
        "bond_maturity": 7.0,
        "bond_amt_outstanding": 500000000,
        "ff12num": 3,
        "days_since_previous_trade": 2
    }

    result = predict_bond(
        sample_bond,
        liquidity_group="Illiquid"
    )

    print("\nBond Valuation Result")
    print("---------------------")

    for key, value in result.items():
        print(f"{key}: {value}")

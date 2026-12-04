
import json
import os
import time
import urllib.request
import urllib.error

API_URL = os.getenv(
    "API_URL",
    "http://localhost:8000"
)

sample_bond = {
    "previous_price": 100.5,
    "previous_trade_count": 5,
    "previous_qvolume": 10000,
    "previous_dvolume": 1000000,
    "bond_age": 3.5,
    "bond_maturity": 7.0,
    "bond_amt_outstanding": 500000000,
    "ff12num": 3,
    "days_since_previous_trade": 2,
    "liquidity_group": "Illiquid"
}


def run_sample_prediction():
    print("Running sample bond valuation...")

    request_data = json.dumps(sample_bond).encode("utf-8")

    request = urllib.request.Request(
        f"{API_URL}/predict",
        data=request_data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))

    print("\nSample Prediction Result")
    print("------------------------")

    for key, value in result.items():
        print(f"{key}: {value}")

    assert result["lower_bound"] <= result["predicted_price"]
    assert result["predicted_price"] <= result["upper_bound"]
    assert result["uncertainty_width"] >= 0

    print("\nSample evaluation completed successfully!")


if __name__ == "__main__":
    run_sample_prediction()

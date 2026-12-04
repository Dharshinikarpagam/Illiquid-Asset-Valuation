
from fastapi.testclient import TestClient
import json

from src.main import app

client = TestClient(app)


def get_valid_request():
    return {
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


def test_valid_prediction_request():
    response = client.post("/predict", json=get_valid_request())

    assert response.status_code == 200

    result = response.json()

    assert "predicted_price" in result
    assert "lower_bound" in result
    assert "upper_bound" in result
    assert "uncertainty_width" in result
    assert "confidence_level" in result
    assert "liquidity_group" in result


def test_missing_required_field():
    data = get_valid_request()
    del data["previous_price"]

    response = client.post("/predict", json=data)

    assert response.status_code == 422


def test_negative_bond_price():
    data = get_valid_request()
    data["previous_price"] = -100

    response = client.post("/predict", json=data)

    assert response.status_code == 422


def test_zero_bond_price():
    data = get_valid_request()
    data["previous_price"] = 0

    response = client.post("/predict", json=data)

    assert response.status_code == 422


def test_invalid_liquidity_group():
    data = get_valid_request()
    data["liquidity_group"] = "Unknown"

    response = client.post("/predict", json=data)

    assert response.status_code == 422


def test_nan_input_rejected():
    data = get_valid_request()
    data["previous_price"] = float("nan")

    response = client.post(
        "/predict",
        content=json.dumps(data, allow_nan=True),
        headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422


def test_negative_days_since_trade():
    data = get_valid_request()
    data["days_since_previous_trade"] = -1

    response = client.post("/predict", json=data)

    assert response.status_code == 422


def test_prediction_interval_is_valid():
    response = client.post("/predict", json=get_valid_request())

    assert response.status_code == 200

    result = response.json()

    assert result["lower_bound"] < result["upper_bound"]
    assert result["uncertainty_width"] > 0

import math
import pytest

from src.predict import (
    predict_bond,
    FEATURES,
    THRESHOLDS,
    CONFIDENCE_LEVEL,
)


def get_valid_bond_input():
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
    }


def test_valid_prediction():
    result = predict_bond(get_valid_bond_input(), "Illiquid")

    assert math.isfinite(result["predicted_price"])
    assert result["lower_bound"] < result["upper_bound"]
    assert result["uncertainty_width"] >= 0
    assert result["confidence_level"] == CONFIDENCE_LEVEL


@pytest.mark.parametrize("group", list(THRESHOLDS.keys()))
def test_all_liquidity_groups_use_correct_threshold(group):
    result = predict_bond(get_valid_bond_input(), group)

    expected_threshold = THRESHOLDS[group]

    assert result["liquidity_group"] == group
    assert result["upper_bound"] - result["predicted_price"] == pytest.approx(expected_threshold)
    assert result["predicted_price"] - result["lower_bound"] == pytest.approx(expected_threshold)


def test_unknown_liquidity_group_uses_fallback():
    result = predict_bond(get_valid_bond_input(), "Unknown")

    assert result["liquidity_group"] == "No Training Classification"
    assert result["uncertainty_width"] == pytest.approx(
        2 * THRESHOLDS["No Training Classification"]
    )


def test_missing_feature_is_rejected():
    data = get_valid_bond_input()
    data.pop(FEATURES[0])

    with pytest.raises(ValueError, match="Missing features"):
        predict_bond(data)


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_feature_is_rejected(bad_value):
    data = get_valid_bond_input()
    data[FEATURES[0]] = bad_value

    with pytest.raises(ValueError, match="finite"):
        predict_bond(data)


def test_repeated_predictions_are_consistent():
    data = get_valid_bond_input()

    first = predict_bond(data, "Liquid")
    second = predict_bond(data, "Liquid")

    assert first == second


def test_prediction_interval_is_symmetric():
    result = predict_bond(get_valid_bond_input(), "Illiquid")

    lower_distance = result["predicted_price"] - result["lower_bound"]
    upper_distance = result["upper_bound"] - result["predicted_price"]

    assert lower_distance == pytest.approx(upper_distance)

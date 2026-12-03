
from pydantic import ValidationError
from src.main import BondInput
import math


def create_prediction_interval(predicted_price, threshold):
    if not math.isfinite(predicted_price):
        raise ValueError("Predicted price must be finite")

    if not math.isfinite(threshold) or threshold < 0:
        raise ValueError("Threshold must be finite and non-negative")

    return (
        predicted_price - threshold,
        predicted_price + threshold
    )


def test_valid_prediction_interval():
    lower, upper = create_prediction_interval(100, 5)
    assert lower == 95
    assert upper == 105


def test_lower_bound_is_less_than_upper_bound():
    lower, upper = create_prediction_interval(100, 5)
    assert lower < upper


def test_interval_width_is_non_negative():
    lower, upper = create_prediction_interval(100, 5)
    assert upper - lower >= 0


def test_zero_uncertainty():
    lower, upper = create_prediction_interval(100, 0)
    assert lower == upper == 100


def test_negative_threshold_is_rejected():
    try:
        create_prediction_interval(100, -5)
    except ValueError:
        return
    assert False, "Negative threshold should be rejected"


def test_infinite_prediction_is_rejected():
    try:
        create_prediction_interval(float("inf"), 5)
    except ValueError:
        return
    assert False, "Infinite prediction should be rejected"


def test_nan_threshold_is_rejected():
    try:
        create_prediction_interval(100, float("nan"))
    except ValueError:
        return
    assert False, "NaN threshold should be rejected"

def get_valid_bond_input():
    return {
        "previous_price": 100.5,
        "previous_trade_count": 5,
        "previous_qvolume": 10000,
        "previous_dvolume": 1005000,
        "bond_age": 4,
        "bond_maturity": 6,
        "bond_amt_outstanding": 500000000,
        "ff12num": 1,
        "days_since_previous_trade": 3,
        "liquidity_group": "Liquid"
    }


def test_valid_bond_input():
    bond = BondInput(**get_valid_bond_input())
    assert bond.previous_price == 100.5


def test_negative_bond_price_rejected():
    data = get_valid_bond_input()
    data["previous_price"] = -100

    try:
        BondInput(**data)
    except ValidationError:
        return

    assert False, "Negative bond price should be rejected"


def test_negative_days_since_trade_rejected():
    data = get_valid_bond_input()
    data["days_since_previous_trade"] = -5

    try:
        BondInput(**data)
    except ValidationError:
        return

    assert False, "Negative trading days should be rejected"


def test_negative_bond_age_rejected():
    data = get_valid_bond_input()
    data["bond_age"] = -2

    try:
        BondInput(**data)
    except ValidationError:
        return

    assert False, "Negative bond age should be rejected"


def test_negative_trade_count_rejected():
    data = get_valid_bond_input()
    data["previous_trade_count"] = -1

    try:
        BondInput(**data)
    except ValidationError:
        return

    assert False, "Negative trade count should be rejected"


def test_invalid_liquidity_group_rejected():
    data = get_valid_bond_input()
    data["liquidity_group"] = "Unknown"

    try:
        BondInput(**data)
    except ValidationError:
        return

    assert False, "Invalid liquidity group should be rejected"

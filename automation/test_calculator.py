from decimal import Decimal

import pytest

from calculator import calculate_credit


@pytest.mark.parametrize(
    ("amount", "term_months", "expected_payment", "expected_fee"),
    [
        (10_000_000, 120, Decimal("143470.95"), Decimal("0.00")),
        (1_000_000, 12, Decimal("88848.79"), Decimal("0.00")),
        (100_000_000, 240, Decimal("1101086.13"), Decimal("1500000.00")),
        (50_000_000, 60, Decimal("1112222.38"), Decimal("0.00")),
        (50_000_001, 60, Decimal("1112222.41"), Decimal("750000.02")),
    ],
)
def test_calculate_credit_returns_payment_and_fee(
    amount, term_months, expected_payment, expected_fee
):
    result = calculate_credit(amount, term_months)

    assert result["monthly_payment"] == expected_payment
    assert result["additional_fee"] == expected_fee
    assert result["total_cost"] == expected_payment * term_months + expected_fee


@pytest.mark.parametrize(
    ("amount", "term_months"),
    [
        (999_999, 12),
        (100_000_001, 12),
        (1_000_000, 0),
        (1_000_000, -1),
        ("abc", 12),
        (float("nan"), 12),
        (True, 12),
        (1_000_000, 1.5),
    ],
)
def test_calculate_credit_rejects_invalid_input(amount, term_months):
    with pytest.raises(ValueError):
        calculate_credit(amount, term_months)


def test_recalculation_below_fee_threshold_resets_additional_fee():
    first_result = calculate_credit(60_000_000, 60)
    second_result = calculate_credit(40_000_000, 60)

    assert first_result["additional_fee"] == Decimal("900000.00")
    assert second_result["additional_fee"] == Decimal("0.00")

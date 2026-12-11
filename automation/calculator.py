"""Бизнес-логика кредитного калькулятора."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

MIN_AMOUNT = Decimal("1000000")
MAX_AMOUNT = Decimal("100000000")
FEE_THRESHOLD = Decimal("50000000")
ADDITIONAL_FEE_RATE = Decimal("0.015")
DEFAULT_ANNUAL_RATE = Decimal("12")
CENT = Decimal("0.01")


def _to_decimal(value, field_name):
    if isinstance(value, bool):
        raise ValueError(f"{field_name} должен быть числом")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{field_name} должен быть числом") from None
    if not result.is_finite():
        raise ValueError(f"{field_name} должен быть конечным числом")
    return result


def calculate_credit(amount, term_months, annual_rate=DEFAULT_ANNUAL_RATE):
    """Вернуть платёж, комиссию и общую стоимость кредита."""
    principal = _to_decimal(amount, "Сумма кредита")
    if not MIN_AMOUNT <= principal <= MAX_AMOUNT:
        raise ValueError("Сумма кредита должна быть от 1 000 000 до 100 000 000")

    if isinstance(term_months, bool) or not isinstance(term_months, int):
        raise ValueError("Срок должен быть положительным целым числом месяцев")
    if term_months <= 0:
        raise ValueError("Срок должен быть положительным целым числом месяцев")

    rate = _to_decimal(annual_rate, "Годовая ставка")
    if rate < 0:
        raise ValueError("Годовая ставка не может быть отрицательной")

    monthly_rate = rate / Decimal("1200")
    if monthly_rate == 0:
        payment = principal / term_months
    else:
        factor = (Decimal("1") + monthly_rate) ** term_months
        payment = principal * monthly_rate * factor / (factor - Decimal("1"))
    payment = payment.quantize(CENT, rounding=ROUND_HALF_UP)

    fee = (
        (principal * ADDITIONAL_FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
        if principal > FEE_THRESHOLD
        else Decimal("0.00")
    )
    return {
        "monthly_payment": payment,
        "additional_fee": fee,
        "total_cost": payment * term_months + fee,
    }

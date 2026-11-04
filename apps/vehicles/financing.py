"""ES: Cálculo financiero orientativo con aritmética Decimal.

EN: Informational financing calculation using Decimal arithmetic.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext


MONEY = Decimal("0.01")


@dataclass(frozen=True)
class FinancingEstimate:
    vehicle_price: Decimal
    down_payment: Decimal
    financed_amount: Decimal
    annual_rate: Decimal
    term_months: int
    monthly_payment: Decimal
    estimated_interest: Decimal
    estimated_total: Decimal


def estimate_financing(*, vehicle_price: Decimal, down_payment: Decimal, annual_rate: Decimal, term_months: int) -> FinancingEstimate:
    """ES: Aplica amortización francesa y redondea importes al centavo.

    EN: Applies French amortization and rounds monetary values to cents.
    """

    price = Decimal(vehicle_price)
    entry = Decimal(down_payment)
    rate = Decimal(annual_rate)
    months = int(term_months)
    if price <= 0 or entry < 0 or entry > price or rate < 0 or months <= 0:
        raise ValueError("Hipótesis financieras inválidas.")
    financed = (price - entry).quantize(MONEY, rounding=ROUND_HALF_UP)
    with localcontext() as context:
        context.prec = 32
        monthly_rate = rate / Decimal("100") / Decimal("12")
        if financed == 0:
            raw_payment = Decimal("0")
        elif monthly_rate == 0:
            raw_payment = financed / months
        else:
            factor = (Decimal("1") + monthly_rate) ** months
            raw_payment = financed * monthly_rate * factor / (factor - Decimal("1"))
    payment = raw_payment.quantize(MONEY, rounding=ROUND_HALF_UP)
    installments_total = (payment * months).quantize(MONEY, rounding=ROUND_HALF_UP)
    interest = max(installments_total - financed, Decimal("0.00")).quantize(MONEY, rounding=ROUND_HALF_UP)
    total = (entry + installments_total).quantize(MONEY, rounding=ROUND_HALF_UP)
    return FinancingEstimate(
        vehicle_price=price.quantize(MONEY, rounding=ROUND_HALF_UP),
        down_payment=entry.quantize(MONEY, rounding=ROUND_HALF_UP),
        financed_amount=financed,
        annual_rate=rate.quantize(MONEY, rounding=ROUND_HALF_UP),
        term_months=months,
        monthly_payment=payment,
        estimated_interest=interest,
        estimated_total=total,
    )

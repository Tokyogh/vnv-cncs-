"""ES: Contrato cerrado por defecto para futuras referencias de mercado.

EN: Disabled-by-default contract for future market references.
"""

from __future__ import annotations

from dataclasses import dataclass

from django.conf import settings


@dataclass(frozen=True)
class MarketPriceResult:
    available: bool
    provider: str
    amount: str = ""
    currency: str = ""
    observed_at: str = ""
    error_code: str = "provider_disabled"


def fetch_market_price(*, vehicle) -> MarketPriceResult:
    """ES: No realiza scraping ni red sin adaptador homologado.

    EN: Performs no scraping or network access without an approved adapter.
    """

    provider = settings.VINOVA_MARKET_PRICE_PROVIDER
    if provider == "disabled":
        return MarketPriceResult(available=False, provider="disabled")
    return MarketPriceResult(available=False, provider=provider, error_code="provider_not_implemented")

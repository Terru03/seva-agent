"""Payment Gateway adapter (government fee payments)."""

from __future__ import annotations

from typing import Any, Mapping, Optional, Protocol

from .base import LiveClient

SLUG = "payment-gateway"


class PaymentsAdapter(Protocol):
    def initiate(
        self, amount_lkr: float, reference: str, description: str
    ) -> dict[str, Any]:
        """Start one fee payment and return its identifier and status."""
        ...

    def status(self, payment_id: str) -> dict[str, Any]:
        """Return the current status of one payment."""
        ...


class LivePayments:
    def __init__(self, env: Optional[Mapping[str, str]] = None) -> None:
        self._client = LiveClient(SLUG, env=env)

    def initiate(
        self, amount_lkr: float, reference: str, description: str
    ) -> dict[str, Any]:
        return self._client.post(
            "payments",
            {
                "amount": amount_lkr,
                "currency": "LKR",
                "reference": reference,
                "description": description,
            },
        )

    def status(self, payment_id: str) -> dict[str, Any]:
        return self._client.get(f"payments/{payment_id}")

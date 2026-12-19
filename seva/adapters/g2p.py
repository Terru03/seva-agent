"""Government-to-Person (G2P) Payment adapter."""

from __future__ import annotations

from typing import Any, Mapping, Optional, Protocol

from .base import LiveClient

SLUG = "g2p"


class G2pAdapter(Protocol):
    def check_eligibility(
        self, subject: str, programme: str = "aswesuma"
    ) -> dict[str, Any]:
        """Check whether a citizen is eligible for a benefit programme."""
        ...

    def beneficiary_status(self, subject: str) -> dict[str, Any]:
        """Return current beneficiary and disbursement status."""
        ...


class LiveG2p:
    def __init__(self, env: Optional[Mapping[str, str]] = None) -> None:
        self._client = LiveClient(SLUG, env=env)

    def check_eligibility(
        self, subject: str, programme: str = "aswesuma"
    ) -> dict[str, Any]:
        return self._client.post(
            "eligibility", {"subject": subject, "programme": programme}
        )

    def beneficiary_status(self, subject: str) -> dict[str, Any]:
        return self._client.get(f"beneficiaries/{subject}")

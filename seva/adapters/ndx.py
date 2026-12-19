"""National Data Exchange (NDX) adapter.

NDX moves records between institutions only with citizen consent, so the
interface is consent first, share second.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Protocol

from .base import LiveClient

SLUG = "national-data-exchange"


class NdxAdapter(Protocol):
    def request_consent(
        self, subject: str, data_category: str, purpose: str
    ) -> dict[str, Any]:
        """Ask the citizen to consent to one data-sharing purpose."""
        ...

    def share(self, consent_id: str, data_category: str) -> dict[str, Any]:
        """Share one data category under an existing consent."""
        ...


class LiveNdx:
    def __init__(self, env: Optional[Mapping[str, str]] = None) -> None:
        self._client = LiveClient(SLUG, env=env)

    def request_consent(
        self, subject: str, data_category: str, purpose: str
    ) -> dict[str, Any]:
        return self._client.post(
            "consent",
            {
                "subject": subject,
                "data_category": data_category,
                "purpose": purpose,
            },
        )

    def share(self, consent_id: str, data_category: str) -> dict[str, Any]:
        return self._client.post(
            "share",
            {"consent_id": consent_id, "data_category": data_category},
        )

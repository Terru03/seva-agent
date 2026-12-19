"""Sri Lanka Unique Digital Identity (SLUDI) adapter.

SLUDI is a login and identity service (OIDC/eSignet style), not a plain
NIC lookup. The documented base URL is
https://api.devportal.gov.lk/sri-lanka-unique-digital-identity/v1.0.0/
Live gateway testing on 2026-12-19 found the sandbox upstream is not
configured yet, so live paths remain provisional.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Protocol

from .base import LiveClient

SLUG = "sri-lanka-unique-digital-identity"


class SludiAdapter(Protocol):
    def login(self, citizen_id: str) -> dict[str, Any]:
        """Start or confirm a citizen login, returning identity claims."""
        ...

    def userinfo(self, subject: str) -> dict[str, Any]:
        """Return profile claims for an authenticated subject."""
        ...


class LiveSludi:
    def __init__(self, env: Optional[Mapping[str, str]] = None) -> None:
        self._client = LiveClient(SLUG, env=env)

    def login(self, citizen_id: str) -> dict[str, Any]:
        return self._client.post("authenticate", {"citizen_id": citizen_id})

    def userinfo(self, subject: str) -> dict[str, Any]:
        return self._client.get(f"userinfo/{subject}")

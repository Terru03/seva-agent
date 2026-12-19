"""Credential Verification adapter (verifiable credentials)."""

from __future__ import annotations

from typing import Any, Mapping, Optional, Protocol

from .base import LiveClient

SLUG = "credential-verification-api"


class CredentialsAdapter(Protocol):
    def verify(
        self, credential_id: str, credential_type: str = "exam-certificate"
    ) -> dict[str, Any]:
        """Verify one verifiable credential and return the result."""
        ...


class LiveCredentials:
    def __init__(self, env: Optional[Mapping[str, str]] = None) -> None:
        self._client = LiveClient(SLUG, env=env)

    def verify(
        self, credential_id: str, credential_type: str = "exam-certificate"
    ) -> dict[str, Any]:
        # POST /verify is the documented endpoint for this API.
        return self._client.post(
            "verify",
            {"credential_id": credential_id, "credential_type": credential_type},
        )

"""DIS Sandbox SMS adapter.

Sandbox SMS only reaches whitelisted Sri Lankan numbers (up to 10).
The documented endpoint costs 10 sandbox points per call.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Protocol

from .base import LiveClient

# Documented base URL slug from the portal catalogue.
SLUG = "dis-sandbox-sms-api"


class SmsAdapter(Protocol):
    def send(self, to: str, message: str) -> dict[str, Any]:
        """Send one SMS and return the delivery record."""
        ...


class LiveSms:
    def __init__(self, env: Optional[Mapping[str, str]] = None) -> None:
        self._client = LiveClient(SLUG, env=env)

    def send(self, to: str, message: str) -> dict[str, Any]:
        return self._client.post("send", {"to": to, "message": message})

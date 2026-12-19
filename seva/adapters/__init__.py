"""Adapters for the 6 live Digital Economy Sandbox APIs.

Mock adapters are the default. Live adapters are opt-in only and need
DIS_CLIENT_ID and DIS_API_KEY in the environment.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional

from .base import GatewayError, LiveClient, MissingCredentialsError
from .credentials import LiveCredentials
from .g2p import LiveG2p
from .mock import mock_adapters
from .ndx import LiveNdx
from .payments import LivePayments
from .sludi import LiveSludi
from .sms import LiveSms

__all__ = [
    "Adapters",
    "GatewayError",
    "LiveClient",
    "MissingCredentialsError",
    "make_adapters",
]


@dataclass
class Adapters:
    sludi: Any
    credentials: Any
    ndx: Any
    g2p: Any
    payments: Any
    sms: Any
    live: bool = False


def make_adapters(
    live: bool = False, env: Optional[Mapping[str, str]] = None
) -> Adapters:
    """Build the adapter bundle. Mocks unless live=True is explicit."""
    if not live:
        return Adapters(live=False, **mock_adapters())
    return Adapters(
        sludi=LiveSludi(env=env),
        credentials=LiveCredentials(env=env),
        ndx=LiveNdx(env=env),
        g2p=LiveG2p(env=env),
        payments=LivePayments(env=env),
        sms=LiveSms(env=env),
        live=True,
    )

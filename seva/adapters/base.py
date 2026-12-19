"""Shared plumbing for Digital Economy Sandbox gateway clients.

Live calls are opt-in only. Nothing in this module touches the network
until a live adapter method is called, and live adapters can only be
built when DIS_CLIENT_ID and DIS_API_KEY are present in the environment.
Secret values are never printed, logged, or included in error messages.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Mapping, Optional

GATEWAY_BASE = "https://api.devportal.gov.lk"
API_VERSION = "v1.0.0"
CLIENT_ID_ENV = "DIS_CLIENT_ID"
API_KEY_ENV = "DIS_API_KEY"


class MissingCredentialsError(RuntimeError):
    """Raised when live mode is requested without gateway credentials."""

    def __init__(self, missing: list[str]) -> None:
        self.missing = list(missing)
        names = ", ".join(self.missing)
        super().__init__(
            "Live mode needs gateway credentials. Missing environment "
            f"variable(s): {names}. Register an application in the "
            "developer portal, then set them in your shell or secrets "
            "manager. Never commit them to a repo. Run without --live "
            "to use the offline mocks."
        )


class GatewayError(RuntimeError):
    """A sandbox gateway call failed.

    Carries the gateway error code when the response body provides one,
    for example DIS-GE-4032 when the caller IP is not whitelisted.
    """

    def __init__(
        self,
        message: str,
        *,
        status: Optional[int] = None,
        error_code: Optional[str] = None,
        error_desc: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.error_code = error_code
        self.error_desc = error_desc

    @classmethod
    def from_response(cls, status: int, body: bytes) -> "GatewayError":
        error_code = None
        message = f"Gateway request failed with HTTP {status}."
        error_desc = None
        try:
            payload = json.loads(body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            payload = None
        if isinstance(payload, dict):
            error_code = payload.get("error_code") or payload.get("errorCode")
            message = payload.get("message") or message
            error_desc = payload.get("error_desc") or payload.get("errorDesc")
        return cls(
            message, status=status, error_code=error_code, error_desc=error_desc
        )


def default_base_url(slug: str) -> str:
    """Gateway base URL for one API, following the portal pattern."""
    return f"{GATEWAY_BASE}/{slug}/{API_VERSION}"


class LiveClient:
    """Small urllib client for the sandbox gateway.

    The gateway documentation names the auth headers X-DIS-CLIENT-ID
    and X-DIS-API-KEY, while the per-API documentation names them
    X-Client-Id and X-Api-Key. Both pairs are sent until the portal
    settles on one. The base URL is configurable per API through an
    environment variable such as DIS_G2P_BASE_URL. Defaults are the
    documented catalogue base URLs.
    """

    def __init__(
        self,
        slug: str,
        *,
        env: Optional[Mapping[str, str]] = None,
        timeout: float = 15.0,
    ) -> None:
        environ = os.environ if env is None else env
        missing = [
            name for name in (CLIENT_ID_ENV, API_KEY_ENV) if not environ.get(name)
        ]
        if missing:
            raise MissingCredentialsError(missing)
        self._client_id = environ[CLIENT_ID_ENV]
        self._api_key = environ[API_KEY_ENV]
        override = environ.get(f"DIS_{slug.replace('-', '_').upper()}_BASE_URL")
        self.base_url = (override or default_base_url(slug)).rstrip("/")
        self.timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        payload: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        data = None
        headers = {
            "X-DIS-CLIENT-ID": self._client_id,
            "X-DIS-API-KEY": self._api_key,
            "X-Client-Id": self._client_id,
            "X-Api-Key": self._api_key,
            "Accept": "application/json",
        }
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(
            url, data=data, headers=headers, method=method.upper()
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:
            raise GatewayError.from_response(exc.code, exc.read()) from None
        except urllib.error.URLError as exc:
            raise GatewayError(f"Gateway unreachable: {exc.reason}") from None
        if not body:
            return {}
        try:
            parsed = json.loads(body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise GatewayError("Gateway returned a non-JSON response.") from None
        if isinstance(parsed, dict):
            return parsed
        return {"result": parsed}

    def get(self, path: str) -> dict[str, Any]:
        return self.request("GET", path)

    def post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self.request("POST", path, payload)

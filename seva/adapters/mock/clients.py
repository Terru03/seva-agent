"""Mock implementations of the 6 live Digital Economy Sandbox APIs.

Every response is deterministic and offline: no network, no randomness,
no wall clock. All people are fictional. The 555 phone number range is
reserved for fictional use, and identifiers are clearly mock values.
"""

from __future__ import annotations

import hashlib
from typing import Any

MOCK_CITIZEN_ID = "mock-citizen-001"
MOCK_CITIZEN_NAME = "Nimal Perera (fictional)"
MOCK_PHONE = "+94770000000"
MOCK_CREDENTIAL_ID = "mock-credential-exam-001"


def _stable_id(prefix: str, seed: str) -> str:
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:10]
    return f"{prefix}-{digest}"


class MockSludi:
    def login(self, citizen_id: str) -> dict[str, Any]:
        return {
            "subject": citizen_id or MOCK_CITIZEN_ID,
            "name": MOCK_CITIZEN_NAME,
            "verified": True,
            "auth_method": "sludi-oidc",
            "mock": True,
        }

    def userinfo(self, subject: str) -> dict[str, Any]:
        return {
            "subject": subject,
            "name": MOCK_CITIZEN_NAME,
            "phone": MOCK_PHONE,
            "district": "Colombo",
            "mock": True,
        }


class MockCredentials:
    def verify(
        self, credential_id: str, credential_type: str = "exam-certificate"
    ) -> dict[str, Any]:
        valid = credential_id == MOCK_CREDENTIAL_ID
        return {
            "credential_id": credential_id,
            "credential_type": credential_type,
            "valid": valid,
            "issuer": "Department of Examinations (mock)",
            "holder": MOCK_CITIZEN_NAME,
            "issued_on": "2025-06-15",
            "mock": True,
        }


class MockNdx:
    def request_consent(
        self, subject: str, data_category: str, purpose: str
    ) -> dict[str, Any]:
        return {
            "consent_id": _stable_id("mock-consent", f"{subject}:{data_category}"),
            "subject": subject,
            "data_category": data_category,
            "purpose": purpose,
            "status": "granted",
            "mock": True,
        }

    def share(self, consent_id: str, data_category: str) -> dict[str, Any]:
        return {
            "consent_id": consent_id,
            "data_category": data_category,
            "shared_with": "benefits-agency (mock)",
            "fields": ["household_size", "district"],
            "status": "shared",
            "mock": True,
        }


class MockG2p:
    def __init__(self, *, eligible: bool = True) -> None:
        self.eligible = eligible

    def check_eligibility(
        self, subject: str, programme: str = "aswesuma"
    ) -> dict[str, Any]:
        level = "below" if self.eligible else "above"
        return {
            "subject": subject,
            "programme": programme,
            "eligible": self.eligible,
            "monthly_amount_lkr": 15000 if self.eligible else 0,
            "reason": f"Household income {level} programme threshold (mock data).",
            "mock": True,
        }

    def beneficiary_status(self, subject: str) -> dict[str, Any]:
        return {
            "subject": subject,
            "enrolled": self.eligible,
            "last_disbursement_lkr": 15000 if self.eligible else 0,
            "next_disbursement": "2027-01-05" if self.eligible else None,
            "mock": True,
        }


class MockPayments:
    def initiate(
        self, amount_lkr: float, reference: str, description: str
    ) -> dict[str, Any]:
        return {
            "payment_id": _stable_id("mock-payment", reference),
            "amount_lkr": amount_lkr,
            "currency": "LKR",
            "reference": reference,
            "description": description,
            "status": "completed",
            "mock": True,
        }

    def status(self, payment_id: str) -> dict[str, Any]:
        return {"payment_id": payment_id, "status": "completed", "mock": True}


class MockSms:
    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []

    def send(self, to: str, message: str) -> dict[str, Any]:
        record = {
            "message_id": _stable_id("mock-sms", f"{to}:{message}"),
            "to": to,
            "message": message,
            "status": "delivered",
            "mock": True,
        }
        self.sent.append(record)
        return record


def mock_adapters() -> dict[str, Any]:
    """Return one mock adapter per live API, keyed by short name."""
    return {
        "sludi": MockSludi(),
        "credentials": MockCredentials(),
        "ndx": MockNdx(),
        "g2p": MockG2p(),
        "payments": MockPayments(),
        "sms": MockSms(),
    }

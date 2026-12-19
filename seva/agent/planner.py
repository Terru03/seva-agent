"""Step planner: chains verify, fetch, pay, and notify.

Two flows, built only on the 6 live sandbox APIs:

(a) Certificate: SLUDI login, Credential Verification, Payment Gateway
    fee, DIS SMS confirmation.
(b) Benefit: SLUDI login, NDX consent and data sharing, G2P eligibility,
    DIS SMS notification for eligible citizens.

The planner talks to adapters through their small interfaces, so the
same code runs on mocks today and on the live gateway once an API key
exists.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..adapters import Adapters
from ..adapters.mock.clients import (
    MOCK_CITIZEN_ID,
    MOCK_CREDENTIAL_ID,
    MOCK_PHONE,
)
from .intents import BENEFIT_FLOW, CERTIFICATE_FLOW, UNKNOWN, detect_intent

CERTIFICATE_FEE_LKR = 500


@dataclass
class Step:
    name: str
    api: str
    status: str
    detail: str


@dataclass
class FlowResult:
    flow: str
    language: str
    steps: list[Step] = field(default_factory=list)
    summary: str = ""
    data: dict[str, Any] = field(default_factory=dict)

    def render(self) -> str:
        lines = []
        for index, step in enumerate(self.steps, start=1):
            lines.append(
                f"Step {index}: {step.name} [{step.api}] - {step.status}"
            )
            lines.append(f"  {step.detail}")
        if self.summary:
            lines.append("")
            lines.append(self.summary)
        return "\n".join(lines)


_SUMMARIES = {
    CERTIFICATE_FLOW: {
        "en": "Done. Your certificate is verified, the fee is paid, and an SMS confirmation was sent.",
        "si": "Hari. Obe sahathikaya verify kala, gaasthuwa gewwa, SMS ekakuth ewwe.",
        "ta": "Mudinthathu. Ungal saanrithazh sari paarkkappattathu, kattanam seluthappattathu, SMS anumppappattathu.",
    },
    BENEFIT_FLOW: {
        "en": "Done. With your consent we shared the needed data, checked eligibility, and sent an SMS update.",
        "si": "Hari. Obe kamaththa ekka data share karala, adhaara labenawada balala, SMS ekakuth ewwe.",
        "ta": "Mudinthathu. Ungal sammathaththudan thagaval pagirnthu, uthavi thaguthi sari paarthu, SMS anumppappattathu.",
    },
    UNKNOWN: {
        "en": "I can help with two services today: certificate verification, or benefit eligibility. Please ask for one of those.",
        "si": "Mata dan udaw karanna puluwan sewa dekak thiyenawa: sahathika verify karanna, ho adhaara labenawada balanna. Ekak illanna.",
        "ta": "Ennal ippo irandu sevaihalil uthava mudiyum: saanrithazh sari paarkka, allathu uthavi thaguthi paarkka. Ondrai kelungal.",
    },
}


_NOT_ELIGIBLE = {
    "en": "You are not eligible for this benefit programme.",
    "si": "Obata me adhaara wedasatahanata sudusukam naha.",
    "ta": "Indha uthavi thittaththirku ungalukku thaguthi illai.",
}


class SevaAgent:
    def __init__(self, adapters: Adapters) -> None:
        self.adapters = adapters

    def ask(self, text: str) -> FlowResult:
        intent = detect_intent(text)
        if intent.flow == CERTIFICATE_FLOW:
            return self.certificate_flow(language=intent.language)
        if intent.flow == BENEFIT_FLOW:
            return self.benefit_flow(language=intent.language)
        return FlowResult(
            flow=UNKNOWN,
            language=intent.language,
            summary=_SUMMARIES[UNKNOWN][intent.language],
        )

    def certificate_flow(self, language: str = "en") -> FlowResult:
        a = self.adapters
        result = FlowResult(flow=CERTIFICATE_FLOW, language=language)

        identity = a.sludi.login(MOCK_CITIZEN_ID)
        result.steps.append(
            Step(
                "Verify identity",
                "SLUDI",
                "ok" if identity.get("verified") else "failed",
                f"Logged in as {identity.get('name')} via "
                f"{identity.get('auth_method')}.",
            )
        )

        credential = a.credentials.verify(MOCK_CREDENTIAL_ID)
        result.steps.append(
            Step(
                "Fetch and verify certificate",
                "Credential Verification",
                "ok" if credential.get("valid") else "failed",
                f"{credential.get('credential_type')} from "
                f"{credential.get('issuer')}, issued "
                f"{credential.get('issued_on')}, valid: "
                f"{credential.get('valid')}.",
            )
        )

        payment = a.payments.initiate(
            CERTIFICATE_FEE_LKR,
            reference=f"cert-fee-{MOCK_CREDENTIAL_ID}",
            description="Certificate verification fee",
        )
        result.steps.append(
            Step(
                "Pay fee",
                "Payment Gateway",
                payment.get("status", "unknown"),
                f"LKR {payment.get('amount_lkr')} paid, payment "
                f"{payment.get('payment_id')}.",
            )
        )

        sms = a.sms.send(
            MOCK_PHONE,
            "Seva Agent: your certificate is verified and the fee is paid. "
            f"Payment {payment.get('payment_id')}.",
        )
        result.steps.append(
            Step(
                "Notify by SMS",
                "DIS Sandbox SMS",
                sms.get("status", "unknown"),
                f"SMS {sms.get('message_id')} sent to {sms.get('to')}.",
            )
        )

        result.data = {
            "identity": identity,
            "credential": credential,
            "payment": payment,
            "sms": sms,
        }
        result.summary = _SUMMARIES[CERTIFICATE_FLOW][language]
        return result

    def benefit_flow(self, language: str = "en") -> FlowResult:
        a = self.adapters
        result = FlowResult(flow=BENEFIT_FLOW, language=language)

        identity = a.sludi.login(MOCK_CITIZEN_ID)
        subject = identity.get("subject", MOCK_CITIZEN_ID)
        result.steps.append(
            Step(
                "Verify identity",
                "SLUDI",
                "ok" if identity.get("verified") else "failed",
                f"Logged in as {identity.get('name')} via "
                f"{identity.get('auth_method')}.",
            )
        )

        consent = a.ndx.request_consent(
            subject, "household", "benefit eligibility check"
        )
        shared = a.ndx.share(consent.get("consent_id", ""), "household")
        result.steps.append(
            Step(
                "Share data with consent",
                "National Data Exchange",
                shared.get("status", "unknown"),
                f"Consent {consent.get('consent_id')} "
                f"{consent.get('status')}; shared "
                f"{', '.join(shared.get('fields', []))} with "
                f"{shared.get('shared_with')}.",
            )
        )

        eligibility = a.g2p.check_eligibility(subject, programme="aswesuma")
        result.data = {
            "identity": identity,
            "consent": consent,
            "shared": shared,
            "eligibility": eligibility,
        }
        eligible = eligibility.get("eligible")
        detail = f"{eligibility.get('programme')}: "
        if eligible:
            detail += f"LKR {eligibility.get('monthly_amount_lkr')} per month. "
        result.steps.append(
            Step(
                "Check benefit eligibility",
                "G2P Payment",
                "eligible" if eligible else "not eligible",
                f"{detail}{eligibility.get('reason') or ''}".rstrip(),
            )
        )
        if eligible is False:
            result.summary = _NOT_ELIGIBLE[language]
            return result

        sms = a.sms.send(
            MOCK_PHONE,
            "Seva Agent: your benefit eligibility check is complete. "
            f"Programme {eligibility.get('programme')}, eligible: "
            f"{eligibility.get('eligible')}.",
        )
        result.steps.append(
            Step(
                "Notify by SMS",
                "DIS Sandbox SMS",
                sms.get("status", "unknown"),
                f"SMS {sms.get('message_id')} sent to {sms.get('to')}.",
            )
        )

        result.data["sms"] = sms
        result.summary = _SUMMARIES[BENEFIT_FLOW][language]
        return result

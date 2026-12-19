"""Intent and language detection for citizen requests.

Rule based and offline on purpose: the prototype must run with no model
download and no network. Languages: English, Sinhala (script and
romanized Singlish), Tamil (script and romanized). Contributors can add
phrases here without any portal account.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

CERTIFICATE_FLOW = "certificate"
BENEFIT_FLOW = "benefit"
UNKNOWN = "unknown"

_CERTIFICATE_WORDS = (
    # English
    "certificate", "credential", "exam result", "verify my", "verification",
    # Romanized Sinhala (Singlish)
    "sahathika", "sahathikaya", "sahathike", "sahathikayak",
    # Sinhala script
    "සහතික",
    # Romanized Tamil
    "saanrithazh", "sanrithazh", "saanridhazh",
    # Tamil script
    "சான்றிதழ்",
)

_BENEFIT_WORDS = (
    # English
    "benefit", "subsidy", "welfare", "eligibility", "eligible", "aswesuma",
    # Romanized Sinhala (Singlish)
    "adhaara", "adhara", "sahana", "sahanaya", "labenawada", "labenawa",
    # Sinhala script
    "ආධාර", "සහන", "අස්වැසුම",
    # Romanized Tamil
    "uthavi", "udhavi", "nalanpuri", "salan",
    # Tamil script
    "உதவி", "நலன்புரி",
)

_SINGLISH_MARKERS = (
    "mata", "mage", "karanna", "puluwanda", "one", "ona", "kiyanna",
    "kohomada", "eka", "thiyenawa", "ganna", "balanna",
)

_TAMIL_ROMAN_MARKERS = (
    "enakku", "enaku", "venum", "seiyya", "eppadi", "irukka", "sollunga",
    "paakkanum", "pakkanum",
)


@dataclass
class Intent:
    flow: str
    language: str  # "en", "si", or "ta"
    text: str


def detect_language(text: str) -> str:
    if re.search(r"[\u0d80-\u0dff]", text):
        return "si"
    if re.search(r"[\u0b80-\u0bff]", text):
        return "ta"
    lowered = text.lower()
    words = set(re.findall(r"[a-z]+", lowered))
    if words.intersection(_TAMIL_ROMAN_MARKERS):
        return "ta"
    if words.intersection(_SINGLISH_MARKERS):
        return "si"
    # Romanized local words without a clear marker. English service words
    # such as "certificate" must not trigger this, so only local
    # romanizations are listed here.
    if any(word in lowered for word in ("saanrithazh", "uthavi", "udhavi", "nalanpuri")):
        return "ta"
    if any(
        word in lowered
        for word in ("sahathika", "adhaara", "adhara", "sahana", "aswesuma")
    ):
        return "si"
    return "en"


def detect_intent(text: str) -> Intent:
    lowered = text.lower()
    language = detect_language(text)
    cert_hits = sum(1 for word in _CERTIFICATE_WORDS if word in lowered or word in text)
    benefit_hits = sum(1 for word in _BENEFIT_WORDS if word in lowered or word in text)
    if cert_hits == 0 and benefit_hits == 0:
        flow = UNKNOWN
    elif benefit_hits > cert_hits:
        flow = BENEFIT_FLOW
    else:
        flow = CERTIFICATE_FLOW
    return Intent(flow=flow, language=language, text=text)

# Changelog

## 0.1.0 - 2026-12-19

- Mock-first prototype of the Xylos Seva Agent for the Sri Lanka
  Digital Economy Sandbox.
- Adapters for the 6 live APIs (SLUDI, Credential Verification,
  National Data Exchange, G2P Payment, Payment Gateway, DIS Sandbox
  SMS) with deterministic offline mocks as the default.
- Live gateway client behind an explicit opt-in, reading
  DIS_CLIENT_ID and DIS_API_KEY from the environment.
- Intent routing in English, Sinhala (script and romanized), and
  Tamil (script and romanized).
- Two end-to-end flows: certificate verification with fee payment and
  SMS confirmation, and benefit eligibility with consented NDX data
  sharing and SMS notification.
- CLI: `python3 -m seva demo` and `python3 -m seva ask "<text>"`.
- Portal application registered and subscribed to the 6 live APIs,
  with the API key held securely outside this repo. Live gateway
  testing on 2026-12-19 found the sandbox upstream services are not
  configured yet (Studio says so for Payment Gateway and G2P, the
  other 4 need setup), documented endpoints return not found, and
  0 sandbox points were used. Mock-first remains the default.
- Adapter defaults updated to the documented catalogue base URLs.
  The live client sends both auth header pairs, X-DIS-CLIENT-ID and
  X-DIS-API-KEY plus X-Client-Id and X-Api-Key, because the gateway
  and per-API documentation disagree on the names.
- CI on Python 3.10 to 3.13 running the test suite and both demo
  flows on mocks, plus issue and pull request templates.

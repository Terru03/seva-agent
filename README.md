# Xylos Seva Agent

A mock-first prototype of a Sinhala, Tamil, and English assistant for
Sri Lanka government digital services, built on the 6 live APIs of the
Sri Lanka Digital Economy Sandbox (sandbox.gov.lk).

![Seva Agent demo](docs/demo.gif)

Status, honestly: our developer portal application is registered and
an API key exists, held securely outside this repo. Live gateway
testing on 2026-12-19 found the sandbox upstream services are not
configured yet. The portal Studio says so for Payment Gateway and
G2P, the other 4 APIs show as needing setup, and the documented
endpoints return not found from the gateway. No sandbox points were
used. This prototype therefore runs entirely on deterministic local
mocks by default, with the live gateway client written and opt-in
only for when the upstream services arrive. Only the 6 live APIs are
targeted; the other 76 catalogue APIs are BETA or Conceptual and are
not used or claimed here. Nothing here touches real citizen data.

The 6 live APIs:

1. Sri Lanka Unique Digital Identity (SLUDI) - citizen login
2. Credential Verification - verifiable credential checks
3. National Data Exchange (NDX) - consented data sharing
4. Government-to-Person (G2P) Payment - benefit eligibility
5. Payment Gateway - government fee payments
6. DIS Sandbox SMS - SMS notifications to whitelisted numbers

## Why mock-first

- The full demo runs offline, in CI, and for contributors with no
  portal account and no API key.
- No sandbox points are spent during development. Explorer tier is
  3,000 points a month and documented endpoint costs run from 5 to
  100 points per call, so live calls are reserved for a handful of
  smoke tests per flow.
- The portal becomes one adapter behind a small interface, not the
  foundation of the project. If an endpoint changes, one file changes.

## Quick start

Python 3.10 or newer, standard library only, nothing to install.

Run the certificate flow end to end on mocks:

```bash
python3 -m seva demo
```

Sample output:

```text
Xylos Seva Agent demo (certificate flow, offline mocks)

Step 1: Verify identity [SLUDI] - ok
  Logged in as Nimal Perera (fictional) via sludi-oidc.
Step 2: Fetch and verify certificate [Credential Verification] - ok
  exam-certificate from Department of Examinations (mock), issued 2025-06-15, valid: True.
Step 3: Pay fee [Payment Gateway] - completed
  LKR 500 paid, payment mock-payment-13cf24e067.
Step 4: Notify by SMS [DIS Sandbox SMS] - delivered
  SMS mock-sms-e8cb7b69d2 sent to +94770000000.

Done. Your certificate is verified, the fee is paid, and an SMS confirmation was sent.
```

Run the benefit flow (NDX consent, G2P eligibility, SMS):

```bash
python3 -m seva demo --flow benefit
```

Add `--json` to either demo to print one JSON object with `flow`, ordered
`steps` (name, API, status and detail) and `summary`. Errors go to stderr.

Ask in any of the three languages:

```bash
python3 -m seva ask "Please verify my exam certificate"
python3 -m seva ask "mata mage sahathikaya verify karanna one"
python3 -m seva ask "enakku uthavi kidaikkuma sollunga"
```

Run the tests:

```bash
python3 -m unittest discover -s tests
```

## Architecture

```text
seva/
  adapters/          one small interface per live API
    sludi.py         citizen login and userinfo
    credentials.py   credential verification
    ndx.py           consent first, then data sharing
    g2p.py           benefit eligibility and status
    payments.py      fee payment initiation and status
    sms.py           sandbox SMS
    base.py          live gateway client (urllib, DIS headers)
    mock/            deterministic offline implementations
  agent/
    intents.py       English, Sinhala, and Tamil intent routing
    planner.py       step planner: verify, fetch, pay, notify
  cli.py             terminal interface
tests/               unittest suite, mocks only, no network
```

The planner chains the same steps on mocks and on the live gateway:
verify identity, fetch or share data, pay or check eligibility, then
notify by SMS. Every step is reported with the API that served it.

All mock people are fictional, and the mock phone number uses the
reserved 555 range.

## Plugging in the real key

Our portal application is registered and subscribed to the 6 live
APIs, but the sandbox upstream services are not configured yet, so
live calls currently return not found from the gateway. When the
upstream services arrive, the live path is:

1. Register your own application in the developer portal and
   subscribe to the 6 live APIs. The API key is shown only once, so
   capture it straight into a secrets manager or your shell
   environment. Never paste it into chat, an issue, or a repo, and
   never commit it.
2. Set the credentials in the environment:

   ```bash
   export DIS_CLIENT_ID="your-client-id"
   export DIS_API_KEY="your-api-key"
   ```

3. Whitelist the public IP of the machine that will call the gateway
   in the application settings. The gateway rejects non-whitelisted
   callers, the whitelist can be edited later, and the portal form
   accepts individual IP addresses only, not CIDR ranges.
4. Documented base URLs, used as the adapter defaults. Any of them
   can be overridden per API, for example `DIS_G2P_BASE_URL`.

   - SLUDI: `https://api.devportal.gov.lk/sri-lanka-unique-digital-identity/v1.0.0/`
   - Credential Verification: `https://api.devportal.gov.lk/credential-verification-api/v1.0.0/` with `POST /verify`
   - NDX: `https://api.devportal.gov.lk/national-data-exchange/v1.0.0/`
   - G2P: `https://api.devportal.gov.lk/g2p/v1.0.0/`
   - Payment Gateway: `https://api.devportal.gov.lk/payment-gateway/v1.0.0/`
   - DIS Sandbox SMS: `https://api.devportal.gov.lk/dis-sandbox-sms-api/v1.0.0/`

   Auth header names disagree between the portal docs. The gateway
   documentation says `X-DIS-CLIENT-ID` and `X-DIS-API-KEY`, while
   the per-API documentation says `X-Client-Id` and `X-Api-Key`. The
   live client sends both pairs until the portal settles on one.
5. Run one flow live:

   ```bash
   python3 -m seva demo --live
   ```

   Without credentials, `--live` fails with a clear message naming the
   missing environment variables. Secret values are never printed.

Points budget: documented endpoint costs run from 5 to 100 points
per call against the Explorer allowance of 3,000 points a month.
Mock-first development plus occasional live smoke tests keeps usage
well inside the allowance. Sandbox SMS only reaches whitelisted
numbers (up to 10).

## Contributing

See CONTRIBUTING.md. Good first tasks need no portal account at all:
translations, intent phrases, mock responses, CLI formatting, tests.

## Licence

Apache-2.0. See LICENSE.

## Disclaimer

Independent open-source project by Xylos Labs. Not affiliated with,
endorsed by, or an official service of the Government of Sri Lanka,
GovTech Sri Lanka, or the Digital Economy Sandbox. It uses only
mock data by default; sandbox credentials belong to each developer's
own portal account and must never be committed.

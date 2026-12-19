# Contributing

Thanks for helping build the Seva Agent. Everything here runs offline
on mocks, so you do not need a developer portal account or an API key
to contribute.

## Setup

Python 3.10 or newer, standard library only, nothing to install.

```bash
python3 -m unittest discover -s tests
python3 -m seva demo
```

## Good first tasks

- Add Sinhala or Tamil phrases to `seva/agent/intents.py`, with a test
  in `tests/test_intents.py` for each phrase.
- Improve the Sinhala and Tamil reply summaries in
  `seva/agent/planner.py`. Native-speaker wording is very welcome.
- Add a mock response case, for example an expired credential or a
  not-eligible benefit result, in `seva/adapters/mock/clients.py`.
- Improve CLI output formatting in `seva/cli.py` and `FlowResult.render`.
- Add tests for one flow or one adapter.
- Extend the README demo script with an example in your language.

## Ground rules

- Mocks stay deterministic and offline. No network in tests, ever.
- All mock people are fictional. Use the reserved 555 phone range.
- Live mode stays opt-in. Never commit credentials, and never print
  secret values.
- Only the 6 live sandbox APIs are in scope until more go live.
- Keep it standard library only, Python 3.10 compatible.
- Use a plain hyphen in text and code comments, not typographic
  dashes.

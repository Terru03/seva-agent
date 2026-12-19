"""Terminal interface for the Seva Agent prototype.

Examples:
    python3 -m seva demo
    python3 -m seva demo --flow benefit
    python3 -m seva ask "mata mage sahathikaya verify karanna one"
    python3 -m seva ask "enakku uthavi kidaikkuma" --live

Mock adapters are the default. --live switches to the real gateway and
needs DIS_CLIENT_ID and DIS_API_KEY in the environment. Secret values
are never printed.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from typing import Optional, Sequence

from .adapters import GatewayError, MissingCredentialsError, make_adapters
from .agent import SevaAgent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="seva",
        description=(
            "Xylos Seva Agent prototype for the Sri Lanka Digital "
            "Economy Sandbox. Mock-first: offline by default, live "
            "gateway only with --live and credentials in the environment."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    demo = subparsers.add_parser(
        "demo", help="Run a full service flow end to end."
    )
    demo.add_argument(
        "--flow",
        choices=["certificate", "benefit"],
        default="certificate",
        help="Which flow to run (default: certificate).",
    )
    demo.add_argument(
        "--json",
        action="store_true",
        help="Print the flow, steps and summary as JSON.",
    )
    demo.add_argument(
        "--live",
        action="store_true",
        help="Use the live gateway instead of mocks (needs credentials).",
    )

    ask = subparsers.add_parser(
        "ask", help="Route one citizen request in English, Sinhala, or Tamil."
    )
    ask.add_argument("text", help="The citizen request, in quotes.")
    ask.add_argument(
        "--live",
        action="store_true",
        help="Use the live gateway instead of mocks (needs credentials).",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        adapters = make_adapters(live=args.live)
    except MissingCredentialsError as exc:
        print(f"Cannot start live mode. {exc}", file=sys.stderr)
        return 2

    agent = SevaAgent(adapters)
    mode = "live gateway" if adapters.live else "offline mocks"
    as_json = args.command == "demo" and args.json
    try:
        if args.command == "demo":
            if not as_json:
                print(f"Xylos Seva Agent demo ({args.flow} flow, {mode})")
                print("")
            if args.flow == "benefit":
                result = agent.benefit_flow()
            else:
                result = agent.certificate_flow()
        else:
            result = agent.ask(args.text)
    except GatewayError as exc:
        code = f" [{exc.error_code}]" if exc.error_code else ""
        print(f"Gateway error{code}: {exc}", file=sys.stderr)
        if exc.error_desc:
            print(exc.error_desc, file=sys.stderr)
        return 1

    if as_json:
        report = {
            "flow": result.flow,
            "steps": [asdict(step) for step in result.steps],
            "summary": result.summary,
        }
        print(json.dumps(report))
    else:
        print(result.render())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

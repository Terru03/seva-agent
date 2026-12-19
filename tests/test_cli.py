import io
import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from seva.cli import main


def run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    def test_demo_certificate_flow(self):
        code, out, _ = run_cli(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("certificate flow, offline mocks", out)
        self.assertIn("Step 1: Verify identity [SLUDI]", out)
        self.assertIn("Step 4: Notify by SMS [DIS Sandbox SMS]", out)

    def test_demo_benefit_flow(self):
        code, out, _ = run_cli(["demo", "--flow", "benefit"])
        self.assertEqual(code, 0)
        self.assertIn("benefit flow, offline mocks", out)
        self.assertIn("G2P Payment", out)

    def test_demo_json(self):
        cases = [
            ("certificate", "Credential Verification", "Payment Gateway", "certificate"),
            ("benefit", "National Data Exchange", "G2P Payment", "eligibility"),
        ]
        for flow, second, third, summary in cases:
            with self.subTest(flow=flow):
                options = [] if flow == "certificate" else ["--flow", flow]
                code, out, err = run_cli(["demo", "--json", *options])
                self.assertEqual((code, err), (0, ""))
                report = json.loads(out)
                self.assertEqual(report["flow"], flow)
                self.assertIn(summary, report["summary"])
                self.assertNotIn("data", report)
                self.assertEqual(
                    [step["api"] for step in report["steps"]],
                    ["SLUDI", second, third, "DIS Sandbox SMS"],
                )
                for step in report["steps"]:
                    self.assertTrue(step["status"])
                    self.assertTrue(step["detail"])

    def test_demo_json_leaves_stdout_empty_on_error(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            code, out, err = run_cli(["demo", "--json", "--live"])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Cannot start live mode", err)

    def test_ask_singlish(self):
        code, out, _ = run_cli(["ask", "mata mage sahathikaya verify karanna one"])
        self.assertEqual(code, 0)
        self.assertIn("sahathikaya verify kala", out)

    def test_ask_romanized_tamil(self):
        code, out, _ = run_cli(["ask", "enakku uthavi kidaikkuma sollunga"])
        self.assertEqual(code, 0)
        self.assertIn("uthavi thaguthi", out)

    def test_live_without_credentials_fails_clearly(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            code, out, err = run_cli(["demo", "--live"])
        self.assertEqual(code, 2)
        self.assertIn("DIS_CLIENT_ID", err)
        self.assertIn("DIS_API_KEY", err)
        self.assertEqual(out, "")


if __name__ == "__main__":
    unittest.main()

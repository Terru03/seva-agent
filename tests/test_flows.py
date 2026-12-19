import unittest

from seva.adapters import make_adapters
from seva.adapters.mock.clients import MockG2p
from seva.agent import SevaAgent
from seva.agent.intents import BENEFIT_FLOW, CERTIFICATE_FLOW, UNKNOWN


class FlowTests(unittest.TestCase):
    def setUp(self):
        self.agent = SevaAgent(make_adapters())

    def test_certificate_flow_end_to_end(self):
        result = self.agent.certificate_flow()
        self.assertEqual(result.flow, CERTIFICATE_FLOW)
        self.assertEqual(
            [step.api for step in result.steps],
            ["SLUDI", "Credential Verification", "Payment Gateway", "DIS Sandbox SMS"],
        )
        self.assertTrue(all(step.status in ("ok", "completed", "delivered")
                            for step in result.steps))
        self.assertTrue(result.data["credential"]["valid"])
        self.assertEqual(result.data["payment"]["amount_lkr"], 500)
        self.assertIn("verified", result.summary)

    def test_benefit_flow_end_to_end(self):
        result = self.agent.benefit_flow()
        self.assertEqual(result.flow, BENEFIT_FLOW)
        self.assertEqual(
            [step.api for step in result.steps],
            ["SLUDI", "National Data Exchange", "G2P Payment", "DIS Sandbox SMS"],
        )
        self.assertTrue(result.data["eligibility"]["eligible"])
        self.assertEqual(result.data["shared"]["status"], "shared")

    def test_not_eligible_flow_stops_before_sms(self):
        self.agent.adapters.g2p = MockG2p(eligible=False)
        result = self.agent.benefit_flow()
        self.assertEqual(result.flow, BENEFIT_FLOW)
        self.assertEqual(
            [step.api for step in result.steps],
            ["SLUDI", "National Data Exchange", "G2P Payment"],
        )
        self.assertEqual(result.steps[-1].status, "not eligible")
        self.assertEqual(result.data["shared"]["status"], "shared")
        self.assertFalse(result.data["eligibility"]["eligible"])
        self.assertIn("not eligible", result.summary)
        self.assertNotIn("SMS", result.render())
        self.assertNotIn("per month", result.render())
        self.assertNotIn("sms", result.data)
        self.assertEqual(self.agent.adapters.sms.sent, [])

    def test_not_eligible_summary_uses_reply_language(self):
        self.agent.adapters.g2p = MockG2p(eligible=False)
        for language, phrase in (("si", "sudusukam naha"), ("ta", "thaguthi illai")):
            with self.subTest(language=language):
                result = self.agent.benefit_flow(language=language)
                self.assertIn(phrase, result.summary)
                self.assertNotIn("SMS", result.summary)

    def test_ask_routes_singlish_to_certificate(self):
        result = self.agent.ask("mata mage sahathikaya verify karanna one")
        self.assertEqual(result.flow, CERTIFICATE_FLOW)
        self.assertEqual(result.language, "si")
        self.assertIn("sahathikaya", result.summary)

    def test_ask_routes_tamil_to_benefit(self):
        result = self.agent.ask("enakku uthavi kidaikkuma sollunga")
        self.assertEqual(result.flow, BENEFIT_FLOW)
        self.assertEqual(result.language, "ta")
        self.assertIn("uthavi", result.summary)

    def test_ask_unknown_offers_help_without_steps(self):
        result = self.agent.ask("hello there")
        self.assertEqual(result.flow, UNKNOWN)
        self.assertEqual(result.steps, [])
        self.assertIn("certificate", result.summary)

    def test_render_lists_steps_in_order(self):
        text = self.agent.certificate_flow().render()
        self.assertIn("Step 1: Verify identity [SLUDI]", text)
        self.assertIn("Step 4: Notify by SMS [DIS Sandbox SMS]", text)
        self.assertLess(text.index("Step 1"), text.index("Step 4"))


if __name__ == "__main__":
    unittest.main()

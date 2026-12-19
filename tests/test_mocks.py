import unittest

from seva.adapters import make_adapters
from seva.adapters.mock.clients import MOCK_CREDENTIAL_ID, MockG2p, mock_adapters


class MockAdapterTests(unittest.TestCase):
    def setUp(self):
        self.adapters = make_adapters()
        self.assertFalse(self.adapters.live)

    def test_all_six_adapters_present(self):
        bundle = mock_adapters()
        self.assertEqual(
            sorted(bundle),
            ["credentials", "g2p", "ndx", "payments", "sludi", "sms"],
        )

    def test_sludi_login_is_verified_and_fictional(self):
        identity = self.adapters.sludi.login("mock-citizen-001")
        self.assertTrue(identity["verified"])
        self.assertIn("fictional", identity["name"])
        self.assertTrue(identity["mock"])

    def test_credential_verify_known_and_unknown(self):
        good = self.adapters.credentials.verify(MOCK_CREDENTIAL_ID)
        bad = self.adapters.credentials.verify("mock-credential-unknown")
        self.assertTrue(good["valid"])
        self.assertFalse(bad["valid"])

    def test_ndx_consent_then_share(self):
        consent = self.adapters.ndx.request_consent(
            "mock-citizen-001", "household", "benefit eligibility check"
        )
        self.assertEqual(consent["status"], "granted")
        shared = self.adapters.ndx.share(consent["consent_id"], "household")
        self.assertEqual(shared["status"], "shared")
        self.assertEqual(shared["consent_id"], consent["consent_id"])

    def test_g2p_eligibility(self):
        result = self.adapters.g2p.check_eligibility("mock-citizen-001")
        self.assertTrue(result["eligible"])
        self.assertGreater(result["monthly_amount_lkr"], 0)

    def test_g2p_not_eligible(self):
        g2p = MockG2p(eligible=False)
        result = g2p.check_eligibility("mock-citizen-001")
        self.assertFalse(result["eligible"])
        self.assertEqual(result["monthly_amount_lkr"], 0)
        self.assertIn("above", result["reason"])
        self.assertEqual(result, g2p.check_eligibility("mock-citizen-001"))
        status = g2p.beneficiary_status("mock-citizen-001")
        self.assertFalse(status["enrolled"])
        self.assertIsNone(status["next_disbursement"])

    def test_payment_is_deterministic(self):
        first = self.adapters.payments.initiate(500, "ref-1", "fee")
        second = self.adapters.payments.initiate(500, "ref-1", "fee")
        self.assertEqual(first["payment_id"], second["payment_id"])
        self.assertEqual(first["status"], "completed")
        status = self.adapters.payments.status(first["payment_id"])
        self.assertEqual(status["status"], "completed")

    def test_sms_records_sent_messages(self):
        record = self.adapters.sms.send("+94770000000", "hello")
        self.assertEqual(record["status"], "delivered")
        self.assertEqual(len(self.adapters.sms.sent), 1)

    def test_mocks_are_deterministic_across_instances(self):
        a = make_adapters().ndx.request_consent("s", "household", "p")
        b = make_adapters().ndx.request_consent("s", "household", "p")
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()

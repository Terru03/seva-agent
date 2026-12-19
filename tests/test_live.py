import unittest

from seva.adapters import GatewayError, MissingCredentialsError, make_adapters
from seva.adapters.base import LiveClient


class LiveModeTests(unittest.TestCase):
    def test_live_without_credentials_raises_clear_error(self):
        with self.assertRaises(MissingCredentialsError) as caught:
            make_adapters(live=True, env={})
        message = str(caught.exception)
        self.assertIn("DIS_CLIENT_ID", message)
        self.assertIn("DIS_API_KEY", message)
        self.assertEqual(
            caught.exception.missing, ["DIS_CLIENT_ID", "DIS_API_KEY"]
        )

    def test_live_with_partial_credentials_names_only_the_missing_one(self):
        with self.assertRaises(MissingCredentialsError) as caught:
            make_adapters(live=True, env={"DIS_CLIENT_ID": "placeholder"})
        self.assertEqual(caught.exception.missing, ["DIS_API_KEY"])

    def test_error_message_never_contains_secret_values(self):
        secret = "placeholder-not-a-real-key"
        with self.assertRaises(MissingCredentialsError) as caught:
            LiveClient("sludi-api", env={"DIS_API_KEY": secret})
        self.assertNotIn(secret, str(caught.exception))

    def test_live_client_base_url_and_override(self):
        env = {"DIS_CLIENT_ID": "id", "DIS_API_KEY": "key"}
        client = LiveClient("dis-sandbox-sms-api", env=env)
        self.assertEqual(
            client.base_url,
            "https://api.devportal.gov.lk/dis-sandbox-sms-api/v1.0.0",
        )
        env["DIS_DIS_SANDBOX_SMS_API_BASE_URL"] = "https://example.invalid/sms/"
        client = LiveClient("dis-sandbox-sms-api", env=env)
        self.assertEqual(client.base_url, "https://example.invalid/sms")

    def test_gateway_error_mapping(self):
        body = (
            b'{"error_code": "DIS-GE-4032", "message": "Host is not allowed",'
            b' "error_desc": "Caller IP is not whitelisted."}'
        )
        error = GatewayError.from_response(403, body)
        self.assertEqual(error.status, 403)
        self.assertEqual(error.error_code, "DIS-GE-4032")
        self.assertEqual(str(error), "Host is not allowed")
        self.assertIn("whitelisted", error.error_desc)

    def test_gateway_error_mapping_non_json_body(self):
        error = GatewayError.from_response(502, b"bad gateway")
        self.assertEqual(error.status, 502)
        self.assertIsNone(error.error_code)


if __name__ == "__main__":
    unittest.main()

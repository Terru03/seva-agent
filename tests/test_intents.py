import unittest

from seva.agent.intents import BENEFIT_FLOW, CERTIFICATE_FLOW, UNKNOWN, detect_intent


class IntentTests(unittest.TestCase):
    def test_english_certificate(self):
        intent = detect_intent("Please verify my exam certificate")
        self.assertEqual(intent.flow, CERTIFICATE_FLOW)
        self.assertEqual(intent.language, "en")

    def test_english_benefit(self):
        intent = detect_intent("Am I eligible for the welfare benefit?")
        self.assertEqual(intent.flow, BENEFIT_FLOW)
        self.assertEqual(intent.language, "en")

    def test_singlish_certificate(self):
        intent = detect_intent("mata mage sahathikaya verify karanna one")
        self.assertEqual(intent.flow, CERTIFICATE_FLOW)
        self.assertEqual(intent.language, "si")

    def test_singlish_benefit(self):
        intent = detect_intent("mata aswesuma adhaara labenawada kiyanna")
        self.assertEqual(intent.flow, BENEFIT_FLOW)
        self.assertEqual(intent.language, "si")

    def test_sinhala_script_certificate(self):
        intent = detect_intent("මගේ සහතිකය පරීක්ෂා කරන්න")
        self.assertEqual(intent.flow, CERTIFICATE_FLOW)
        self.assertEqual(intent.language, "si")

    def test_sinhala_script_benefit(self):
        intent = detect_intent("මට ආධාර ලැබෙනවාද")
        self.assertEqual(intent.flow, BENEFIT_FLOW)
        self.assertEqual(intent.language, "si")

    def test_romanized_tamil_certificate(self):
        intent = detect_intent("enakku en saanrithazh sari paakkanum")
        self.assertEqual(intent.flow, CERTIFICATE_FLOW)
        self.assertEqual(intent.language, "ta")

    def test_romanized_tamil_benefit(self):
        intent = detect_intent("enakku uthavi kidaikkuma sollunga")
        self.assertEqual(intent.flow, BENEFIT_FLOW)
        self.assertEqual(intent.language, "ta")

    def test_tamil_script_benefit(self):
        intent = detect_intent("எனக்கு உதவி கிடைக்குமா")
        self.assertEqual(intent.flow, BENEFIT_FLOW)
        self.assertEqual(intent.language, "ta")

    def test_unknown_request(self):
        intent = detect_intent("what is the weather today")
        self.assertEqual(intent.flow, UNKNOWN)


if __name__ == "__main__":
    unittest.main()

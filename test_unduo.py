"""Offline tests for unduo.py. Run: python3 -m unittest -v"""

import base64
import unittest

import unduo

HOST = "api-abcd1234.duosecurity.com"
CODE = "Xy7Pq2Lm9Nb4Vc6Td8Rs"
B64_HOST = base64.b64encode(HOST.encode()).decode().rstrip("=")


class ParseActivationTests(unittest.TestCase):
    def test_parses_raw_qr_value(self):
        self.assertEqual(unduo.parse_activation(f"{CODE}-{B64_HOST}"), (HOST, CODE))

    def test_parses_double_encoded_qr_image_url(self):
        url = f"https://{HOST}/frame/qr?value=duo%253A%252F%252F{CODE}-{B64_HOST}"
        self.assertEqual(unduo.parse_activation(url), (HOST, CODE))

    def test_parses_emailed_activation_link(self):
        link = f"https://m-ABCD1234.duosecurity.com/activate/{CODE}"
        self.assertEqual(unduo.parse_activation(link), (HOST, CODE))

    def test_rejects_non_duo_host(self):
        evil = base64.b64encode(b"api-abcd1234.evil.example").decode()
        with self.assertRaises(unduo.UnduoError):
            unduo.parse_activation(f"{CODE}-{evil}")

    def test_rejects_garbage(self):
        with self.assertRaises(unduo.UnduoError):
            unduo.parse_activation("hello world")


class ReplyTests(unittest.TestCase):
    def test_extracts_base32_secret_and_name(self):
        reply = {"stat": "OK", "response": {"use_totp": True, "hotp_secret": "abc", "customer_name": "Columbia University"}}
        self.assertEqual(unduo.account_from_reply(reply), ("Columbia University", "MFRGG"))

    def test_refuses_hotp_orgs(self):
        reply = {"stat": "OK", "response": {"use_totp": False, "hotp_secret": "abc"}}
        with self.assertRaisesRegex(unduo.UnduoError, "HOTP"):
            unduo.account_from_reply(reply)

    def test_surfaces_duo_failure_message(self):
        with self.assertRaisesRegex(unduo.UnduoError, "Invalid activation code"):
            unduo.account_from_reply({"stat": "FAIL", "message": "Invalid activation code"})

    def test_otpauth_uri_escapes_name(self):
        uri = unduo.otpauth_uri("Columbia University", "MFRGG")
        self.assertEqual(uri, "otpauth://totp/Duo:Columbia%20University?secret=MFRGG&issuer=Duo&algorithm=SHA1&digits=6&period=30")


class TotpTests(unittest.TestCase):
    def test_matches_rfc6238_sha1_vector(self):
        # RFC 6238 Appendix B: key "12345678901234567890", T=59 -> 94287082 (8 digits)
        key = base64.b32encode(b"12345678901234567890").decode()
        self.assertEqual(unduo.totp(key, now=59), "287082")


if __name__ == "__main__":
    unittest.main()

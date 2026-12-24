import json
import unittest
import urllib.error
import urllib.request

BASE = "http://localhost:8000"


def call(path, body=None):
    try:
        with urllib.request.urlopen(BASE + path, body, timeout=5) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


class TestApp(unittest.TestCase):
    def test_health(self):
        with urllib.request.urlopen(BASE + "/health", timeout=5) as response:
            self.assertEqual(json.load(response)["status"], "ok")

    def test_shorten(self):
        self.assertEqual(call("/shorten", b'{"url":"https://example.com"}'), 201)

    def test_invalid(self):
        self.assertEqual(call("/shorten", b"broken"), 400)

    def test_fail(self):
        self.assertEqual(call("/fail"), 500)


if __name__ == "__main__":
    unittest.main()

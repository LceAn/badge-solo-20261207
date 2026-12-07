import unittest

from md_link_check import check_url, extract_links


class LinkExtractionTest(unittest.TestCase):
    def test_extracts_http_links(self):
        text = "见 [GitHub](https://github.com) 和 [本地](./README.md)"
        self.assertEqual(extract_links(text), ["https://github.com"])

    def test_ignores_plain_urls(self):
        self.assertEqual(extract_links("https://example.com"), [])

    def test_duplicate_links_are_deduplicated(self):
        text = "[a](https://example.com) [b](https://example.com)"
        self.assertEqual(len(set(extract_links(text))), 1)


class CheckUrlTest(unittest.TestCase):
    def test_connection_error_returns_zero(self):
        status, reason = check_url("http://127.0.0.1:1/nope", timeout=0.5)
        self.assertEqual(status, 0)
        self.assertTrue(reason)


if __name__ == "__main__":
    unittest.main()

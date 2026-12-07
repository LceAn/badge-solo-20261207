import tempfile
import unittest
from pathlib import Path

from md_link_check import check_url, collect_links, extract_links, scan


class LinkExtractionTest(unittest.TestCase):
    def test_extracts_http_links(self):
        text = "见 [GitHub](https://github.com) 和 [本地](./README.md)"
        self.assertEqual(extract_links(text), ["https://github.com"])

    def test_ignores_plain_urls(self):
        self.assertEqual(extract_links("https://example.com"), [])

    def test_strips_trailing_punctuation(self):
        self.assertEqual(extract_links("[a](https://e.com/p)."), ["https://e.com/p"])
        self.assertEqual(extract_links("[b](https://e.com/q)，"), ["https://e.com/q"])

    def test_duplicate_links_are_deduplicated(self):
        text = "[a](https://example.com) [b](https://example.com)"
        self.assertEqual(len(set(extract_links(text))), 1)


class CheckUrlTest(unittest.TestCase):
    def test_connection_error_returns_zero(self):
        status, reason = check_url("http://127.0.0.1:1/nope", timeout=0.5)
        self.assertEqual(status, 0)
        self.assertTrue(reason)

    def test_head_405_falls_back_to_get(self):
        from unittest.mock import patch
        import urllib.error

        calls = []

        def fake_request(url, method, timeout, user_agent):
            calls.append(method)
            if method == "HEAD":
                raise urllib.error.HTTPError(url, 405, "Method Not Allowed", {}, None)
            return 200

        with patch("md_link_check._request", side_effect=fake_request):
            status, reason = check_url("https://example.com")
        self.assertEqual(status, 200)
        self.assertEqual(calls, ["HEAD", "GET"])
        self.assertIn("GET", reason)


class CollectAndScanTest(unittest.TestCase):
    def test_global_dedupe_across_files(self):
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "a.md"
            b = Path(d) / "b.md"
            a.write_text("[x](https://example.com/a)", encoding="utf-8")
            b.write_text("[y](https://example.com/a) [z](https://example.com/b)", encoding="utf-8")
            loc = collect_links([a, b])
            self.assertEqual(len(loc), 2)
            self.assertEqual(len(loc["https://example.com/a"]), 2)

    def test_parallel_scan_matches_serial(self):
        from unittest.mock import patch

        def fake(url, timeout, user_agent):
            return (404, "gone") if url.endswith("/bad") else (200, "ok")

        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.md"
            f.write_text("[a](https://e.com/ok) [b](https://e.com/bad)", encoding="utf-8")
            with patch("md_link_check.check_url", side_effect=fake):
                serial = scan([f])
                parallel = scan([f], workers=4)
            self.assertEqual(serial, 1)
            self.assertEqual(parallel, 1)


if __name__ == "__main__":
    unittest.main()

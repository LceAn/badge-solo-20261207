"""Scan Markdown files for broken HTTP(S) links. Standard library only."""

from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")


def extract_links(text: str) -> list[str]:
    return LINK_RE.findall(text)


def _request(url: str, method: str, timeout: float, user_agent: str):
    request = urllib.request.Request(url, method=method, headers={"User-Agent": user_agent})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.status


def check_url(url: str, timeout: float = 8.0, user_agent: str = "md-link-check/0.1") -> tuple[int, str]:
    """Return (status, note). Falls back to GET when a server rejects HEAD."""
    try:
        status = _request(url, "HEAD", timeout, user_agent)
        return status, "ok"
    except urllib.error.HTTPError as exc:
        if exc.code not in (405, 501):
            return exc.code, str(exc.reason)
        try:
            status = _request(url, "GET", timeout, user_agent)
            return status, "HEAD rejected; checked with GET"
        except urllib.error.HTTPError as get_exc:
            return get_exc.code, str(get_exc.reason)
        except urllib.error.URLError as get_exc:
            return 0, str(get_exc.reason)
    except urllib.error.URLError as exc:
        return 0, str(exc.reason)


def scan(paths: list[Path], skip_local: bool = False, timeout: float = 8.0, user_agent: str = "md-link-check/0.1") -> int:
    broken = 0
    for item in paths:
        text = sys.stdin.read() if str(item) == "-" else item.read_text(encoding="utf-8", errors="replace")
        path = item
        seen: set[str] = set()
        for url in extract_links(text):
            if url in seen:
                continue
            seen.add(url)
            if skip_local and ("localhost" in url or "127.0.0.1" in url):
                continue
            status, reason = check_url(url, timeout, user_agent)
            if status >= 400 or status == 0:
                broken += 1
                print(f"BROKEN {path}: {url} -> {status} {reason}", file=sys.stderr)
    return broken


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check HTTP(S) links in Markdown files")
    parser.add_argument("paths", nargs="+", type=Path, help="Markdown files to scan; use - for stdin")
    parser.add_argument("--skip-local", action="store_true", help="skip localhost and 127.0.0.1 links")
    parser.add_argument("--timeout", type=float, default=8.0, help="per-request timeout in seconds")
    parser.add_argument("--user-agent", default="md-link-check/0.1", help="User-Agent header for requests")
    args = parser.parse_args(argv)
    return 1 if scan(args.paths, args.skip_local, args.timeout, args.user_agent) else 0


if __name__ == "__main__":
    raise SystemExit(main())

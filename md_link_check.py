"""Scan Markdown files for broken HTTP(S) links. Standard library only."""

from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")

TRAILING_PUNCTUATION = ".,;:!?。，；：！？、"


def extract_links(text: str) -> list[str]:
    return [url.rstrip(TRAILING_PUNCTUATION) for url in LINK_RE.findall(text)]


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


def collect_links(paths: list[Path], skip_local: bool = False) -> dict[str, list[str]]:
    """Map each URL to the files it appears in, deduplicated globally."""
    locations: dict[str, list[str]] = {}
    for item in paths:
        text = sys.stdin.read() if str(item) == "-" else item.read_text(encoding="utf-8", errors="replace")
        for url in extract_links(text):
            if skip_local and ("localhost" in url or "127.0.0.1" in url):
                continue
            if str(item) not in locations.setdefault(url, []):
                locations[url].append(str(item))
    return locations


def scan(paths: list[Path], skip_local: bool = False, timeout: float = 8.0,
         user_agent: str = "md-link-check/0.1", workers: int = 1) -> int:
    locations = collect_links(paths, skip_local)
    broken = 0

    def report(url: str, status: int, reason: str) -> None:
        for origin in locations[url]:
            print(f"BROKEN {origin}: {url} -> {status} {reason}", file=sys.stderr)

    if workers <= 1:
        for url in locations:
            status, reason = check_url(url, timeout, user_agent)
            if status >= 400 or status == 0:
                broken += 1
                report(url, status, reason)
        return broken

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(check_url, url, timeout, user_agent): url
            for url in locations
        }
        for future in as_completed(futures):
            url = futures[future]
            status, reason = future.result()
            if status >= 400 or status == 0:
                broken += 1
                report(url, status, reason)
    return broken


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check HTTP(S) links in Markdown files")
    parser.add_argument("paths", nargs="+", type=Path, help="Markdown files to scan; use - for stdin")
    parser.add_argument("--skip-local", action="store_true", help="skip localhost and 127.0.0.1 links")
    parser.add_argument("--timeout", type=float, default=8.0, help="per-request timeout in seconds")
    parser.add_argument("--user-agent", default="md-link-check/0.1", help="User-Agent header for requests")
    parser.add_argument("--workers", type=int, default=1, help="parallel requests; 1 keeps serial behaviour")
    args = parser.parse_args(argv)
    if args.workers < 1:
        parser.error("--workers must be at least 1")
    return 1 if scan(args.paths, args.skip_local, args.timeout, args.user_agent, args.workers) else 0


if __name__ == "__main__":
    raise SystemExit(main())

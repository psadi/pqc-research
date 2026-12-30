#!/usr/bin/env python3
r"""Check outbound links in the main content sources.

URLs are extracted from these files (relative to the repo root):
- src/pages/references.mdx
- src/pages/guide.mdx
- src/pages/index.mdx
- post-quantum-cryptography-analysis.md
- public/llms.txt

Extraction uses https?://[^\\s)\\]>"]+ in the source text. Trailing
markdown artefacts are stripped with rstrip('.,;'). URLs are deduped
in first-seen order. localhost, 127.0.0.1, ::1 plus example.* hosts
are skipped.

Each URL gets a HEAD request first (browser user agent, following
redirects). A HEAD status of 405, 403, 404 or 501 falls back to a
GET request with the header Range: bytes=0-0. The 404 verification
exists because some hosts return HEAD 404 for live resources. A
network error on HEAD also retries once with that GET, since some
servers drop HEAD requests outright. Status 403 after the fallback
is a warning because several publishers bot-block automated
requests. Any other
status >= 400 plus any DNS, timeout or other network error is a
failure.

Exit codes:
- 0: no failures (401/403/429 warnings may still be present)
- 1: at least one failure
- 2: usage or input error (for example a missing source file)

Standard library only.
"""

import argparse
import http.client
import re
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = [
    "src/pages/references.mdx",
    "src/pages/guide.mdx",
    "src/pages/index.mdx",
    "src/pages/learn.mdx",
    "src/pages/ecosystem.mdx",
    "src/pages/roles/index.mdx",
    "src/pages/roles/engineers.mdx",
    "src/pages/roles/security.mdx",
    "src/pages/roles/network.mdx",
    "src/pages/roles/infrastructure.mdx",
    "src/pages/roles/leadership.mdx",
    "post-quantum-cryptography-analysis.md",
    "public/llms.txt",
]
URL_RE = re.compile(r'https?://[^\s)\]>"]+')
# Markdown angle destinations ]( <URL> ) can contain parentheses that the
# bare URL scan would truncate (e.g. CSRC URLs ending security-(...)).
ANGLE_DEST_RE = re.compile(r'\]\(<(https?://[^>]+)>\)')
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)
# 404 is verified with GET because some hosts answer HEAD 404
# for live resources (observed on NIST PDFs behind Cloudflare).
FALLBACK_HEAD_STATUSES = {401, 403, 404, 405, 429, 501}
# Final statuses classified as warnings: bot-protection (401/403) or
# rate limiting (429) on live resources, observed on Reuters and GitHub.
WARNING_STATUSES = {401, 403, 429}


def is_skipped(url):
    try:
        host = (urllib.parse.urlparse(url).hostname or "").lower()
    except ValueError:
        return True
    if host in {"localhost", "127.0.0.1", "::1"}:
        return True
    if host == "example" or host.startswith("example."):
        return True
    if host.endswith(".example") or ".example." in host:
        return True
    return False


def extract_urls(paths):
    ordered = []
    seen = set()
    raw_count = 0
    for path in paths:
        text = path.read_text(encoding="utf-8", errors="replace")
        angle_urls = ANGLE_DEST_RE.findall(text)
        masked = ANGLE_DEST_RE.sub(lambda m: " " * len(m.group(0)), text)
        for raw in angle_urls + URL_RE.findall(masked):
            url = raw.rstrip(".,;")
            if not url:
                continue
            raw_count += 1
            if url not in seen:
                seen.add(url)
                ordered.append(url)
    return raw_count, ordered


def do_request(url, method, timeout):
    """Return (status_or_None, error_detail)."""
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    if method == "GET":
        headers["Range"] = "bytes=0-0"
    request = urllib.request.Request(url, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.getcode()
            try:
                response.read(1024)
            except Exception:
                pass
            return status, ""
    except urllib.error.HTTPError as error:
        try:
            error.close()
        except Exception:
            pass
        reason = (error.reason or "").strip()
        return error.code, f"HTTP {error.code} {reason}".strip()
    except urllib.error.URLError as error:
        reason = getattr(error, "reason", error)
        return None, f"{type(reason).__name__}: {reason}"
    except (TimeoutError, socket.timeout, ssl.SSLError, http.client.HTTPException, OSError) as error:
        return None, f"{type(error).__name__}: {error}"


def classify_get(url, head_status, head_error, timeout):
    get_status, get_error = do_request(url, "GET", timeout)
    if get_status is not None and get_status < 400:
        return {
            "url": url,
            "outcome": "ok",
            "detail": f"GET {get_status} (HEAD {head_status or head_error})",
        }
    if get_status in WARNING_STATUSES:
        return {
            "url": url,
            "outcome": "warning",
            "detail": f"GET {get_status} after HEAD {head_status or head_error} - bot-block or rate-limit assumed",
        }
    if get_status is not None:
        return {
            "url": url,
            "outcome": "failure",
            "detail": f"GET {get_status} ({get_error}) after HEAD {head_status or head_error}",
        }
    return {
        "url": url,
        "outcome": "failure",
        "detail": f"GET network error ({get_error}) after HEAD {head_status or head_error}",
    }


def check_url(url, timeout):
    head_status, head_error = do_request(url, "HEAD", timeout)
    if head_status is not None and head_status < 400:
        return {"url": url, "outcome": "ok", "detail": f"HEAD {head_status}"}
    if head_status in FALLBACK_HEAD_STATUSES or head_status is None:
        return classify_get(url, head_status, head_error, timeout)
    return {
        "url": url,
        "outcome": "failure",
        "detail": f"HEAD {head_status} ({head_error})",
    }


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Check outbound links in PQC Research content.")
    parser.add_argument("--timeout", type=float, default=10.0, help="per-request timeout in seconds (default: 10)")
    parser.add_argument("--limit", type=int, default=None, help="check only the first N deduped URLs")
    parser.add_argument("--workers", type=int, default=8, help="concurrent checks via ThreadPoolExecutor (default: 8)")
    args = parser.parse_args(argv)
    if args.timeout <= 0:
        parser.error("--timeout must be greater than 0")
    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be 0 or greater")
    if args.workers < 1:
        parser.error("--workers must be 1 or greater")
    return args


def main(argv=None):
    args = parse_args(argv)
    paths = [ROOT / source for source in SOURCES]
    missing = [str(path.relative_to(ROOT)) for path in paths if not path.is_file()]
    if missing:
        for name in missing:
            print(f"ERROR: missing source file: {name}", file=sys.stderr)
        return 2

    raw_count, extracted = extract_urls(paths)
    skipped = []
    urls = []
    for url in extracted:
        if is_skipped(url):
            skipped.append(url)
        else:
            urls.append(url)
    if args.limit is not None:
        urls = urls[: args.limit]

    results_by_url = {}
    if urls:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = {executor.submit(check_url, url, args.timeout): url for url in urls}
            for future in as_completed(futures):
                url = futures[future]
                try:
                    results_by_url[url] = future.result()
                except Exception as error:
                    results_by_url[url] = {
                        "url": url,
                        "outcome": "failure",
                        "detail": f"unexpected checker error: {type(error).__name__}: {error}",
                    }
    results = [results_by_url[url] for url in urls if url in results_by_url]
    failures = [result for result in results if result["outcome"] == "failure"]
    warnings = [result for result in results if result["outcome"] == "warning"]
    ok_count = sum(1 for result in results if result["outcome"] == "ok")

    print(f"Failures ({len(failures)}):")
    for result in failures:
        print(f"  FAIL {result['url']} - {result['detail']}")
    if not failures:
        print("  (none)")
    print(f"Warnings - HTTP 401/403/429 (bot-block or rate-limit assumed) ({len(warnings)}):")
    for result in warnings:
        print(f"  WARN {result['url']} - {result['detail']}")
    if not warnings:
        print("  (none)")
    print(
        f"Summary: extracted={raw_count} deduped={len(extracted)} "
        f"skipped={len(skipped)} checked={len(results)} ok={ok_count} "
        f"failures={len(failures)} warnings={len(warnings)}"
    )
    if args.limit is not None:
        print(f"Note: --limit {args.limit} applied before checking.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

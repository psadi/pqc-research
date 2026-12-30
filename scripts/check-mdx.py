#!/usr/bin/env python3
"""MDX lint gate for CI: fail on executable or unvetted MDX constructs.

Hard failures (exit 1, each reported as file:line):
- ``export`` statements in MDX pages
- script, iframe, form, object, or embed tags (case-insensitive)
- on* event handler attributes (onClick=, onerror=, and similar)
- ``javascript:`` or ``data:text/html`` URLs
- remote ``url()`` targets in style attributes or style blocks
- remote http/https URLs whose host is not listed in
  ``.github/allowed-domains.txt`` (fail closed when that file is missing)
- import paths outside ``../components/``, ``../lib/``, ``astro``, plus
  the ``@astrojs`` packages

Only ``.mdx`` files are scanned. Trusted ``.astro`` pages such as
``graph.astro`` stay out of scope by design.

Optional arguments replace the default recursive ``src/pages`` ``*.mdx`` scan list.
Each argument may be a single ``.mdx`` file or a directory, in which case
``*.mdx`` files are collected recursively. This keeps break-tests and
local spot checks off the content tree.

Standard library only. Run after content edits, before committing.
"""
import ipaddress
import pathlib
import re
import sys
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWLIST_PATH = ROOT / ".github" / "allowed-domains.txt"

BLOCKED_SHORTENERS = {"bit.ly", "tinyurl.com", "t.co"}

EXPORT_RE = re.compile(r"^\s*export\s")
DANGEROUS_TAG_RE = re.compile(r"<\s*(?:script|iframe|form|object|embed)\b", re.IGNORECASE)
EVENT_HANDLER_RE = re.compile(r"\bon[a-zA-Z]+\s*=")
JAVASCRIPT_URL_RE = re.compile(r"javascript\s*:", re.IGNORECASE)
DATA_HTML_URL_RE = re.compile(r"data\s*:\s*text/html", re.IGNORECASE)
STYLE_URL_RE = re.compile(r"""url\s*\(\s*(?:"([^"]*)"|'([^']*)'|([^)\s"']+))""")
REMOTE_URL_RE = re.compile(r"https?://[^\s\"'\)\]\}>]+")
IMPORT_RE = re.compile(r"""^\s*import\s+(?:[^'";]*?\bfrom\s*)?["']([^"']+)["']""")
DYNAMIC_IMPORT_RE = re.compile(r"""\bimport\s*\(\s*["']([^"']+)["']\s*\)""")


def display_path(path: pathlib.Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def load_allowed_domains() -> tuple[set[str], bool]:
    """Return (hosts, missing). A missing file yields an empty set."""
    if not ALLOWLIST_PATH.exists():
        return set(), True
    hosts: set[str] = set()
    for line in ALLOWLIST_PATH.read_text(encoding="utf-8").splitlines():
        entry = line.strip().lower()
        if entry and not entry.startswith("#"):
            hosts.add(entry.rstrip("."))
    return hosts, False


def host_of(url: str) -> str | None:
    host = urlparse(url).hostname
    if not host:
        return None
    return host.lower().rstrip(".")


def is_localhost(host: str) -> bool:
    return host == "localhost" or host.endswith(".localhost")


def blocked_reason(host: str) -> str | None:
    for shortener in BLOCKED_SHORTENERS:
        if host == shortener or host.endswith("." + shortener):
            return f"blocked shortener host '{host}'"
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return None
    return f"blocked IP-literal host '{host}'"


def import_allowed(path: str) -> bool:
    if path.startswith("../components/") or path.startswith("../lib/"):
        return True
    if path == "astro" or path.startswith("astro/") or path.startswith("astro:"):
        return True
    return path == "@astrojs" or path.startswith("@astrojs/")


def collect_files(args: list[str]) -> tuple[list[pathlib.Path], list[str]]:
    if not args:
        return sorted((ROOT / "src" / "pages").rglob("*.mdx")), []
    files: list[pathlib.Path] = []
    errors: list[str] = []
    for arg in args:
        path = pathlib.Path(arg)
        if path.is_dir():
            files.extend(sorted(path.rglob("*.mdx")))
        elif path.is_file():
            files.append(path)
        else:
            errors.append(f"{arg}: scan target not found")
    return sorted(set(files), key=str), errors


def main() -> int:
    allowed, allowlist_missing = load_allowed_domains()
    files, errors = collect_files(sys.argv[1:])
    if allowlist_missing:
        errors.append(".github/allowed-domains.txt: allowlist missing (fail closed)")

    remote_count = 0
    for path in files:
        shown = display_path(path)
        lines = path.read_text(encoding="utf-8").splitlines()
        for lineno, line in enumerate(lines, 1):
            where = f"{shown}:{lineno}"
            if EXPORT_RE.search(line):
                errors.append(f"{where}: export statements are banned in MDX")
            if DANGEROUS_TAG_RE.search(line):
                errors.append(f"{where}: banned tag (script, iframe, form, object, embed)")
            if EVENT_HANDLER_RE.search(line):
                errors.append(f"{where}: event handler attribute (on*=) is banned in MDX")
            if JAVASCRIPT_URL_RE.search(line):
                errors.append(f"{where}: javascript: URLs are banned")
            if DATA_HTML_URL_RE.search(line):
                errors.append(f"{where}: data:text/html URLs are banned")
            for match in STYLE_URL_RE.finditer(line):
                target = next((g for g in match.groups() if g is not None), "")
                if target.lower().startswith(("http://", "https://", "//")):
                    errors.append(f"{where}: remote url() reference in style is banned: {target}")
            seen_hosts: set[str] = set()
            for match in REMOTE_URL_RE.finditer(line):
                host = host_of(match.group(0))
                if not host or is_localhost(host) or host in seen_hosts:
                    continue
                seen_hosts.add(host)
                remote_count += 1
                reason = blocked_reason(host)
                if reason:
                    errors.append(f"{where}: {reason}")
                elif host not in allowed:
                    errors.append(
                        f"{where}: remote URL host '{host}' is not in "
                        ".github/allowed-domains.txt (fail closed)"
                    )
            for match in IMPORT_RE.finditer(line):
                imported = match.group(1)
                if not import_allowed(imported):
                    errors.append(
                        f"{where}: import '{imported}' is outside the MDX allowlist "
                        "(../components/, ../lib/, astro, @astrojs)"
                    )
            for match in DYNAMIC_IMPORT_RE.finditer(line):
                imported = match.group(1)
                if not import_allowed(imported):
                    errors.append(
                        f"{where}: dynamic import '{imported}' is outside the MDX allowlist "
                        "(../components/, ../lib/, astro, @astrojs)"
                    )

    if errors:
        print("MDX CHECK FAILED:")
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    print(f"mdx check OK ({len(files)} files, {remote_count} remote URLs checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

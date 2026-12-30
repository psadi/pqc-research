#!/usr/bin/env python3
"""Domain allowlist gate for CI: fail closed on new outbound hosts.

Scanned files: every ``src/pages`` page (recursive ``*.mdx``), plus
``post-quantum-cryptography-analysis.md``, plus ``public/llms.txt``.

Hard failures (exit 1):
- a host used in content that is missing from
  ``.github/allowed-domains.txt`` (fail closed on new domains)
- a shortener host (bit.ly, tinyurl.com, t.co) or an IP-literal host in
  content or in the allowlist, even when listed there
- a missing allowlist file or a missing scanned file

Warnings only (exit 0, printed):
- allowlist entries that are no longer used by any scanned file

``localhost`` hosts are ignored. Standard library only. Run after
content edits, before committing.
"""
import ipaddress
import pathlib
import re
import sys
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWLIST_PATH = ROOT / ".github" / "allowed-domains.txt"

BLOCKED_SHORTENERS = {"bit.ly", "tinyurl.com", "t.co"}

REMOTE_URL_RE = re.compile(r"https?://[^\s\"'\)\]\}>]+")


def display_path(path: pathlib.Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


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


def load_allowed_domains() -> tuple[set[str], list[str]]:
    """Return (hosts, errors). A missing file is a hard failure."""
    if not ALLOWLIST_PATH.exists():
        return set(), [".github/allowed-domains.txt: allowlist missing (fail closed)"]
    hosts: set[str] = set()
    errors: list[str] = []
    for lineno, line in enumerate(ALLOWLIST_PATH.read_text(encoding="utf-8").splitlines(), 1):
        entry = line.strip().lower()
        if not entry or entry.startswith("#"):
            continue
        entry = entry.rstrip(".")
        reason = blocked_reason(entry)
        if reason:
            errors.append(f".github/allowed-domains.txt:{lineno}: {reason} (rejected even if listed)")
            continue
        if entry in hosts:
            errors.append(f".github/allowed-domains.txt:{lineno}: duplicate entry '{entry}'")
            continue
        hosts.add(entry)
    return hosts, errors


def scan_files() -> tuple[list[pathlib.Path], list[str]]:
    named = [
        ROOT / "src/pages/guide.mdx",
        ROOT / "src/pages/index.mdx",
        ROOT / "src/pages/references.mdx",
        ROOT / "post-quantum-cryptography-analysis.md",
        ROOT / "public/llms.txt",
    ]
    errors = [f"{display_path(p)}: scanned file missing" for p in named if not p.exists()]
    files = list(named)
    for extra in sorted((ROOT / "src/pages").rglob("*.mdx")):
        if extra not in files:
            files.append(extra)
    return [p for p in files if p.exists()], errors


def collect_hosts(files: list[pathlib.Path]) -> dict[str, list[str]]:
    uses: dict[str, list[str]] = {}
    for path in files:
        shown = display_path(path)
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in REMOTE_URL_RE.finditer(line):
                host = host_of(match.group(0))
                if host and not is_localhost(host):
                    uses.setdefault(host, []).append(f"{shown}:{lineno}")
    return uses


def main() -> int:
    allowed, errors = load_allowed_domains()
    files, scan_errors = scan_files()
    errors.extend(scan_errors)
    uses = collect_hosts(files)
    used = set(uses)

    for host in sorted(used):
        reason = blocked_reason(host)
        if reason:
            errors.append(f"{reason} used at {', '.join(uses[host])} (rejected even if listed)")
        elif host not in allowed:
            errors.append(f"new host '{host}' not in .github/allowed-domains.txt, used at {', '.join(uses[host])}")

    stale = sorted(allowed - used)
    for host in stale:
        print(f"WARN: allowlisted host no longer used: {host}")

    if errors:
        print("DOMAINS CHECK FAILED:")
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    print(f"domains check OK ({len(used)} hosts used, {len(allowed)} allowlisted)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

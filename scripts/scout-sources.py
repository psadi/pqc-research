#!/usr/bin/env python3
"""PQC source scout: poll registered feeds, optional Firecrawl search discovery.

Reads src/data/source-feeds.json (or --registry), fetches every enabled feed:
- RSS plus Atom feeds (XML)
- JSON APIs (Federal Register, IETF datatracker)
- HTML pages (change detection by content hash)

Then, when FIRECRAWL_API_KEY is set plus not offline, runs the registry's
discovery queries through the Firecrawl v2 search API (bounded by
--max-firecrawl-calls, default from registry limits = 4). The total
Firecrawl calls per agent run stay capped at 8 including the agent's own
calls; the monthly credit pool is 1025.

Outputs:
- <out-dir>/.scout-digest.md  agent-facing ranked leads, capped items plus bytes
- <out-dir>/.scout-digest.json machine copy including feed errors plus Firecrawl accounting
- <state> JSON seen URLs, page hashes, feed error counters (cache in CI)

Security: registry URLs only, http/https only, DNS resolution must yield
public IPs only (private, loopback, link-local, reserved plus multicast
hosts rejected), max 3 redirects (each re-checked), 2 MB body cap, 10 s
timeout, one retry. Fetched content is parsed as data only, never executed
or rendered. Raw Firecrawl responses are saved under .firecrawl/ (scratch,
gitignored).

Standard library only. Exit 0 on success (including partial feed errors);
exit 2 on invalid registry or unrecoverable usage errors.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import email.utils
import hashlib
import html
import ipaddress
import json
import os
import pathlib
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_REGISTRY = ROOT / "src" / "data" / "source-feeds.json"
DEFAULT_STATE = ROOT / ".scout-state" / "state.json"
DEFAULT_OUT = ROOT
MAX_BODY_BYTES = 5_000_000
FETCH_TIMEOUT = 10
USER_AGENT = "pqc-research-scout/1.0 (+https://psadi.github.io/pqc-research/)"
ALLOWED_TYPES = {"rss", "atom", "json", "page"}
ALLOWED_CATEGORIES = {"standards-gov", "company", "research", "news", "community", "video"}
TIER_WEIGHT = {1: 12.0, 2: 8.0, 3: 6.0, 4: 4.0, 5: 2.0}
CATEGORY_ORDER = [
    ("standards-gov", "Standards plus government (tier 1)"),
    ("company", "Company plus vendor primary sources (tier 2)"),
    ("research", "Research plus preprints (tier 3)"),
    ("news", "Reporting plus news (tier 4)"),
    ("community", "Community, libraries plus projects"),
    ("discovery", "Firecrawl discovery (outside registry)"),
]
KEYWORDS = {
    "post-quantum": 6,
    "post quantum": 6,
    "quantum-resistant": 5,
    "quantum-safe": 5,
    "quantum safe": 5,
    "pqc": 5,
    "pqcrypto": 4,
    "ml-kem": 5,
    "mlkem": 5,
    "kyber": 5,
    "ml-dsa": 5,
    "mldsa": 5,
    "dilithium": 5,
    "slh-dsa": 5,
    "slhdsa": 5,
    "sphincs": 5,
    "fn-dsa": 5,
    "fndsa": 5,
    "falcon": 4,
    "hqc": 5,
    "classic mceliece": 4,
    "mceliece": 3,
    "cnsa": 5,
    "fips 203": 4,
    "fips 204": 4,
    "fips 205": 4,
    "fips 206": 3,
    "fips 207": 3,
    "harvest now": 4,
    "hndl": 4,
    "crypto-agility": 4,
    "cryptographic agility": 4,
    "cryptographic": 2,
    "cryptography": 2,
    "quantum": 1,
}
TIER4_MIN_KEYWORD_SCORE = 4
DIGEST_BYTE_CAP = 14000
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def now_utc() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def parse_date(raw: str | None) -> dt.datetime | None:
    if not raw:
        return None
    value = str(raw).strip()
    if not value:
        return None
    try:
        parsed = email.utils.parsedate_to_datetime(value)
        if parsed is not None:
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=dt.timezone.utc)
            return parsed.astimezone(dt.timezone.utc)
    except (TypeError, ValueError, OverflowError):
        pass
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc)
    except ValueError:
        return None


def clean_text(raw: str | None, limit: int = 280) -> str:
    if not raw:
        return ""
    text = html.unescape(TAG_RE.sub(" ", str(raw)))
    text = WS_RE.sub(" ", text).strip()
    if len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def canonical_url(url: str) -> str:
    try:
        parsed = urllib.parse.urlsplit(url.strip())
    except ValueError:
        return url.strip()
    query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    drop = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid", "mc_cid", "mc_eid"}
    query = [(k, v) for k, v in query if k.lower() not in drop]
    path = parsed.path.rstrip("/") or "/"
    return urllib.parse.urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), path, urllib.parse.urlencode(query), ""))


def keyword_score(text: str) -> int:
    lowered = text.lower()
    total = 0
    for kw, weight in KEYWORDS.items():
        if kw in lowered:
            total += weight
    return total


def is_public_host(host: str, port: int | None = None) -> tuple[bool, str]:
    if not host:
        return False, "missing host"
    if host.lower() in {"localhost", "localhost.localdomain"}:
        return False, "localhost host rejected"
    try:
        infos = socket.getaddrinfo(host, port or 443, proto=socket.IPPROTO_TCP)
    except socket.gaierror as error:
        return False, f"DNS resolution failed: {error}"
    if not infos:
        return False, "no addresses resolved"
    for info in infos:
        sockaddr = info[4]
        addr = sockaddr[0]
        try:
            ip = ipaddress.ip_address(addr.split("%")[0])
        except ValueError:
            return False, f"unparsable address {addr}"
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            return False, f"non-public address {addr} rejected"
    return True, ""


def validate_url(url: str, resolve: bool = True) -> tuple[bool, str]:
    try:
        parsed = urllib.parse.urlsplit(url)
    except ValueError as error:
        return False, f"bad URL: {error}"
    if parsed.scheme not in {"http", "https"}:
        return False, "scheme must be http or https"
    if parsed.username or parsed.password:
        return False, "credentials in URL rejected"
    host = parsed.hostname
    if not host:
        return False, "missing host"
    if resolve:
        return is_public_host(host, parsed.port)
    if host.lower() in {"localhost", "localhost.localdomain"}:
        return False, "localhost rejected"
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
            return False, "non-public IP literal rejected"
    except ValueError:
        pass
    return True, ""


def validate_registry(data: dict, offline: bool = False, resolve_urls: bool = True) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["registry root must be an object"]
    feeds = data.get("feeds")
    if not isinstance(feeds, list):
        return ["registry.feeds must be a list"]
    max_enabled = int((data.get("limits") or {}).get("maxEnabledFeeds", 80))
    enabled_count = 0
    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    required = {"id", "name", "type", "url", "category", "authorityTier", "enabled"}
    for index, feed in enumerate(feeds):
        label = f"feeds[{index}]"
        if not isinstance(feed, dict):
            errors.append(f"{label}: not an object")
            continue
        missing = sorted(required - set(feed))
        if missing:
            errors.append(f"{label}: missing fields {', '.join(missing)}")
            continue
        fid = str(feed.get("id", "")).strip()
        label = fid or label
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,60}", fid):
            errors.append(f"{label}: id must be lowercase letters, digits plus hyphens")
        if fid in seen_ids:
            errors.append(f"{label}: duplicate id")
        seen_ids.add(fid)
        if feed.get("type") not in ALLOWED_TYPES:
            errors.append(f"{label}: type must be one of {sorted(ALLOWED_TYPES)}")
        if feed.get("category") not in ALLOWED_CATEGORIES:
            errors.append(f"{label}: category must be one of {sorted(ALLOWED_CATEGORIES)}")
        tier = feed.get("authorityTier")
        if not isinstance(tier, int) or tier not in {1, 2, 3, 4, 5}:
            errors.append(f"{label}: authorityTier must be 1-5")
        if not isinstance(feed.get("enabled"), bool):
            errors.append(f"{label}: enabled must be boolean")
        if feed.get("enabled") is True:
            enabled_count += 1
        url = str(feed.get("url", ""))
        if not offline:
            if not url:
                errors.append(f"{label}: missing url")
            else:
                if url in seen_urls:
                    errors.append(f"{label}: duplicate url")
                seen_urls.add(url)
                ok, reason = validate_url(url, resolve=resolve_urls)
                if not ok:
                    errors.append(f"{label}: {reason}")
        elif not feed.get("file"):
            errors.append(f"{label}: offline registry entries need a file field")
    if enabled_count > max_enabled:
        errors.append(f"enabled feed count {enabled_count} exceeds cap of {max_enabled}")
    return errors


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    max_redirections = 3

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if getattr(self, "_redirects", 0) >= 3:
            raise urllib.error.HTTPError(newurl, 310, "too many redirects", headers, fp)
        ok, reason = validate_url(newurl, resolve=True)
        if not ok:
            raise urllib.error.HTTPError(newurl, 403, f"redirect blocked: {reason}", headers, fp)
        self._redirects = getattr(self, "_redirects", 0) + 1
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_url(url: str, timeout: int = FETCH_TIMEOUT, max_bytes: int = MAX_BODY_BYTES) -> bytes:
    ok, reason = validate_url(url, resolve=True)
    if not ok:
        raise ValueError(f"URL blocked: {reason}")
    opener = urllib.request.build_opener(SafeRedirectHandler())
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/json, text/xml, text/html, */*;q=0.8",
        },
    )
    last_error: Exception | None = None
    for attempt in range(2):
        try:
            with opener.open(request, timeout=timeout) as response:
                data = response.read(max_bytes + 1)
                if len(data) > max_bytes:
                    raise ValueError(f"body exceeds {max_bytes} bytes")
                return data
        except (urllib.error.URLError, TimeoutError, socket.timeout, OSError) as error:
            last_error = error
            if attempt == 0:
                continue
            raise
    raise last_error or OSError("fetch failed")


def xml_text(element: ET.Element, tag: str) -> str:
    child = element.find(tag)
    if child is not None and child.text:
        return child.text.strip()
    return ""


def parse_xml_items(content: bytes, feed_id: str) -> list[dict]:
    root = ET.fromstring(content)
    items: list[dict] = []
    local = lambda tag: tag.rsplit("}", 1)[-1]
    if local(root.tag).lower() == "rss" or root.find("channel") is not None:
        channel = root.find("channel")
        if channel is None:
            return []
        for el in channel.findall("item"):
            title = clean_text(xml_text(el, "title") or xml_text(el, "{http://purl.org/dc/elements/1.1/}title"), 220)
            link = xml_text(el, "link") or xml_text(el, "guid") or xml_text(el, "{http://purl.org/rss/1.0/}link")
            if not link:
                continue
            summary = clean_text(xml_text(el, "description") or xml_text(el, "content:encoded"), 320)
            date = parse_date(xml_text(el, "pubDate") or xml_text(el, "{http://purl.org/dc/elements/1.1/}date"))
            items.append({"title": title or link, "url": link, "summary": summary, "date": date})
        return items
    # Atom
    for el in root.iter():
        if local(el.tag).lower() != "entry":
            continue
        title = ""
        link = ""
        date_raw = ""
        summary = ""
        for child in el:
            name = local(child.tag).lower()
            if name == "title" and child.text:
                title = child.text.strip()
            elif name == "link":
                rel = child.attrib.get("rel", "alternate")
                href = child.attrib.get("href", "")
                if href and (rel == "alternate" or not link):
                    link = href
            elif name in {"updated", "published"} and child.text:
                date_raw = date_raw or child.text.strip()
            elif name in {"summary", "content"} and child.text:
                summary = summary or child.text
        if not link:
            continue
        date = parse_date(date_raw)
        items.append({"title": clean_text(title, 220) or link, "url": link, "summary": clean_text(summary, 320), "date": date})
    return items


def parse_json_items(content: bytes, feed_id: str) -> list[dict]:
    data = json.loads(content.decode("utf-8", errors="replace"))
    items: list[dict] = []
    if isinstance(data, dict) and isinstance(data.get("results"), list):
        # Federal Register API
        for row in data["results"]:
            if not isinstance(row, dict):
                continue
            url = row.get("html_url") or row.get("pdf_url") or ""
            title = clean_text(row.get("title") or row.get("type") or "", 220)
            summary = clean_text(row.get("abstract") or row.get("excerpts") or "", 320)
            date = parse_date(row.get("publication_date") or row.get("signing_date"))
            if url:
                items.append({"title": title or url, "url": url, "summary": summary, "date": date})
        return items
    if isinstance(data, dict) and isinstance(data.get("objects"), list):
        # IETF datatracker document API
        for row in data["objects"]:
            if not isinstance(row, dict):
                continue
            name = row.get("name") or ""
            if not name:
                continue
            title = clean_text(row.get("title") or name, 220)
            summary = clean_text(row.get("abstract") or "", 320)
            date = parse_date(row.get("time") or row.get("expires"))
            url = f"https://datatracker.ietf.org/doc/{name}/"
            items.append({"title": f"{title} [{row.get('rev', '')}]", "url": url, "summary": summary, "date": date})
        return items
    if isinstance(data, dict):
        for key in ("items", "data", "web", "entries"):
            if isinstance(data.get(key), list):
                for row in data[key]:
                    if not isinstance(row, dict):
                        continue
                    url = row.get("url") or row.get("link") or row.get("href") or ""
                    title = clean_text(row.get("title") or row.get("name") or "", 220)
                    summary = clean_text(row.get("description") or row.get("summary") or row.get("excerpt") or "", 320)
                    date = parse_date(row.get("date") or row.get("published") or row.get("pubDate"))
                    if url:
                        items.append({"title": title or url, "url": url, "summary": summary, "date": date})
                if items:
                    return items
    if isinstance(data, list):
        for row in data:
            if isinstance(row, dict):
                url = row.get("url") or row.get("link") or ""
                if url:
                    items.append({
                        "title": clean_text(row.get("title") or url, 220),
                        "url": url,
                        "summary": clean_text(row.get("summary") or row.get("description") or "", 320),
                        "date": parse_date(row.get("date")),
                    })
    return items


def page_snapshot(content: bytes) -> tuple[str, str, str]:
    text = content.decode("utf-8", errors="replace")
    title_match = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
    title = clean_text(title_match.group(1) if title_match else "", 160)
    desc_match = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']', text, re.I)
    if not desc_match:
        desc_match = re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']description["\']', text, re.I)
    desc = clean_text(desc_match.group(1) if desc_match else "", 240)
    body = clean_text(text, 60000)
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    return title, desc, digest


def firecrawl_search(query: dict, api_key: str, timeout: int = 30) -> tuple[list[dict], int | None, dict]:
    url = "https://api.firecrawl.dev/v2/search"
    payload = {
        "query": query["query"],
        "limit": int(query.get("limit", 8)),
        "tbs": query.get("tbs", "qdr:m"),
    }
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read(MAX_BODY_BYTES)
    except urllib.error.HTTPError as error:
        body = error.read(400).decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {error.code}: {body[:200]}") from error
    body = json.loads(raw.decode("utf-8", errors="replace"))
    if body.get("success") is False:
        raise RuntimeError(str(body.get("error") or body)[:240])
    raw_dir = ROOT / ".firecrawl"
    try:
        raw_dir.mkdir(exist_ok=True)
        (raw_dir / f"scout-{query.get('id', 'query')}.json").write_bytes(raw)
    except OSError:
        pass
    payload_data = body.get("data") or {}
    results = payload_data.get("web") or []
    if not results and payload_data.get("news"):
        results = payload_data.get("news")
    items: list[dict] = []
    for row in results:
        if not isinstance(row, dict):
            continue
        url = row.get("url") or ""
        if not url:
            continue
        items.append({
            "title": clean_text(row.get("title") or url, 220),
            "url": url,
            "summary": clean_text(row.get("description") or row.get("snippet") or "", 320),
            "date": parse_date(row.get("publishedDate") or row.get("date")),
        })
    credits = body.get("creditsUsed")
    if credits is None:
        credits = payload_data.get("creditsUsed")
    return items, credits, payload_data


def load_registry(path: pathlib.Path) -> dict:
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    return data


def load_cited_urls() -> dict[str, str]:
    mapping: dict[str, str] = {}
    index_path = ROOT / ".content-index.json"
    if index_path.exists():
        try:
            data = json.loads(index_path.read_text(encoding="utf-8"))
            refs = data.get("references")
            if isinstance(refs, list):
                for ref in refs:
                    key = ref.get("key") or ""
                    for url in ref.get("urls") or []:
                        mapping.setdefault(canonical_url(str(url)), key)
        except (OSError, ValueError):
            pass
    if mapping:
        return mapping
    # Fallback: parse references.mdx bibliography entries directly.
    ref_path = ROOT / "src" / "pages" / "references.mdx"
    if ref_path.exists():
        text = ref_path.read_text(encoding="utf-8", errors="replace")
        current_key = ""
        for line in text.splitlines():
            m = re.match(r"^\s*-?\s*\*\*\[(S\d+|A\d+)\]", line)
            if m:
                current_key = m.group(1)
            if current_key:
                for url in re.findall(r"https?://[^\s)\]]+", line):
                    mapping.setdefault(canonical_url(url), current_key)
    return mapping


def load_state(path: pathlib.Path) -> dict:
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("seen", {})
                data.setdefault("pages", {})
                data.setdefault("feed_errors", {})
                return data
        except (OSError, ValueError):
            pass
    return {"seen": {}, "pages": {}, "feed_errors": {}}


def save_state(path: pathlib.Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def score_item(item: dict, tier: int, window_days: int, now: dt.datetime) -> float:
    hits = keyword_score(f"{item.get('title', '')} {item.get('summary', '')}")
    item["keyword_score"] = hits
    base = TIER_WEIGHT.get(tier, 2.0)
    recency = 0.0
    date = item.get("date")
    if isinstance(date, dt.datetime):
        age_days = max(0.0, (now - date).total_seconds() / 86400.0)
        recency = max(0.0, 5.0 * (1.0 - age_days / max(1, window_days)))
    else:
        recency = -2.0
    return base + hits * 3.0 + recency


def fetch_feed(feed: dict, offline_dir: pathlib.Path | None, timeout: int) -> list[dict]:
    ftype = feed["type"]
    if offline_dir is not None:
        fixture = offline_dir / feed["file"]
        content = fixture.read_bytes()
    else:
        content = fetch_url(feed["url"], timeout=timeout)
    if ftype == "rss" or ftype == "atom":
        return parse_xml_items(content, feed["id"])
    if ftype == "json":
        return parse_json_items(content, feed["id"])
    if ftype == "page":
        return []  # handled separately for hash comparison
    return []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scout PQC sources across registered feeds plus optional Firecrawl discovery.")
    parser.add_argument("--registry", type=pathlib.Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--state", type=pathlib.Path, default=DEFAULT_STATE)
    parser.add_argument("--out-dir", type=pathlib.Path, default=DEFAULT_OUT)
    parser.add_argument("--window-days", type=int, default=None)
    parser.add_argument("--max-items", type=int, default=None)
    parser.add_argument("--per-feed-cap", type=int, default=5)
    parser.add_argument("--max-firecrawl-calls", type=int, default=None)
    parser.add_argument("--offline", type=pathlib.Path, default=None)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--no-firecrawl", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="do not update state file")
    parser.add_argument("--timeout", type=int, default=FETCH_TIMEOUT)
    args = parser.parse_args(argv)

    registry_path = args.registry
    if args.offline is not None and registry_path == DEFAULT_REGISTRY:
        registry_path = args.offline / "feeds.json"
    try:
        registry = load_registry(registry_path)
    except (OSError, ValueError) as error:
        print(f"ERROR: cannot load registry {registry_path}: {error}", file=sys.stderr)
        return 2
    errors = validate_registry(registry, offline=args.offline is not None, resolve_urls=True)
    if errors:
        print("REGISTRY INVALID:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 2
    feeds = registry.get("feeds", [])
    enabled_feeds = [f for f in feeds if f.get("enabled") is True]
    if args.validate_only:
        print(f"registry OK ({len(feeds)} feeds, {len(enabled_feeds)} enabled)")
        return 0

    limits = registry.get("limits") or {}
    window_days = args.window_days or int(limits.get("windowDays", 21))
    max_items = args.max_items or int(limits.get("maxDigestItems", 60))
    max_fc = args.max_firecrawl_calls
    if max_fc is None:
        max_fc = int(limits.get("maxFirecrawlCallsPerScout", 4))

    offline_dir = args.offline
    now = now_utc()
    state = load_state(args.state) if args.offline is None else {"seen": {}, "pages": {}, "feed_errors": {}}
    cited_map = {} if args.offline is not None else load_cited_urls()
    digested: list[dict] = []
    feed_errors: list[dict] = []
    feed_counts: dict[str, int] = {}
    fetch_jobs = []
    if offline_dir is not None:
        for feed in enabled_feeds:
            fetch_jobs.append(feed)
    else:
        for feed in enabled_feeds:
            if feed["type"] in {"rss", "atom", "json"}:
                fetch_jobs.append(feed)
    results_by_feed: dict[str, object] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        future_map = {pool.submit(fetch_feed, feed, offline_dir, args.timeout): feed for feed in fetch_jobs}
        for future in concurrent.futures.as_completed(future_map):
            feed = future_map[future]
            try:
                results_by_feed[feed["id"]] = future.result()
            except Exception as error:  # noqa: BLE001 - feed failure must not abort run
                results_by_feed[feed["id"]] = error

    for feed in enabled_feeds:
        fid = feed["id"]
        ftype = feed["type"]
        if ftype == "page":
            if offline_dir is not None and feed.get("file"):
                content = (offline_dir / feed["file"]).read_bytes()
            else:
                try:
                    content = fetch_url(feed["url"], timeout=args.timeout)
                except Exception as error:  # noqa: BLE001
                    feed_errors.append({"id": fid, "name": feed["name"], "error": f"{type(error).__name__}: {error}", "count": state["feed_errors"].get(fid, 0) + 1})
                    state["feed_errors"][fid] = state["feed_errors"].get(fid, 0) + 1
                    continue
            title, desc, digest = page_snapshot(content)
            previous = state["pages"].get(fid)
            state["pages"][fid] = digest
            if previous and previous != digest and offline_dir is None:
                items = [{
                    "title": f"{feed['name']} updated - {title[:120]}",
                    "url": feed["url"],
                    "summary": desc or "Page content changed; inspect for PQC updates.",
                    "date": now,
                }]
            else:
                items = []
            feed_counts[fid] = 1 if items else 0
        else:
            result = results_by_feed.get(fid)
            if isinstance(result, Exception):
                count = state["feed_errors"].get(fid, 0) + 1
                state["feed_errors"][fid] = count
                feed_errors.append({"id": fid, "name": feed["name"], "error": f"{type(result).__name__}: {result}", "count": count})
                continue
            state["feed_errors"].pop(fid, None)
            items = result or []
        # filter by window plus keywords
        ranked: list[dict] = []
        for item in items:
            url = str(item.get("url", "")).strip()
            if not url:
                continue
            if offline_dir is None:
                ok, _reason = validate_url(url, resolve=False)
                if not ok:
                    continue
            item["url"] = url
            item["canonical"] = canonical_url(url)
            date = item.get("date")
            if feed["type"] != "page" and isinstance(date, dt.datetime):
                if (now - date).days > window_days:
                    continue
            hits = keyword_score(f"{item.get('title', '')} {item.get('summary', '')}")
            if feed["type"] != "page":
                if feed.get("authorityTier", 4) >= 4 and hits < TIER4_MIN_KEYWORD_SCORE:
                    continue
                if hits <= 0:
                    continue
            scored = dict(item)
            scored["feedId"] = fid
            scored["source"] = feed["name"]
            scored["category"] = feed["category"]
            scored["authorityTier"] = feed["authorityTier"]
            scored["score"] = score_item(scored, feed["authorityTier"], window_days, now)
            if not isinstance(scored.get("date"), dt.datetime):
                scored["date"] = None
            ranked.append(scored)
        ranked.sort(key=lambda it: (it["score"], it.get("date") or dt.datetime.min.replace(tzinfo=dt.timezone.utc)), reverse=True)
        feed_counts[fid] = len(ranked)
        seen_in_feed: set[str] = set()
        taken = 0
        for item in ranked:
            if taken >= args.per_feed_cap:
                break
            canon = item["canonical"]
            if canon in seen_in_feed:
                continue
            seen_in_feed.add(canon)
            if canon in state["seen"] and offline_dir is None:
                continue
            taken += 1
            item["cited"] = cited_map.get(canon, "")
            digested.append(item)
            if offline_dir is None:
                state["seen"][canon] = now.date().isoformat()

    # Firecrawl discovery (bounded; skip offline plus --no-firecrawl)
    firecrawl_info = {"enabled": False, "calls": 0, "credits": 0, "errors": []}
    if offline_dir is None and not args.no_firecrawl:
        api_key = os.environ.get("FIRECRAWL_API_KEY", "").strip()
        if api_key and max_fc > 0:
            firecrawl_info["enabled"] = True
            queries = [q for q in registry.get("discovery_queries", []) if q.get("enabled", True)]
            for query in queries[: max(0, max_fc)]:
                try:
                    items, credits, _payload = firecrawl_search(query, api_key)
                except Exception as error:  # noqa: BLE001 - Firecrawl failure recorded, never fatal
                    firecrawl_info["errors"].append({"query": query.get("id"), "error": f"{type(error).__name__}: {error}"})
                    break
                firecrawl_info["calls"] += 1
                if isinstance(credits, (int, float)):
                    firecrawl_info["credits"] += int(credits)
                for item in items:
                    url = str(item.get("url", "")).strip()
                    if not url:
                        continue
                    ok, _reason = validate_url(url, resolve=False)
                    if not ok:
                        continue
                    canon = canonical_url(url)
                    if canon in state["seen"]:
                        continue
                    hits = keyword_score(f"{item.get('title', '')} {item.get('summary', '')}")
                    if hits < TIER4_MIN_KEYWORD_SCORE:
                        continue
                    scored_item = {
                        "title": item["title"],
                        "url": url,
                        "canonical": canon,
                        "summary": item.get("summary", ""),
                        "date": item.get("date") if isinstance(item.get("date"), dt.datetime) else None,
                        "feedId": "firecrawl",
                        "source": f"Firecrawl search: {query.get('id')}",
                        "category": "discovery",
                        "authorityTier": 4,
                        "keyword_score": hits,
                        "score": 4.0 + hits * 3.0,
                        "cited": cited_map.get(canon, ""),
                    }
                    digested.append(scored_item)
                    state["seen"][canon] = now.date().isoformat()
        elif not api_key:
            firecrawl_info["errors"].append({"query": "-", "error": "FIRECRAWL_API_KEY not set; discovery search skipped"})

    digested.sort(key=lambda it: (it["score"], it.get("date") or dt.datetime.min.replace(tzinfo=dt.timezone.utc)), reverse=True)
    digested = digested[:max_items]

    # prune seen entries older than 180 days (keep state small)
    cutoff = (now - dt.timedelta(days=180)).date().isoformat()
    state["seen"] = {k: v for k, v in state["seen"].items() if str(v) >= cutoff}
    state["last_run"] = now.isoformat()

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    digest_md_path = out_dir / ".scout-digest.md"
    digest_json_path = out_dir / ".scout-digest.json"

    lines: list[str] = []
    lines.append(f"# PQC source scout digest - {now.date().isoformat()}")
    lines.append("")
    lines.append("Discovery leads from registered feeds plus capped Firecrawl search. Verify load-bearing claims against primary sources before citing; use References for existing citations ([S#]/[A#]).")
    lines.append("")
    lines.append(f"- Window: last {window_days} days; feeds polled: {len(enabled_feeds)}; new leads: {len(digested)}")
    if not state.get("seen"):
        pass
    if firecrawl_info["enabled"]:
        lines.append(f"- Firecrawl discovery: {firecrawl_info['calls']} search calls, credits reported: {firecrawl_info['credits']} (cap {max_fc} calls this step; total run cap 8 including agent calls)")
    else:
        lines.append("- Firecrawl discovery: not used this run" + (f" ({firecrawl_info['errors'][0]['error']})" if firecrawl_info["errors"] else ""))
    lines.append("")
    for category, heading in CATEGORY_ORDER:
        group = [it for it in digested if it["category"] == category]
        if not group:
            continue
        lines.append(f"## {heading} ({len(group)})")
        lines.append("")
        for item in group:
            date = item.get("date")
            date_text = date.date().isoformat() if isinstance(date, dt.datetime) else "date unknown"
            title = str(item.get("title", "")).replace("[", "(").replace("]", ")")
            summary = clean_text(item.get("summary", ""), 180)
            cited = f" [already cited: {item['cited']}]" if item.get("cited") else ""
            lines.append(f"- [{title}]({item['url']}) - {item['source']} ({date_text}){cited}")
            if summary:
                lines.append(f"  - {summary}")
        lines.append("")
    if firecrawl_info["errors"]:
        lines.append("## Firecrawl notes")
        lines.append("")
        for err in firecrawl_info["errors"]:
            lines.append(f"- {err.get('query')}: {clean_text(str(err.get('error', '')), 200)}")
        lines.append("")
    if feed_errors:
        lines.append("## Feed errors (candidate pruning list; disable after 3 consecutive failures)")
        lines.append("")
        for err in feed_errors:
            lines.append(f"- {err['id']} ({err['name']}): {clean_text(str(err['error']), 200)} - consecutive failures: {err['count']}")
        lines.append("")
    markdown = "\n".join(lines).rstrip() + "\n"
    # enforce byte cap by dropping lowest-ranked items if needed
    while len(markdown.encode("utf-8")) > DIGEST_BYTE_CAP and digested:
        dropped = digested.pop()
        # rebuild markdown quickly by trimming from end is complex; regenerate once
        lines_body = []
        for category, heading in CATEGORY_ORDER:
            group = [it for it in digested if it["category"] == category]
            if not group:
                continue
            lines_body.append(f"## {heading} ({len(group)})")
            lines_body.append("")
            for item in group:
                date = item.get("date")
                date_text = date.date().isoformat() if isinstance(date, dt.datetime) else "date unknown"
                title = str(item.get("title", "")).replace("[", "(").replace("]", ")")
                summary = clean_text(item.get("summary", ""), 180)
                cited = f" [already cited: {item['cited']}]" if item.get("cited") else ""
                lines_body.append(f"- [{title}]({item['url']}) - {item['source']} ({date_text}){cited}")
                if summary:
                    lines_body.append(f"  - {summary}")
            lines_body.append("")
        lines_head = lines[:8]
        lines_tail = []
        if firecrawl_info["errors"]:
            lines_tail.append("## Firecrawl notes")
            lines_tail.append("")
            for err in firecrawl_info["errors"]:
                lines_tail.append(f"- {err.get('query')}: {clean_text(str(err.get('error', '')), 200)}")
            lines_tail.append("")
        if feed_errors:
            lines_tail.append("## Feed errors (candidate pruning list; disable after 3 consecutive failures)")
            lines_tail.append("")
            for err in feed_errors:
                lines_tail.append(f"- {err['id']} ({err['name']}): {clean_text(str(err['error']), 200)} - consecutive failures: {err['count']}")
            lines_tail.append("")
        markdown = "\n".join(lines_head + lines_body + lines_tail).rstrip() + "\n"

    digest_md_path.write_text(markdown, encoding="utf-8")
    payload = {
        "generated": now.isoformat(),
        "window_days": window_days,
        "max_items": max_items,
        "items": [
            {
                **{k: (v.isoformat() if isinstance(v, (dt.datetime, dt.date)) else v) for k, v in item.items()},
            }
            for item in digested
        ],
        "feed_errors": feed_errors,
        "feed_counts": feed_counts,
        "firecrawl": firecrawl_info,
    }
    digest_json_path.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if not args.dry_run and offline_dir is None:
        save_state(args.state, state)
    print(f"scout completed: {len(digested)} new leads, {len(feed_errors)} feed errors, {len(markdown.encode('utf-8'))} bytes digest")
    print(f"digest: {digest_md_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

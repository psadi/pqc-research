#!/usr/bin/env python3
"""Dedupe gate for CI: fail if new content duplicates what already exists.

Hard failures (exit 1):
- duplicate heading slugs within any single page
- duplicate bibliography [S#] keys or duplicate source URLs in References
- duplicate knowledge-graph node ids or labels, dangling edge endpoints,
  or duplicate edges (same source, target, label)

Warnings only (exit 0, printed):
- identical heading text appearing on more than one page
- a bibliography URL repeated under a different [S#] key in prose elsewhere
  is covered by the References check; cross-page heading repeats are
  sometimes legitimate (for example "Sources" sections)

Standard library only. Run after content edits, before committing.
"""
import collections
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_helpers():
    # content-index.py has a hyphen, so import it by path instead of name.
    import importlib.util

    spec = importlib.util.spec_from_file_location("content_index", ROOT / "scripts" / "content-index.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    helpers = load_helpers()
    errors: list[str] = []
    warnings: list[str] = []

    page_files = {
        "Home": ROOT / "src/pages/index.mdx",
        "Industry Guide": ROOT / "src/pages/guide.mdx",
        "Evidence Analysis": ROOT / "post-quantum-cryptography-analysis.md",
        "References": ROOT / "src/pages/references.mdx",
    }
    heading_text_pages: dict[str, list[str]] = collections.defaultdict(list)
    for page, path in page_files.items():
        headings = helpers.headings_of(path)
        slug_counts = collections.Counter(h["slug"] for h in headings)
        for slug, n in slug_counts.items():
            if n > 1:
                errors.append(f"{page}: duplicate heading slug '{slug}' x{n} in {path.relative_to(ROOT)}")
        title_counts = collections.Counter(h["title"].lower() for h in headings)
        for title, n in title_counts.items():
            if n > 1:
                errors.append(f"{page}: duplicate heading title '{title}' x{n} in {path.relative_to(ROOT)}")
        for h in headings:
            if h["depth"] >= 2:
                heading_text_pages[h["title"].lower()].append(page)
    for title, pages in heading_text_pages.items():
        uniq = sorted(set(pages))
        if len(uniq) > 1:
            warnings.append(f"heading '{title}' appears on multiple pages: {', '.join(uniq)}")

    refs = helpers.references_of(ROOT / "src/pages/references.mdx")
    key_counts = collections.Counter(r["key"] for r in refs)
    for key, n in key_counts.items():
        if n > 1:
            errors.append(f"References: duplicate bibliography key {key} x{n}")
    url_owners: dict[str, list[str]] = collections.defaultdict(list)
    for r in refs:
        for u in r["urls"]:
            url_owners[u.rstrip("/")].append(r["key"])
    for url, keys in url_owners.items():
        uniq = sorted(set(keys))
        if len(uniq) > 1:
            errors.append(f"References: source URL reused under multiple keys {uniq}: {url}")

    # llms.txt carries human-maintained bibliography ranges; keep them
    # pinned to the real key maxima so the ranges cannot drift silently.
    def _key_num(key: str) -> int:
        digits = "".join(ch for ch in key if ch.isdigit())
        return int(digits) if digits else 0

    max_s = max((_key_num(r["key"]) for r in refs if r["key"].startswith("S")), default=0)
    max_a = max((_key_num(r["key"]) for r in refs if r["key"].startswith("A")), default=0)
    llms_text = (ROOT / "public/llms.txt").read_text(encoding="utf-8")
    for want in (f"[S1]-[S{max_s}]", f"[A1]-[A{max_a}]"):
        if want not in llms_text:
            errors.append(f"llms.txt: bibliography range '{want}' missing or stale")

    graph_path = ROOT / "src/data/graph.json"
    if graph_path.exists():
        graph = json.loads(graph_path.read_text(encoding="utf-8"))
        nodes = graph.get("nodes", [])
        id_counts = collections.Counter(n["id"] for n in nodes)
        for nid, n in id_counts.items():
            if n > 1:
                errors.append(f"graph: duplicate node id '{nid}' x{n}")
        label_counts = collections.Counter(re.sub(r"\s+", " ", n["label"].lower().strip()) for n in nodes)
        for label, n in label_counts.items():
            if n > 1:
                errors.append(f"graph: duplicate node label '{label}' x{n}")
        ids = {n["id"] for n in nodes}
        edge_keys = collections.Counter()
        for e in graph.get("edges", []):
            if e["source"] not in ids or e["target"] not in ids:
                errors.append(f"graph: dangling edge {e['source']} -> {e['target']}")
            edge_keys[(e["source"], e["target"], e["label"])] += 1
        for (s, t, label), n in edge_keys.items():
            if n > 1:
                errors.append(f"graph: duplicate edge {s} -> {t} ({label}) x{n}")

    for w in warnings:
        print(f"WARN: {w}")
    if errors:
        print("DEDUPE CHECK FAILED:")
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    print(f"dedupe check OK ({len(refs)} references, graph and headings unique)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

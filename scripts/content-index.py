#!/usr/bin/env python3
"""Build a machine-readable inventory of everything the site already contains.

CI agents must consult this index before writing new content, so updates
reuse existing sections, sources, and graph nodes instead of duplicating
them. Output defaults to .content-index.json (gitignored scratch state).

Inventory: page headings (with slugs), bibliography [S#] keys + source
URLs, knowledge-graph node ids/labels/types, graph edges, PDF editions.
Standard library only.
"""
import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Single page registry shared with the Astro build (src/data/pages.json):
# nav links, search index, this indexer plus the dedupe checker all read it.
PAGES = [
    (e["page"], e["route"], e["path"])
    for e in json.loads((ROOT / "src/data/pages.json").read_text(encoding="utf-8"))
    if e.get("page") and e.get("path")
]


# Parity port of src/lib/headings.ts (cleanHeadingText + createSlugifier).
# The checker runs offline in Python, so the regex chain is mirrored here -
# keep the two implementations in sync when either changes.
def clean_heading(text: str) -> str:
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[*_`~#>]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def create_slugifier():
    seen = {}

    def slugify(text: str) -> str:
        base = clean_heading(text).lower()
        base = re.sub(r"[^\w\s-]", "", base)
        base = re.sub(r"\s+", "-", base)
        n = seen.get(base, 0)
        seen[base] = n + 1
        return base if n == 0 else f"{base}-{n}"

    return slugify


def headings_of(path: pathlib.Path):
    if not path.exists():
        return []
    slugify = create_slugifier()
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(#{1,3})\s+(.+?)\s*$", line)
        if m:
            title = clean_heading(m.group(2))
            out.append({"depth": len(m.group(1)), "title": title, "slug": slugify(m.group(2))})
    return out


def references_of(path: pathlib.Path):
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    # Entry headers open with a bold marker (**[S22] ...). Plain
    # cross-references ("Same source as [S12]"), timeline citations
    # plus the frontmatter range carry no leading **, so they do not
    # start entries. Finding markers anywhere in the text also
    # catches packed entries mid-line (S22-S28 share one bullet),
    # which the old line-start anchor missed.
    markers = list(re.finditer(r"\*\*\[((?:S|A)\d+)\]", text))
    items = []
    for i, m in enumerate(markers):
        start = m.end()
        end = markers[i + 1].start() if i + 1 < len(markers) else len(text)
        # Stop at the next heading or line-start bold bullet (for
        # example the unkeyed Further reading list after [A51]),
        # matching the old parser boundary for non-packed entries.
        boundary = re.search(r"(?m)^(?:#{1,3}\s|-\s+\*\*\[)", text[start:end])
        if boundary:
            end = start + boundary.start()
        body = re.sub(r"\s+", " ", text[start:end]).strip()
        # Exclude ] so a Markdown link [url](url) yields the URL
        # itself (twice) instead of one merged url](url token.
        urls = re.findall(r"https?://[^\s)\]]+", body)
        items.append({"key": m.group(1), "title": body[:120], "urls": urls})
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=".content-index.json")
    args = ap.parse_args()

    pages = []
    for name, route, rel in PAGES:
        pages.append(
            {
                "page": name,
                "route": route,
                "headings": headings_of(ROOT / rel),
            }
        )

    graph_path = ROOT / "src/data/graph.json"
    graph = json.loads(graph_path.read_text(encoding="utf-8")) if graph_path.exists() else {"nodes": [], "edges": []}
    pdfs = sorted(p.name for p in (ROOT / "public").glob("*.pdf")) if (ROOT / "public").exists() else []

    index = {
        "generated_from": "scripts/content-index.py",
        "pages": pages,
        "references": references_of(ROOT / "src/pages/references.mdx"),
        "graph_nodes": [
            {"id": n["id"], "label": n["label"], "type": n["type"]} for n in graph.get("nodes", [])
        ],
        "graph_edges": graph.get("edges", []),
        "pdfs": pdfs,
    }
    out = pathlib.Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    out.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"content index: {out} | pages={len(pages)} "
        f"headings={sum(len(p['headings']) for p in pages)} "
        f"references={len(index['references'])} "
        f"graph_nodes={len(index['graph_nodes'])} graph_edges={len(index['graph_edges'])} pdfs={len(pdfs)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

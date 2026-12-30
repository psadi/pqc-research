#!/usr/bin/env python3
"""Post-build smoke checks for dist/ plus the public/ PDFs.

Run after the site build plus the PDF build, in the order used by
the repo tasks: npm run build, then mise run pdf.

Each check prints one PASS or FAIL line with detail. Exit status is
1 when any check fails, else 0. Exit status 2 is not used here.

Lane dependency: dist/about/index.html, dist/changelog/index.html
plus dist/rss.xml come from a parallel lane. Until that lane lands
plus a rebuild runs, those three route checks FAIL with a
lane-pending note in the detail text. Every other check must pass.
Re-run this script after integration of that lane.

PDF page counts prefer pdfinfo (via shutil.which) when available.
Fallbacks search the raw bytes for /Count values, then zlib streams
in the file. The method used is printed with each page count.

Standard library only.
"""

import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PUBLIC = ROOT / "public"
SRC_GRAPH = ROOT / "src" / "data" / "graph.json"

ROUTES = [
    ("dist/index.html", False),
    ("dist/learn/index.html", False),
    ("dist/roles/index.html", False),
    ("dist/roles/engineers/index.html", False),
    ("dist/roles/security/index.html", False),
    ("dist/roles/network/index.html", False),
    ("dist/roles/infrastructure/index.html", False),
    ("dist/roles/leadership/index.html", False),
    ("dist/guide/index.html", False),
    ("dist/analysis/index.html", False),
    ("dist/references/index.html", False),
    ("dist/ecosystem/index.html", False),
    ("dist/graph/index.html", False),
    ("dist/sources.json", False),
    ("dist/about/index.html", True),
    ("dist/changelog/index.html", True),
    ("dist/rss.xml", True),
]

PDFS = [
    ("post-quantum-cryptography-industry-guide.pdf", 15),
    ("post-quantum-cryptography-executive-brief.pdf", 2),
    ("post-quantum-cryptography-analysis.pdf", 10),
]

RESULTS = []


def report(ok, name, detail):
    label = "PASS" if ok else "FAIL"
    RESULTS.append((ok, name, detail))
    print(f"{label}: {name} - {detail}")


def load_json(path):
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, "missing file"
    except OSError as error:
        return None, f"unreadable file: {error}"
    try:
        return json.loads(text), ""
    except json.JSONDecodeError as error:
        return None, f"invalid JSON: {error}"


def check_search_index():
    path = DIST / "search-index.json"
    data, error = load_json(path)
    if error:
        report(False, "dist/search-index.json", error)
        return
    if not isinstance(data, list):
        report(False, "dist/search-index.json", f"expected a list, got {type(data).__name__}")
        return
    report(len(data) >= 50, "dist/search-index.json", f"list with {len(data)} entries (minimum 50)")
    urls = {item.get("url", "") for item in data if isinstance(item, dict)}
    for anchor in ("/guide/#3-the-new-algorithms-in-plain-words", "/about/#privacy-plus-analytics"):
        report(any(u.endswith(anchor) for u in urls), "dist/search-index.json slugs", f"entry url ending {anchor}")


def check_graph():
    dist_data, dist_error = load_json(DIST / "graph.json")
    src_data, src_error = load_json(SRC_GRAPH)
    if dist_error or src_error:
        detail_parts = []
        if dist_error:
            detail_parts.append(f"dist/graph.json: {dist_error}")
        if src_error:
            detail_parts.append(f"src/data/graph.json: {src_error}")
        report(False, "graph node plus edge counts", "; ".join(detail_parts))
        report(False, "graph edge endpoints", "not checked - graph JSON failed to load")
        return
    if not isinstance(dist_data, dict) or not isinstance(src_data, dict):
        report(False, "graph node plus edge counts", "expected an object with nodes plus edges in both files")
        report(False, "graph edge endpoints", "not checked - unexpected graph shape")
        return
    dist_nodes = dist_data.get("nodes", [])
    dist_edges = dist_data.get("edges", [])
    src_nodes = src_data.get("nodes", [])
    src_edges = src_data.get("edges", [])
    if not all(isinstance(item, list) for item in (dist_nodes, dist_edges, src_nodes, src_edges)):
        report(False, "graph node plus edge counts", "nodes plus edges must be lists in both files")
        report(False, "graph edge endpoints", "not checked - unexpected graph shape")
        return
    counts_ok = len(dist_nodes) == len(src_nodes) and len(dist_edges) == len(src_edges)
    report(
        counts_ok,
        "graph node plus edge counts",
        f"dist has {len(dist_nodes)} nodes plus {len(dist_edges)} edges; "
        f"src/data/graph.json has {len(src_nodes)} nodes plus {len(src_edges)} edges",
    )
    node_ids = {
        node.get("id")
        for node in dist_nodes
        if isinstance(node, dict) and isinstance(node.get("id"), str)
    }
    dangling = []
    for edge in dist_edges:
        if not isinstance(edge, dict):
            dangling.append(f"non-object edge: {edge!r}")
            continue
        for key in ("source", "target"):
            endpoint = edge.get(key)
            if endpoint not in node_ids:
                dangling.append(f"{edge.get('source')!r} -> {edge.get('target')!r} (bad {key}: {endpoint!r})")
    if dangling:
        shown = "; ".join(dangling[:5])
        suffix = f" plus {len(dangling) - 5} more" if len(dangling) > 5 else ""
        report(False, "graph edge endpoints", f"{len(dangling)} dangling endpoint(s): {shown}{suffix}")
    else:
        report(
            True,
            "graph edge endpoints",
            f"all endpoints of {len(dist_edges)} edges exist in {len(node_ids)} dist node ids",
        )


def check_nonempty_file(relative_path):
    path = ROOT / relative_path
    if not path.is_file():
        report(False, relative_path, "missing file")
        return
    size = path.stat().st_size
    report(size > 0, relative_path, f"exists with {size} bytes")


def check_routes():
    for relative_path, lane_pending in ROUTES:
        path = ROOT / relative_path
        if not path.is_file():
            detail = "missing file"
            if lane_pending:
                detail += " (lane-pending: parallel about/changelog/rss lane)"
            report(False, f"route {relative_path}", detail)
            continue
        size = path.stat().st_size
        report(size > 0, f"route {relative_path}", f"exists with {size} bytes")


def pdf_page_count(path, data):
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        try:
            completed = subprocess.run(
                [pdfinfo, str(path)],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            match = re.search(r"^Pages:\s+(\d+)\s*$", completed.stdout, re.MULTILINE)
            if completed.returncode == 0 and match:
                return int(match.group(1)), "pdfinfo"
        except (OSError, subprocess.SubprocessError):
            pass
    raw_counts = [int(value) for value in re.findall(rb"/Count\s+(\d+)", data)]
    if raw_counts:
        return max(raw_counts), "regex /Count max on raw bytes"
    stream_counts = []
    for match in re.finditer(rb"stream\r?\n(.*?)endstream", data, re.DOTALL):
        payload = match.group(1)
        for candidate in (payload, payload.rstrip(b"\r\n")):
            try:
                decoded = zlib.decompress(candidate)
            except zlib.error:
                continue
            stream_counts.extend(int(value) for value in re.findall(rb"/Count\s+(\d+)", decoded))
            break
    if stream_counts:
        return max(stream_counts), "regex /Count max on zlib-decoded streams"
    return None, "unparseable - no pdfinfo result plus no /Count found in raw or decoded bytes"


def check_pdfs():
    for filename, minimum_pages in PDFS:
        path = PUBLIC / filename
        label = f"public/{filename}"
        if not path.is_file():
            report(False, label, "missing file (size plus %PDF- magic unchecked)")
            report(False, f"{label} page count", f"missing file (minimum {minimum_pages})")
            continue
        data = path.read_bytes()
        size = len(data)
        magic = data[:5]
        magic_ok = magic == b"%PDF-"
        ok = size > 10000 and magic_ok
        report(
            ok,
            label,
            f"{size} bytes (must exceed 10000), magic {magic!r} (must be b'%PDF-')",
        )
        pages, method = pdf_page_count(path, data)
        if pages is None:
            report(False, f"{label} page count", f"{method} (minimum {minimum_pages})")
        else:
            report(
                pages >= minimum_pages,
                f"{label} page count",
                f"{pages} pages via {method} (minimum {minimum_pages})",
            )


def check_og_image():
    path = DIST / "og-image.png"
    name = "dist/og-image.png"
    if not path.is_file():
        report(False, name, "missing file")
        return
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) < 24:
        report(False, name, f"truncated PNG header ({len(header)} bytes, need 24)")
        return
    width, height = struct.unpack(">II", header[16:24])
    signature_ok = header[:8] == b"\x89PNG\r\n\x1a\n"
    ok = signature_ok and (width, height) == (1200, 630)
    report(
        ok,
        name,
        f"{width}x{height} from PNG IHDR bytes 16:24 (expected 1200x630), PNG signature ok={signature_ok}",
    )


def main():
    parser = argparse.ArgumentParser(description="Run post-build smoke checks on dist/ plus public/ PDFs.")
    parser.parse_args()
    check_search_index()
    check_graph()
    check_nonempty_file("dist/sitemap-index.xml")
    check_nonempty_file("dist/llms.txt")
    check_routes()
    check_pdfs()
    check_og_image()
    passed = sum(1 for ok, _name, _detail in RESULTS if ok)
    failed = [(name, detail) for ok, name, detail in RESULTS if not ok]
    print(f"SUMMARY: {passed} PASS, {len(failed)} FAIL")
    if failed:
        print("Failed checks:")
        for name, detail in failed:
            print(f"  FAIL {name} - {detail}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

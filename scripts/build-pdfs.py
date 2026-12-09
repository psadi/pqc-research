#!/usr/bin/env python3
"""Build every PDF edition of the PQC research into public/ (site-served copies only).

Editions:
  1. Industry Guide        pdf-source/pqc-industry-guide.html
  2. Executive Brief       pdf-source/executive-brief.html
  3. Evidence Analysis     post-quantum-cryptography-analysis.md
                           (rendered from Markdown)

Requirements: requirements.txt (mise run pdf installs it).
On CI runners also install libpango + fonts-dejavu-core (see workflow).
"""
import pathlib
import markdown
from weasyprint import HTML

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
PUBLIC.mkdir(exist_ok=True)

GUIDE_PDF = "post-quantum-cryptography-industry-guide.pdf"
BRIEF_PDF = "post-quantum-cryptography-executive-brief.pdf"
ANALYSIS_PDF = "post-quantum-cryptography-analysis.pdf"


def build_from_html(source: pathlib.Path, out_name: str) -> pathlib.Path:
    out = PUBLIC / out_name
    HTML(filename=str(source)).write_pdf(str(out))
    print(f"built {out_name} ({out.stat().st_size // 1024} KB)")
    return out


GUIDE_EXTRA_CSS = """
.video-card { border: 0.8pt solid #c9d6e2; border-radius: 2.5mm; padding: 4mm; margin: 4mm 0; page-break-inside: avoid; }
.video-card img { max-width: 38mm; }
.fig svg { width: 100%; }
"""


def build_guide_pdf() -> pathlib.Path:
    """Generate the guide PDF from the built MDX page (dist/guide/index.html).

    The brief PDF stays hand-authored HTML; the guide body now comes from the
    same rendered markup as the website, so web plus PDF parity is automatic.
    Run `npm run build` first (mise run pdf does this). The template file
    pdf-source/pqc-industry-guide.html supplies only the print CSS plus cover.
    """
    import re

    dist_page = ROOT / "dist" / "guide" / "index.html"
    if not dist_page.exists():
        raise SystemExit("dist/guide/index.html missing - run `npm run build` first (mise run pdf does).")
    template = (ROOT / "pdf-source" / "pqc-industry-guide.html").read_text(encoding="utf-8")
    css = re.search(r"<style>(.*?)</style>", template, re.S).group(1)
    cover_start = template.index('<div class="cover">')
    cover_end = template.index("<h2>Contents</h2>") if "<h2>Contents</h2>" in template else template.index("</body>")
    cover = template[cover_start:cover_end].rstrip()

    page = dist_page.read_text(encoding="utf-8")
    main = re.search(r"<main>(.*?)</main>", page, re.S).group(1)
    # Drop web-only chrome that lives inside <main>: breadcrumb plus mobile TOC.
    main = re.sub(r'<nav class="crumbs".*?</nav>', "", main, flags=re.S)
    main = re.sub(r'<details class="toc-mobile".*?</details>', "", main, flags=re.S)
    main = re.sub(r"<script.*?</script>", "", main, flags=re.S)

    toc_items = "".join(
        f"<li>{re.sub(r'^\d+\.\s*', '', re.sub(r'<[^>]+>', '', h).strip())}</li>"
        for h in re.findall(r"<h2[^>]*>(.*?)</h2>", main, re.S)
    )
    contents = f"<h2>Contents</h2><ol>{toc_items}</ol>"

    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Post-Quantum Cryptography: A Plain-Language Guide for Industry</title>
<style>{css}{GUIDE_EXTRA_CSS}</style></head><body>
{cover}
{contents}
{main}
</body></html>"""
    out = PUBLIC / GUIDE_PDF
    HTML(string=doc, base_url=str(ROOT / "dist")).write_pdf(str(out))
    print(f"built {GUIDE_PDF} ({out.stat().st_size // 1024} KB)")
    return out


ANALYSIS_CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm;
  @bottom-left { content: "PQC - Readiness, Where We Are - Evidence Analysis"; font-size: 8pt; color: #61748a; }
  @bottom-right { content: "Page " counter(page) " of " counter(pages); font-size: 8pt; color: #61748a; } }
body { font-family: "DejaVu Sans", sans-serif; font-size: 9.6pt; line-height: 1.5; color: #1c1e22; }
h1 { font-size: 22pt; color: #15171a; border-bottom: 3px solid #8db4d0; padding-bottom: 8pt; }
h2 { font-size: 14pt; color: #15171a; margin-top: 18pt; }
h3 { font-size: 11.5pt; color: #3d6e96; }
a { color: #3d6e96; text-decoration: none; word-break: break-all; }
table { border-collapse: collapse; width: 100%; margin: 10pt 0 14pt; font-size: 8.8pt; }
th { background: #1c1e22; color: #eceff3; text-align: left; padding: 6pt 8pt; }
td { border-bottom: 1px solid #d2d6dc; padding: 6pt 8pt; vertical-align: top; }
tr:nth-child(even) td { background: #eef1f4; }
code { background: #eef1f4; padding: 1pt 4pt; border-radius: 3pt; font-size: 8.6pt; }
pre { background: #15171a; color: #d2d6dc; padding: 10pt; border-radius: 6pt; overflow-x: auto; }
pre code { background: transparent; color: inherit; }
blockquote { border-left: 3pt solid #8db4d0; margin-left: 0; padding-left: 10pt; color: #3a4149; }
.cover { background: #15171a; color: #eceff3; border-radius: 10pt; padding: 22pt 20pt; margin-bottom: 16pt; }
.cover .kicker { color: #8db4d0; letter-spacing: 2pt; font-size: 9pt; text-transform: uppercase; }
"""


def build_analysis_pdf() -> pathlib.Path:
    md_text = (ROOT / "post-quantum-cryptography-analysis.md").read_text(encoding="utf-8")
    body_html = markdown.markdown(
        md_text, extensions=["tables", "toc", "fenced_code", "sane_lists"]
    )
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Evidence Analysis - Has RSA Been Broken?</title>
<style>{ANALYSIS_CSS}</style></head><body>
<div class="cover"><div class="kicker">PQC - Readiness, Where We Are · Evidence Analysis</div>
<h1 style="color:#eceff3;border:none;margin-bottom:2pt">Has RSA Been Broken?</h1>
<p style="color:#a8c6d4;margin:0">Claim-by-claim fact check of the December 2026 RSA scare, with primary sources.</p></div>
{body_html}
</body></html>"""
    out = PUBLIC / ANALYSIS_PDF
    HTML(string=doc).write_pdf(str(out))
    print(f"built {ANALYSIS_PDF} ({out.stat().st_size // 1024} KB)")
    return out


if __name__ == "__main__":
    build_guide_pdf()
    build_from_html(ROOT / "pdf-source" / "executive-brief.html", BRIEF_PDF)
    build_analysis_pdf()
    print("All PDF editions built into public/.")

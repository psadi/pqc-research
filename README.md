# Post-Quantum Cryptography — Industry Guide, Videos and Evidence Analysis

A vendor-neutral, fully referenced blog/site answering three questions:

1. **Has RSA been broken?** (No — with the evidence trail.)
2. **What happened in December 2026** with Anthropic/OpenAI, the NSA/CISA warning, and NIST's response — including the garbled “Anthropic stopped the harness” claim?
3. **How does industry enable PQC** — algorithms (ML-KEM, ML-DSA, SLH-DSA, HQC, FN-DSA), products, network security, and security at every layer (application → transport (TLS/SSH) → network/VPN (IPsec) → PKI → OS/kernel → hardware/firmware)?

## Read / download

- **Industry guide (MDX site):** `src/pages/guide.mdx` → live route `/guide/`
- **PDF source (print HTML):** `pdf-source/pqc-industry-guide.html` (kept in sync with the MDX guide)
- **Industry guide (PDF, 18 pp.):** `post-quantum-cryptography-industry-guide.pdf`
- **Evidence analysis (Markdown):** `post-quantum-cryptography-analysis.md`
- **Watch section:** annotated YouTube videos (Fireship and others) inside the guide, each with “good for / careful” notes and primary-source links.

## Key sources (see guide bibliography [S1]–[S28] for full links)

- NIST PQC hub and FIPS 203/204/205 — https://www.nist.gov/pqc
- NSA/CISA/ONCD joint statement (2 Dec 2026) and NSA advisory PP-26-4956
- NIST statement on recent research (3 Dec 2026)
- Anthropic/OpenAI joint statements (2 & 5 Dec 2026)
- Google Cloud, “Moving to post-quantum cryptography” (4 Dec 2026)
- Palo Alto Networks Cyberpedia, “What Are NIST PQC Standards?”
- Zscaler Zpedia, blogs, and white paper on PQC challenges/opportunities (visibility logging, inline hybrid inspection, IPsec PPK)
- IETF RFC 10024 (hybrid TLS 1.3), RFC 8784 (IKEv2 PPK), RFC 9980 (OpenPGP)

## Site structure (Astro + MDX)

Chosen over Jekyll (dated themes, Ruby toolchain) and over plain HTML/Markdown
(no components): MDX lets the prose use React-style components for callouts,
video cards with thumbnails, and SVG figures — the best-looking output for a
static blog, deployed to GitHub Pages with no server.

- `src/pages/index.mdx` — landing page (cards + featured videos)
- `src/pages/guide.mdx` — the industry guide post (components: `Callout`, `VideoCard`, `LayerStack`, `HandshakeSizes`, `Roadmap`, `Timeline`)
- `src/pages/analysis.astro` — imports `post-quantum-cryptography-analysis.md`, derives TOC headings from its `##`/`###` lines at build time (so the scroll-spy sidebar works), and renders it with the same styles
- `src/layouts/BaseLayout.astro` — header/nav/footer + global CSS
- `src/components/` — MDX components (callouts, video cards, extracted SVG figures)
- `public/` — static assets copied verbatim (the PDF lives here)

Local development:

```bash
npm install   # once (Node 22+)
npm run dev   # http://localhost:4321/pqs-research/
npm run build # production build into dist/
```

## Publishing

Astro static build deployed to GitHub Pages via Actions. (A GitLab Pages
alternative is also included — `.gitlab-ci.yml` — but the live site uses GitHub.)

### Option A — GitHub Pages (recommended)

1. Create a public repo (e.g. `pqs-research`) and push this folder to `main`.
2. Repo **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. The included workflow (`.github/workflows/pages.yml`, Astro build → `./dist`) deploys on every push to `main`.
4. Site URL: `https://<user>.github.io/<repo>/` (add a custom domain later if wanted).

### Option B — GitLab Pages

1. Create a public GitLab project and push this folder (project slug becomes the URL path).
2. The included `.gitlab-ci.yml` `pages` job runs `npm ci && npm run build` and publishes `dist/` on the default branch.
3. Site URL: `https://<user>.gitlab.io/<project>/`.

### Option C — General blog platforms (Medium, dev.to, Hashnode, Ghost, WordPress)

Good for audience/discovery and comments, but weaker for this content: long reference tables, SVG diagrams, and a downloadable PDF are first-class here, while blog platforms compress or strip them and lock your archive to their platform. Recommended pattern if you want both: **publish canonical on GitHub/GitLab Pages, cross-post an excerpt on a blog platform linking back.**

## Maintenance

- Re-render the PDF after editing the print source:
  `python3 -m weasyprint pdf-source/pqc-industry-guide.html post-quantum-cryptography-industry-guide.pdf`
  then copy it into `public/` so the site serves the new version:
  `cp post-quantum-cryptography-industry-guide.pdf public/`
- Keep `src/pages/guide.mdx` and `pdf-source/pqc-industry-guide.html` in sync (same sections, tables, diagrams, videos).
- Keep video annotations current: replace dated qubit-count claims with the companion analysis (§3).
- Track NIST's promised revised deprecation timeline (announced 3 Dec 2026) and FIPS 206 (FN-DSA) / FIPS 207 (HQC) publication.

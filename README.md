# Post-Quantum Cryptography — Industry Guide, Videos and Evidence Analysis

A vendor-neutral, fully referenced blog/site answering three questions:

1. **Has RSA been broken?** (No — with the evidence trail.)
2. **What happened in December 2026** with Anthropic/OpenAI, the NSA/CISA warning, and NIST's response — including the garbled “Anthropic stopped the harness” claim?
3. **How does industry enable PQC** — algorithms (ML-KEM, ML-DSA, SLH-DSA, HQC, FN-DSA), products, network security, and security at every layer (application → transport (TLS/SSH) → network/VPN (IPsec) → PKI → OS/kernel → hardware/firmware)?

## Read / download

- **Industry guide (HTML):** `pqc-industry-guide.html`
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

## Publishing

Static site — no build step. Two ready-made options are included; use one:

### Option A — GitHub Pages (recommended)

1. Create a public repo (e.g. `pqs-research`) and push this folder to `main`.
2. Repo **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. The included workflow (`.github/workflows/pages.yml`) deploys on every push to `main`.
4. Site URL: `https://<user>.github.io/<repo>/` (add a custom domain later if wanted).

### Option B — GitLab Pages

1. Create a public GitLab project and push this folder (project slug becomes the URL path).
2. The included `.gitlab-ci.yml` `pages` job copies the site into `public/` on the default branch.
3. Site URL: `https://<user>.gitlab.io/<project>/`.

### Option C — General blog platforms (Medium, dev.to, Hashnode, Ghost, WordPress)

Good for audience/discovery and comments, but weaker for this content: long reference tables, SVG diagrams, and a downloadable PDF are first-class here, while blog platforms compress or strip them and lock your archive to their platform. Recommended pattern if you want both: **publish canonical on GitHub/GitLab Pages, cross-post an excerpt on a blog platform linking back.**

## Maintenance

- Re-render the PDF after editing the HTML:
  `python3 -m weasyprint pqc-industry-guide.html post-quantum-cryptography-industry-guide.pdf`
- Keep video annotations current: replace dated qubit-count claims with the companion analysis (§3).
- Track NIST's promised revised deprecation timeline (announced 3 Dec 2026) and FIPS 206 (FN-DSA) / FIPS 207 (HQC) publication.

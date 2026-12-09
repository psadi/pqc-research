# Post-Quantum Cryptography - Industry Guide, Videos and Evidence Analysis

A vendor-neutral, fully referenced blog/site answering three questions:

1. **Has RSA been broken?** (No - with the evidence trail.)
2. **What happened in December 2026** with Anthropic/OpenAI, the NSA/CISA warning, NIST's response - including the garbled “Anthropic stopped the harness” claim?
3. **How does industry enable PQC** - algorithms (ML-KEM, ML-DSA, SLH-DSA, HQC, FN-DSA), products, network security, security at every layer (application → transport (TLS/SSH) → network/VPN (IPsec) → PKI → OS/kernel → hardware/firmware)?

## Read / download

- **Industry guide (MDX site):** `src/pages/guide.mdx` → live route `/guide/`
- **PDF source (print HTML):** `pdf-source/pqc-industry-guide.html` (kept in sync with the MDX guide)
- **Industry guide (PDF, 18 pp.):** `post-quantum-cryptography-industry-guide.pdf`
- **Evidence analysis (Markdown):** `post-quantum-cryptography-analysis.md`
- **Watch section:** annotated YouTube videos (Fireship and others) inside the guide, each with “good for / careful” notes and primary-source links.

## Key sources (see guide bibliography [S1]–[S28] for full links)

- NIST PQC hub and FIPS 203/204/205 - https://www.nist.gov/pqc
- NSA/CISA/ONCD joint statement (2 Dec 2026) and NSA advisory PP-26-4956
- NIST statement on recent research (3 Dec 2026)
- Anthropic/OpenAI joint statements (2 & 5 Dec 2026)
- Google Cloud, “Moving to post-quantum cryptography” (4 Dec 2026)
- Palo Alto Networks Cyberpedia, “What Are NIST PQC Standards?”
- Zscaler Zpedia, blogs, white paper on PQC challenges/opportunities (visibility logging, inline hybrid inspection, IPsec PPK)
- IETF RFC 10024 (hybrid TLS 1.3), RFC 8784 (IKEv2 PPK), RFC 9980 (OpenPGP)

## Site structure (Astro + MDX)

Chosen over Jekyll (dated themes, Ruby toolchain) and over plain HTML/Markdown
(no components): MDX lets the prose use React-style components for callouts,
video cards with thumbnails, SVG figures - the best-looking output for a
static blog, deployed to GitHub Pages with no server.

- `src/pages/index.mdx` - landing page (cards + featured videos)
- `src/pages/guide.mdx` - the industry guide post (components: `Callout`, `VideoCard`, `LayerStack`, `HandshakeSizes`, `Roadmap`, `Timeline`)
- `src/pages/analysis.astro` - imports `post-quantum-cryptography-analysis.md`, derives TOC headings from its `##`/`###` lines at build time (so the scroll-spy sidebar works), renders it with the same styles
- `src/layouts/BaseLayout.astro` - header/nav/footer + global CSS
- `src/components/` - MDX components (callouts, video cards, extracted SVG figures)
- `public/` - static assets copied verbatim (the PDF lives here)

Local development:

```bash
mise install    # pinned tools: node 22 + opencode 2.4.6 (mise.toml)
mise run dev    # http://localhost:4321/pqc-research/
mise run build  # production build into dist/
mise run pdf    # rebuild all three PDF editions
mise run check  # build + style greps (AGENTS.md rules)
```

Without mise, `npm install && npm run dev/build` works the same (Node 22+).
Tool versions for the whole SDLC (local + CI) are pinned in `mise.toml`;
the agentic workflow installs them with `jdx/mise-action`.

## Publishing

Astro static build deployed to GitHub Pages via Actions. (A GitLab Pages
alternative is also included - `.gitlab-ci.yml` - but the live site uses GitHub.)

### Option A - GitHub Pages (recommended)

1. Create a public repo (e.g. `pqc-research`) and push this folder to `main`.
2. Repo **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. The included workflow (`.github/workflows/pages.yml`, Astro build → `./dist`) deploys on every push to `main`.
4. Site URL: `https://<user>.github.io/<repo>/` (add a custom domain later if wanted).

### Option B - GitLab Pages

1. Create a public GitLab project and push this folder (project slug becomes the URL path).
2. The included `.gitlab-ci.yml` `pages` job runs `npm ci && npm run build` and publishes `dist/` on the default branch.
3. Site URL: `https://<user>.gitlab.io/<project>/`.

### Option C - General blog platforms (Medium, dev.to, Hashnode, Ghost, WordPress)

Good for audience/discovery and comments, but weaker for this content: long reference tables, SVG diagrams, a downloadable PDF are first-class here, while blog platforms compress or strip them and lock your archive to their platform. Recommended pattern if you want both: **publish canonical on GitHub/GitLab Pages, cross-post an excerpt on a blog platform linking back.**

## Agentic updates (OpenCode in CI)

Workflow: `.github/workflows/agentic-update.yml` — an agent researches the
latest PQC market developments, edits the MDX pages, validates the build,
regenerates the PDFs, and pushes the validated result **directly to
`main`** (public docs collation - build plus dedupe plus PDF gates run
before the push, in the same job). Guardrails for the agent live in `AGENTS.md`.

**One-time setup (required before the first run):**

1. Create/paste your OpenCode Go API key (https://opencode.ai/console) as a
   repository **secret** named exactly `OPENCODE_API_KEY`:
   repo *Settings → Secrets and variables → Actions → New repository secret*.
   Use a dedicated key with a spend limit. Never commit the key, paste it in
   chat/PRs, or store it as a plain variable (variables are visible).
2. Optional: set an Actions **variable** `OPENCODE_MODEL`
   (default `opencode-go/muse-ember-1.1-free`), and optionally a secret
   `FIRECRAWL_API_KEY` so CI can configure the hosted Firecrawl MCP server
   (Bearer header, CI-only generated config) for targeted scrapes within a
   strict credit budget - built-in web tools remain the default.

**Running it:**

- Manual: *Actions → Agentic content update (OpenCode) → Run workflow*,
  paste a research brief (topic, sources to check, sections to update),
  optionally tick auto-merge.
- Scheduled: Mondays 03:17 UTC with the default brief.
- Code health: the Desloppify workflow (`.github/workflows/desloppify.yml`)
  runs the mechanical CI profile on push/PR/weekly, uploads the scorecard,
  and can enforce an objective-score gate via repo variable
  `DESLOPPIFY_GATE=true` (threshold `DESLOPPIFY_MIN_OBJECTIVE`, default 75).
  Local loop: `mise run desloppify`.

**Safety:** the job runs with a 60-minute timeout, `persist-credentials: false`
while the agent works (token is only attached afterwards to push its branch),
only allow-listed content paths are committed, a failed `npm run build`
blocks the PR, and a human reviews sources before merging. Until the secret
exists the workflow fails fast with a setup message and changes nothing.

## Related projects (GitHub only, not on the website)

Comparable efforts this site learns from and links to. No content is copied
from them; primary sources discovered through them are collated into the
References page with per-entry credit.

- [Frontier Signal](https://github.com/raybeecham/quantum-research-scout) -
  emerging-technology intelligence desk with hourly collection plus patents
  and federal tracking.
- [FBK PQC-KB](https://aleph.fbk.eu/pqc-kb/) - primer structured by maths,
  standards, transition.
- [PQDB](https://github.com/Fraunhofer-AISEC/pqdb) - scheme properties
  database (security level, standardisation status, efficiency).
- [PQ Today knowledge graph](https://www.pqctoday.com/navigate) - hub
  records with declared relationships at scale.
- [Paper Signal](https://github.com/Agus76677/paper-signal) - daily PQC
  hardware plus FHE paper cards with a permanent dedupe ledger.
- [PQC Research Hub](https://github.com/mrsarthi/PQC-ResearchHub) - team
  lab notebook (Next.js, Postgres, scoped agent MCP) for long-term PQC
  research projects.
- [Awesome PQC](https://github.com/AI-in-Transportation-Lab/awesome-pqc) -
  curated paper/implementation list, bot-updated daily.
- [Antelope PQC Research](https://github.com/includenull/antelope-pqc-research) -
  focused notes on Antelope cryptography plus upgrade paths.

## License and analytics

- **Content:** CC BY 4.0 with attribution (`LICENSE-CONTENT.md`).
- **Code:** MIT (`LICENSE`).
- **Third-party sources:** remain the property of their authors. See
  `NOTICE` for attribution policy plus takedown/correction contact. No
  promise of immunity from host takedown rules is made or implied.
- **Analytics (optional):** set repo variable `GA_MEASUREMENT_ID` to your
  GA4 web stream ID (`G-XXXXXXXXXX`, from analytics.google.com → Admin →
  Data streams) under Settings → Secrets and variables → Actions →
  Variables. The Pages workflow passes it to the build as
  `PUBLIC_GA_MEASUREMENT_ID`; unset means no analytics scripts ship.

## Maintenance

- Rebuild all three PDF editions (guide, executive brief, evidence analysis)
  after editing any source:
  `python3 scripts/build-pdfs.py` (needs `pip install weasyprint markdown`;
  outputs land in the repo root and `public/`)
- Machine-readability for AI agents: `public/llms.txt` (start here),
  `public/robots.txt`, `sitemap-index.xml` (Astro sitemap integration),
  `/search-index.json`, plus raw Markdown sources on GitHub.
- Keep `src/pages/guide.mdx` and `pdf-source/pqc-industry-guide.html` in sync (same sections, tables, diagrams, videos).
- Keep video annotations current: replace dated qubit-count claims with the companion analysis (§3).
- Track NIST's promised revised deprecation timeline (announced 3 Dec 2026) and FIPS 206 (FN-DSA) / FIPS 207 (HQC) publication.

# PQC - Readiness, Where We Are

Vendor-neutral public collation of post-quantum cryptography (PQC) sources: standards, deadlines, deployment guidance, plus evidence with primary-source links.

**Live site:** https://psadi.github.io/pqc-research/

Bottom line: RSA-2048 is not broken. Data encrypted today can be recorded now plus decrypted later.
Migration target: 2030-2035.

## Contents

| Page | What it is |
|---|---|
| [Industry Guide](https://psadi.github.io/pqc-research/guide/) | Plain-language guide: algorithms, layers, rollout checklists, annotated videos |
| [Evidence Analysis](https://psadi.github.io/pqc-research/analysis/) | Claim-by-claim fact check: verified vs reported vs debunked |
| [References](https://psadi.github.io/pqc-research/references/) | Timeline plus full bibliography ([S1]-[S36], [A1]-[A51]) |
| [Knowledge Graph](https://psadi.github.io/pqc-research/graph/) | Concepts plus sources as traversable data (`/graph.json`) |
| [PDF editions](https://psadi.github.io/pqc-research/) | Industry Guide, Executive Brief, Evidence Analysis (Download menu) |

Source files: `src/pages/guide.mdx`, `post-quantum-cryptography-analysis.md`,
`pdf-source/pqc-industry-guide.html` (PDF mirror of the guide - keep in sync).

## Run locally

Tools are pinned in `mise.toml` (Node 22, Python 3.13, OpenCode 2.4.6).

```bash
mise install
mise run dev     # local site
mise run build   # production build
mise run pdf     # rebuild all three PDFs
mise run check   # build plus style greps
```

No mise? `npm install && npm run dev` works the same on Node 22+.

## Deploy

GitHub Pages via `.github/workflows/pages.yml` on every push to `main`.
Repo Settings → Pages → Source: **GitHub Actions**.

## Automated weekly updates

`.github/workflows/agentic-update.yml` - an agent re-checks primary sources,
edits content, then gates on build plus dedupe plus PDFs before pushing
directly to `main`. Guardrails: `AGENTS.md`. Decisions history: `context/`.

- Schedule: Mondays 03:17 UTC. Manual: Actions → Run workflow with a brief.
- Setup: secret `OPENCODE_API_KEY` (dedicated key, spend limit, never committed).
- Optional: variable `OPENCODE_MODEL` (default `opencode/deepseek-v4.1-flash-free`,
  free OpenCode provider model; keyless), `OPENCODE_FALLBACK_MODEL` for the one-retry
  fallback, secret `FIRECRAWL_API_KEY` (CI-only, capped credit budget).
- Safety: no credentials during research, allow-listed paths only, failed
  gates block the push.
- Code health: Desloppify runs locally only (`mise run desloppify`), never in CI.

## Contribute

See `CONTRIBUTING.md`. Corrections with primary-source links are the most
valuable input. Site licence: content CC BY 4.0 (`LICENSE-CONTENT.md`), code
MIT (`LICENSE`), third-party rights in `NOTICE`.

Analytics is optional: set repo variable `GA_MEASUREMENT_ID` (GA4 `G-...` ID)
to enable it. Unset ships no tracking scripts.

## Machine entry points

Start at `public/llms.txt`. Also: `robots.txt`, sitemap, `/search-index.json`,
`/graph.json`, raw sources on GitHub.

## Related projects (GitHub only)

No content copied. Primary sources discovered via these projects are collated
into References with per-entry credit.

- [Frontier Signal](https://github.com/raybeecham/quantum-research-scout) - tech intelligence desk, hourly collection
- [FBK PQC-KB](https://aleph.fbk.eu/pqc-kb/) - primer by maths, standards, transition
- [PQDB](https://github.com/Fraunhofer-AISEC/pqdb) - scheme properties database
- [PQ Today](https://www.pqctoday.com/navigate) - large knowledge graph hub
- [Paper Signal](https://github.com/Agus76677/paper-signal) - daily PQC hardware paper cards
- [PQC Research Hub](https://github.com/mrsarthi/PQC-ResearchHub) - team lab notebook for PQC research projects
- [Awesome PQC](https://github.com/AI-in-Transportation-Lab/awesome-pqc) - curated paper list, bot-updated
- [Antelope PQC Research](https://github.com/includenull/antelope-pqc-research) - Antelope ecosystem upgrade notes

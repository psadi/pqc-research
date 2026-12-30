# Specification - PQC Research Blog and Agentic Update System

Status: living document. Owner: repo maintainer (human reviewer).
Last reviewed: 2026-12-10. Companion files: `AGENTS.md` (agent guardrails),
`README.md` (publishing + setup).

This spec defines what the site is, what counts as a correct update, and how
the CI agent must research and edit it. If this spec and a research brief
conflict, the spec wins unless the brief explicitly says otherwise.

## 1. Purpose

A vendor-neutral, fully referenced public blog that answers three questions
for executives and engineers:

1. Has RSA been broken? (evidence verdict, updated as facts change)
2. What actually happened in December 2026 (Anthropic/OpenAI findings, the
   NSA/CISA warning, NIST's response, the "harness" claim)?
3. How does industry enable post-quantum cryptography (PQC) - algorithms,
   products, network security, and every layer from application to hardware?

Success means a reader can act on the site without trusting the author:
every load-bearing claim links to a primary or credible source.

## 2. Audience and tone

- Primary: security leaders, architects, network/platform engineers.
- Reading level: plain language first. Define jargon on first use, then use
  the term. Short paragraphs. Tables and diagrams over dense prose.
- English only. No em dash character (use `-`). Natural comma-and
  sentences are allowed in body prose. Headings, tables plus
  bibliography entries stay terse with no comma-and chains there.
  Verbatim paper titles remain quotations. No marketing voice. Vendor
  material is labelled as such and generalised.

## 3. Content model

| Surface | File(s) | Role | Update trigger |
|---|---|---|---|
| Landing page | `src/pages/index.mdx` | Cards, featured videos, entry points | New headline content or video |
| PQC Fundamentals | `src/pages/learn.mdx` | What PQC is, why it exists, standards plus five practical moves | Standard, deadline or reader-onboarding changes |
| Role playbooks | `src/pages/roles/*.mdx` | Practical guidance plus research materials for engineers, security, network, infrastructure plus leadership | Role-specific guidance, tools or standards changes |
| Source ecosystem | `src/pages/ecosystem.mdx`, `src/data/source-feeds.json`, `src/pages/sources.json.ts` | Directory plus machine registry of monitored sources | New feeds, source classes or monitoring changes |
| Industry Guide | `src/pages/guide.mdx` | Main post: developments, algorithms, layers, rollout, videos, appendices, bibliography `[S#]` | Market moves, standards, deadlines, videos |
| Evidence Analysis | `post-quantum-cryptography-analysis.md` | Long-form fact check with verdicts and records | Any verdict-affecting evidence |
| PDF editions (3) | `pdf-source/pqc-industry-guide.html`, `pdf-source/executive-brief.html`, `post-quantum-cryptography-analysis.md` via `scripts/build-pdfs.py` → `public/*.pdf` | Industry Guide (full), Executive Brief (short), Evidence Analysis (long-form) | Regenerated every content change |
| Figures | `src/components/*.astro` | Layer stack, handshake sizes, roadmap, timeline SVGs | Only when facts behind a figure change |

Invariants:

- Why layer: `context/` (Keep the Why format, `.keep-the-why` config) records
  platform, design, CI, and evidence decisions with rejected alternatives.
  Read it before reversing a decision; supersede entries, never rewrite them.
- Guide and PDF carry the same claims. Never ship one without the other.
- Bibliography numbers `[S#]` are stable once published. New sources take the
  next free number. Never renumber existing sources.
- Verdicts (section 6) change only on primary-source evidence, never on
  headlines, social posts, or video titles alone.

## 4. Source hierarchy (use in this order)

1. **Standards and government (highest trust):** NIST (FIPS, IR 8547,
   statements), NSA/CISA/ONCD, IETF RFCs, NCSC/BSI/ANSSI/ASD guidance.
2. **Company primary statements:** Anthropic, OpenAI, Google, cloud and
   security vendors, standards-body announcements.
3. **Peer-reviewed or formal research:** journal/conference papers, CIRG-style
   expert reviews, arXiv preprints (labelled preprint), university analyses.
4. **Reputable reporting:** Reuters, TechCrunch, The Verge, Nature news -
   attributed, with the underlying primary source linked where possible.
5. **Explainervideos and social posts (lowest trust):** discovery aids only.
   Annotate what they are good for, flag errors, and never cite them as the
   sole support for a claim.

Vendor engineering blogs (for example Zscaler, Palo Alto Networks
Cyberpedia) and vendor videos are acceptable for deployment experience
(visibility logging, handshake fragmentation, inspection patterns) when
labelled vendor material and generalised in the prose.

## 5. Research protocol for updates

For each update cycle (manual brief or weekly schedule):

1. **Diff against current content.** List claims in the affected sections
   that new evidence could overturn, update, or retire. Start there.
2. **Search breadth first, depth second.** Start from the scout digest
   (`.scout-digest.md`, written by `scripts/scout-sources.py` from the
   registry feeds plus capped Firecrawl discovery), then check: NIST PQC +
   IR 8547 amendments, NSA/CISA advisories, IETF LAMPS/TLS/IPsec/PQUIP/CFRG
   work, CNSA 2.0 FAQ revisions, vendor plus cloud PQC rollouts, frontier
   AI-lab cryptography statements, factoring records plus quantum hardware
   milestones (peer-reviewed only for verdict changes).
3. **Verify load-bearing facts twice.** Dates, deadlines, parameter sizes,
   and "broken/not broken" verdicts need a primary source or two independent
   credible sources. Open the source; do not trust search snippets.
4. **Date-stamp the change.** New or revised claims carry their source date
   in prose ("on 3 Dec 2026 NIST stated…"). Retire stale claims explicitly
   instead of silently deleting context readers may have cited.
5. **Classify every finding** as verified, reported, preprint/projection,
   or debunked, and write it that way. Uncertainty is content, not failure.
6. **Videos:** add only videos that exist at a verified URL. Record channel,
   date, what it is good for, and known errors or dated numbers. Pair each
   video link with the primary source it discusses.
7. **Write the agent summary** (`AGENT_SUMMARY.md`, not committed): sources
   consulted with links, changes per file, deliberate non-changes, open
   questions for the human reviewer.

## 6. Verdict policy

Standing verdicts (change only on tier 1–3 evidence):

- ✓ RSA-2048 is not publicly broken (quantum, classical, or AI) as of the
  last verified date. RSA-1024-class challenges are classically feasible.
- ✓ NIST FIPS 203/204/205 are final and deployable. FN-DSA and HQC are
  selected but unpublished - design for them, do not depend on drafts.
- ✓ AES-256/SHA-384+ remain sound; update implementations, not algorithms.
- ✓ Harvest-now-decrypt-later exposure exists today for long-lived secrets
  protected by classical key exchange, whether or not any specific
  collection campaign is proven.
- ✗ "Q-Day" date predictions are forecasts, not knowledge. Planning dates
  are the official deadlines (2030 deprecate, 2035 disallow; federal key
  establishment 2030, signatures 2031), not a predicted break date.

## 7. Agentic CI workflow (contract)

- Workflow: `.github/workflows/agentic-update.yml`.
- Triggers: manual dispatch with a brief, or weekly schedule.
- Credential: repository secret `OPENCODE_API_KEY` only. Variables hold no
  secrets. The key is scoped to the agent step, with a spend limit set by
  the owner in the OpenCode console.
- Model: `OPENCODE_MODEL` variable, default
  `opencode/deepseek-v4.1-flash-free` (free OpenCode provider model,
  keyless; `OPENCODE_FALLBACK_MODEL` optional one-retry fallback). Tool versions (Node,
  OpenCode, Python) are pinned in `mise.toml` and installed in CI via
  `jdx/mise-action`. Firecrawl runs in CI only: the workflow generates an
  `opencode.json` MCP server (`mcp.firecrawl.dev/v2/mcp`, API-key Bearer
  header from the optional `FIRECRAWL_API_KEY` secret, keyless otherwise)
  and never commits it. Credit budget (1025/month): built-in web tools are
  the default; the scout may use up to 4 Firecrawl discovery searches per
  run plus the agent may use the remainder, with at most 8 Firecrawl calls
  per run combined. Direct feed/API polling in `scripts/scout-sources.py`
  is free. Machine source registry: `/sources.json` plus
  `src/data/source-feeds.json`.
- Blast radius: the agent runs with `persist-credentials: false`; the
  workflow token is attached only afterwards to push one commit directly
  to `main`. This repo is public documentation collation, not product
  code, so there is no merge-request gate - the build, dedupe, and PDF
  gates in the same run are the quality gate before that push.
- Gates before the push to main: Markdown/MDX editor rules in `AGENTS.md`,
  `npm run build` passes, content dedupe check passes (no duplicate
  headings, bibliography keys/URLs, or graph nodes - see
  `scripts/check-dedupe.py`, fed by `scripts/content-index.py`), PDF
  regenerated, allow-listed paths only. Desloppify is local-only by owner
  decision (`mise run desloppify`): no CI workflow, no tracked state under
  `.desloppify/` or `.opencode/skills/desloppify/`.
- Output: one direct commit on `main`, with the agent summary and
  changed-file list in the job summary. No pull request.
- Failure behaviour: missing secret → fast fail with setup instructions, no
  changes. Build failure → no push. No evidence-supported changes → no commit,
  job summary says so. Partial PDF failure → push still happens with a
  warning in the job summary (PDF regeneration is continue-on-error).

## 8. Acceptance criteria for an agentic update

- [ ] Every new factual claim links to a tier 1–4 source in section 4.
- [ ] Bibliography `[S#]` numbers are new, unique, cited inline, and sorted.
- [ ] Style greps pass: no em dash, English only. Comma-and use follows
      the scoped rule in section 2 (natural in body prose, terse in
      headings, tables plus bibliography entries).
- [ ] `npm run build` passes and the PDF was regenerated from the updated
      print source where guide content changed.
- [ ] Verdict changes (section 6) cite tier 1–3 evidence explicitly.
- [ ] Diff is minimal and scoped to the brief. No workflow, layout, package,
      or secret changes ride along without explicit instruction.
- [ ] Agent summary honestly lists uncertainty and non-changes.

## 9. Visual and UX specification

- Graphite palette from the iTerm2 Graphite scheme (dark values direct;
  light mode derived). Source:
  https://github.com/mbadolato/iTerm2-Color-Schemes/blob/master/schemes/Graphite.itermcolors
- Layout (Ghostty-docs pattern): sticky top bar, fixed left navigation
  sidebar, centered content column (max 760px), sticky right TOC rail with
  scroll-spy markers (active section underlined/highlighted).
- Search: header search button (`Ctrl K` / `⌘K`) opening an overlay over a
  build-time index at `/search-index.json` (headings, excerpts, videos).
- Theme: light/dark toggle, system default, persisted in `localStorage`.
- Favicon: `public/favicon.svg` (Graphite shield).
- Licensing: original writing CC BY 4.0 (`LICENSE-CONTENT.md`), code MIT
  (`LICENSE`), third-party material remains its authors' (`NOTICE` holds
  attribution plus takedown contact). Analytics: optional GA4 injected
  only when `PUBLIC_GA_MEASUREMENT_ID` is set at build time (repo variable
  `GA_MEASUREMENT_ID`). Logo lockup reads
  "PQC - Readiness · Where We Are" and links home.
- Machine-readability (for AI agents given only the URL): `sitemap-index.xml`
  (Astro sitemap), `robots.txt` allowing all crawlers including AI bots,
  `llms.txt` (curated entry point with raw-Markdown source links),
  `search-index.json` (headings + excerpts for every page), the knowledge
  graph (`/graph/` page plus `/graph.json` nodes/edges with labelled
  why-relationships, source of truth `src/data/graph.json`), Open Graph/Twitter
  meta, JSON-LD WebSite data, and `rel="alternate" type="text/markdown"` to
  the raw analysis Markdown. Agent updates must keep these indexes accurate:
  new pages or headings must appear in the sitemap/search index contents.
- Unicode typography where it aids scanning: ✓ ✗ → ↑ ↓ › · ⌘. No emoji.

## 10. Non-goals

- No personalised advice, compliance certification, or vendor recommendation.
- No merge-request gate for docs-collation updates (direct push to `main`
  after gates). Revisit if this repo gains executable product code.
- No scraping behind logins, paywall circumvention, or unattributed copying.
  Summarise and link; quote sparingly.

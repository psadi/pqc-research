# Agent instructions — pqs-research (Astro + MDX blog)

This file is read by OpenCode/AI agents working in this repo (locally and in
the `Agentic content update` GitHub Actions workflow). Follow it exactly.
The product/research contract is `spec.md` — read it before any research
update. If this file and `spec.md` disagree, `spec.md` wins on scope and
evidence, this file wins on editing mechanics.

## Keep the Why (`context/`)

Before changing a platform, design, CI, or content-evidence decision, read
`context/index.md` plus the relevant topic file. Record new decisions as
entries (fresh UUID, `Type`/`Status`/`Evidence` headers, reason, rejected
alternatives, revisit trigger). Supersede entries explicitly - never
silently rewrite history. The CI agent does the same on every run.

## What this site is

A vendor-neutral, fully referenced blog about post-quantum cryptography (PQC):
what is happening, which NIST algorithms to use, and how to enable quantum-safe
security at every layer. Two content surfaces must stay in sync:

- **Web (Astro + MDX):** `src/pages/index.mdx`, `src/pages/guide.mdx`
  (components in `src/components/`), and `post-quantum-cryptography-analysis.md`
  rendered by `src/pages/analysis.astro`.
- **PDF:** `pdf-source/pqc-industry-guide.html` → rendered to
  `post-quantum-cryptography-industry-guide.pdf` and copied to `public/`.
  If you change guide content in MDX, make the matching change in the PDF
  source HTML.

## Hard style rules (checked before merge)

- Respond and write in **English only**.
- **No em dash character.** Use a plain hyphen `-` instead.
- **No `, and` constructions and no `and,`** in prose. Rewrite the sentence
  instead (split it, or use a list).
- Plain language first, jargon second: define a term where a non-specialist
  would stumble, then use it.
- Vendor-neutral: describe industry patterns; name a vendor product only as a
  labelled example with a source link, never as narration or endorsement.

## Evidence rules

- Every factual claim about the market, standards, deadlines, attacks, or
  company announcements needs a **source link** (primary source preferred:
  NIST, NSA/CISA, IETF RFCs, company statements) added to the guide
  bibliography with the next free `[S#]` number, cited inline at the claim.
- Distinguish **verified** (primary source), **reported** (credible secondary
  reporting) and **debunked/rumour**. Never present a rumour, headline, or
  social post as fact. Never invent dates, figures, quotes, or URLs.
- "Has RSA been broken?" and similar verdicts must follow the evidence
  analysis document, not headlines.

## MDX pitfalls (build will fail otherwise)

- In `.mdx` prose, avoid raw `<` (write `&lt;` or "under"), raw `{`/`}`,
  and `|` inside table cells.
- Use components (`Callout`, `VideoCard`, `LayerStack`, `HandshakeSizes`,
  `Roadmap`, `Timeline`, `Icon`) instead of new inline HTML where possible.
- Headings become the scroll-spy TOC automatically — keep heading text stable
  unless the section really changes; do not rename headings casually.

## Content reuse and dedupe (CI enforces this)

Before writing new content, build and read the content map:

```bash
python3 scripts/content-index.py   # writes .content-index.json
```

It lists every heading, `[S#]` source with its URLs, graph node, and PDF
edition already on the site. Rules:

- Topic already covered? Update that section, source entry, or graph node
  in place. Do not add a parallel section, a second citation for the same
  URL, or a near-duplicate graph node.
- New heading, `[S#]` key, source URL, or graph node only when the index
  shows no equivalent. New graph nodes need why-labelled edges.
- Web research tooling: CI only (never local) configures the hosted
  Firecrawl MCP server (`https://mcp.firecrawl.dev/v2/mcp`, `oauth: false`,
  Bearer header from the `FIRECRAWL_API_KEY` secret; keyless rate-limited
  when unset). Credits are scarce (1025/month): built-in websearch/webfetch
  are the default, Firecrawl is for targeted scrapes built-ins cannot do,
  at most 8 calls per run, cache under `.firecrawl/` (scratch, never
  committed). On auth/credit errors, fall back to built-ins.
- Before finishing, run `python3 scripts/check-dedupe.py`. It fails on
  duplicate heading titles/slugs per page, duplicate `[S#]` keys or source
  URLs, and duplicate/dangling graph nodes or edges. Fix failures; do not
  silence them by skipping the check.

## Scope of edits

Allowed: `src/pages/*.mdx`, `src/pages/graph.astro`, `src/data/graph.json`,
`src/components/*.astro` (content figures only),
`post-quantum-cryptography-analysis.md`, `pdf-source/pqc-industry-guide.html`,
`pdf-source/executive-brief.html`, `scripts/build-pdfs.py` (PDF output only),
`README.md` (when setup facts change). Knowledge-graph nodes/edges live in
`src/data/graph.json` — update them when concepts, sources, or verdicts
change, keep edge labels as short why-statements, and keep node URLs pointing
at real guide/analysis anchors.

Not allowed without explicit human instruction in the brief: workflows
(`.github/workflows/`), `astro.config.mjs`, `package.json`, layouts, CI
secrets/variables, git history. Never commit secrets, API keys, auth exports,
`AGENT_SUMMARY.md`, or prompt/brief scratch files.

## Verify before finishing

```bash
mise install      # pinned node + opencode (or: npm ci, first time only)
npm run build     # must pass; fix MDX errors you introduced
python3 scripts/build-pdfs.py   # rebuilds all three PDF editions into public/
grep -rn "—" src post-quantum-cryptography-analysis.md README.md \
  pdf-source/pqc-industry-guide.html   # must print nothing
grep -rn ", and " src/pages post-quantum-cryptography-analysis.md  # must print nothing
```

Write `AGENT_SUMMARY.md` at the repo root summarising: what you researched
(with source links), what you changed per file, what you deliberately did
not change and why, and anything needing human judgement. The workflow uses
it for the pull request body and does not commit it.

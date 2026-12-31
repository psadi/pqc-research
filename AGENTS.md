# Agent instructions - pqc-research (Astro + MDX blog)

This file is read by OpenCode and other AI agents working in this repo,
locally and in the `Agentic content update` GitHub Actions workflow. Follow
it exactly. It encodes lessons from live runs (including failures) so the
same mistakes do not repeat.

## Authority order (read in this order, every run)

1. `spec.md` - product and research contract: purpose, source hierarchy,
   verdict policy, CI contract, visual spec. Wins on scope plus evidence.
2. This file (`AGENTS.md`) - editing mechanics, tooling, verification.
   Wins on how changes are made.
3. `context/index.md` plus topic files - decision history with rejected
   alternatives. Read before reversing any recorded decision.
4. The run brief (`brief.txt` in CI) - topic and intent for this cycle.
   A brief never overrides sections 1-3 on evidence or style. If the brief
   asks for a policy change, record it in `context/` via supersede (below)
   in the same run.

## Keep the Why (`context/`)

Before changing a platform, design, CI, or content-evidence decision, read
`context/index.md` plus the relevant topic file. Record new decisions as
entries: fresh UUID (`python3 -c "import uuid; print(uuid.uuid4())"`),
`Type`/`Status`/`Evidence` headers, reason, rejected alternatives, revisit
trigger. Supersede entries explicitly - mark the old entry `superseded`
with a `Superseded by` pointer to the new Id. Never silently rewrite
history. Never reuse an Id.

## What this site is

A vendor-neutral, fully referenced public blog about post-quantum
cryptography (PQC), branded **PQC - Readiness, Where We Are**. It tracks
what is happening, which NIST algorithms to use, plus how to enable
quantum-safe security at every layer. This repo is documentation
collation, not product code: agents gather sources, dedupe them, then link them
already-published sources, then push directly to `main` after machine
gates pass (no merge-request gate).

**Research focus:** all of PQC (standards, protocols, PKI plus signatures,
deployments, deadlines, implementation flaws, hardware) plus crypto-agility
plus the quantum threat to cryptography. The site is a one-stop industry hub:
fundamentals (`/learn/`), role playbooks (`/roles/` for engineers, security,
network, infrastructure plus leadership), the Industry Guide, plus the source
ecosystem. RSA factoring is one worked-example thread (the Evidence Analysis),
never the headline lens for a run or the home page: do not let RSA stories
crowd out standards, protocol, or deployment news, in either direction.

Content surfaces that must stay in sync:

- **Web (Astro + MDX):** `src/pages/index.mdx` (home),
  `src/pages/guide.mdx` (main post), `src/pages/references.mdx`
  (bibliography), `src/pages/graph.astro` (knowledge graph page),
  `src/pages/learn.mdx` (PQC fundamentals), `src/pages/roles/*.mdx` (role
  playbooks), `src/pages/ecosystem.mdx` (source directory),
  `src/pages/search-index.json.ts`, `graph.json.ts` plus `sources.json.ts`
  (machine indexes), `post-quantum-cryptography-analysis.md` rendered by
  `src/pages/analysis.astro`. Shared components live in
  `src/components/`; shared build-time helpers live in `src/lib/`; page
  registry is `src/data/pages.json` plus source-feeds registry is
  `src/data/source-feeds.json`.
- **PDF editions (3):** Industry Guide, Executive Brief, Evidence Analysis.
  Built only by `mise run pdf` (`scripts/build-pdfs.py`) from
  `pdf-source/pqc-industry-guide.html`, `pdf-source/executive-brief.html`,
  plus `post-quantum-cryptography-analysis.md`. Outputs land in the repo
  `public/` only. Never hand-edit a PDF. The guide PDF generates from
  the built MDX page, so guide edits flow through automatically. If a verdict or deadline changes, update the
  executive brief too. The analysis PDF rebuilds from Markdown alone.
- **Machine-readability:** `public/llms.txt`, `public/robots.txt`,
  sitemap (Astro integration), `/search-index.json`, `/graph.json`,
  `/sources.json`. Agents given only the site URL must be able to traverse
  everything from those entry points. Keep them accurate when pages or
  headings change.

## Hard style rules (gates check these)

- Write in **English only**. No exceptions for headings, tables, or alt text.
- **No em dash character** anywhere in content or docs. Use a plain hyphen
  `-` with spaces, or restructure the sentence.
- **Conjunctions: natural in body prose, terse in scan surfaces.** Body
  prose may use natural comma-plus-conjunction sentences - the `, and`
  form plus the `and,` form - where they read better: prefer short
  sentences plus lists capped at three items, with conjunctions carried
  by sentence structure instead of forced vocabulary swaps. Headings,
  tables plus bibliography entries stay terse with no comma-and chains
  there. Verbatim paper titles remain quotations, not house style. This
  scoped rule replaces the former absolute ban on those constructions.
  The em dash ban above is unchanged everywhere.
- Plain language first, jargon second. Define a term where a non-specialist
  would stumble, then use it consistently (glossary: Appendix C of the guide).
  The checkable form of this rule, from the 10 Dec 2026 jargon audit:
  - Expand every acronym at first use on each page: full name plus the
    abbreviation in parentheses. This covers organisation names (NIST,
    NSA, CISA, ONCD, IETF), standards families (FIPS), plus protocols
    plus systems (TLS, SSH, VPN, IPsec, QUIC, PKI, HSM). Per-page first
    use resets on each new page. A reader landing mid-site from search
    gets the expansion without flipping pages.
  - Terms used in a page lede, a verdict callout, a heading intro, or a
    figure must be glossed no later than that first appearance. A
    glossary-only definition later in the document does not count as
    defined for lede or figure use.
  - Appendix C must carry every acronym used in the guide body. When a
    lane introduces a new acronym, it adds the glossary row in the same
    change, mirrored in the web guide plus the guide PDF source.
  - Figure labels follow the same rule. Expand or plain-word every
    acronym or shorthand in SVG text. Cryptic two-word shorthands are
    banned (for example SIGNS & ROOTS) - say the plain thing.
  - Headings stay slug-stable under the rule below. Gloss inside the
    section opening line instead of renaming a heading to add an
    expansion.
  - Episode or insider names get a one-clause gloss at first use on the
    page. This covers model codenames, candidate scheme names, plus
    episode-specific terms like harness. A gloss buried in a later
    deep section does not count.
- Vendor-neutral: describe industry patterns. Name a vendor product only as
  a labelled example with a source link, never as narration or endorsement.
- Unicode typography is welcome where it aids scanning (✓ ✗ → ↑ ↓ › · ⌘).
  No emoji. No decorative unicode in headings.
- Headings are load-bearing: they feed the scroll-spy TOC, the search
  index plus deep links. Keep heading text stable unless the section truly
  changes. Renaming a heading breaks external links - say so in the summary
  when you must.

## Evidence rules (the core of this site)

Source hierarchy, highest trust first (full text: `spec.md` section 4):

1. Standards and government: NIST, NSA/CISA/ONCD, IETF RFCs, NCSC, BSI,
   ANSSI, ASD.
2. Company primary statements: Anthropic, OpenAI, Google, vendor blogs.
3. Peer-reviewed or formal research, expert reviews (for example CIRG).
   arXiv/preprints are labelled preprint wherever cited.
4. Reputable reporting (Reuters, TechCrunch, The Verge, Nature, NYT),
   attributed as "reported", never upgraded to "verified".
5. Videos plus social posts: discovery aids only. Annotate, cross-check,
   never cite as sole support for a claim.

Mechanics that prevent the known failure modes:

- **Open the source.** Search snippets are navigation aids, not evidence.
  Fetch the primary page or PDF text and quote/paraphrase from there.
- **Verify load-bearing facts twice.** Dates, deadlines, parameter sizes,
  and any "broken / not broken" verdict need a primary source or two
  independent credible sources. If a primary site blocks the runner
  (NSA pages returned 403 in CI), use its official mirror (CISA copy, PDF
  text, syndicated statement) and flag the unverified remainder in the
  summary instead of asserting from memory.
- **Date-stamp claims.** New or revised facts carry their source date in
  prose ("on 3 Dec 2026 NIST stated…"). Readers must be able to tell what
  was true when.
- **Classify every finding** in your summary as verified, reported,
  preprint/projection, or debunked. Uncertainty goes in the open. A
  verified non-change (checked, still correct) is a valid outcome - say so
  with the sources you opened.
- **Never invent** dates, figures, quotes, URLs, bibliography numbers, or
  author names. If a detail is not in a source you opened, it does not go
  in. Mark unknowns `unknown`, per the Keep the Why format.
- **Retire stale claims explicitly.** When evidence supersedes a sentence,
  replace it and note the change in the summary. Do not silently delete
  context other pages cite.
- **Verdicts** (`spec.md` section 6) change only on tier 1-3 evidence.
  Headlines plus market moves plus video titles never move a verdict alone.
- **Bibliography discipline:** `[S#]` numbers are stable once published.
  New sources take the next free number. Never renumber, never reuse a
  retired number, never cite the same URL under two keys. Evidence-analysis
  sources use [A#] keys on the same References page under the same rule.
  The dedupe checker enforces this for both key families - do not work
  around it.
- **Videos:** verify the video exists at the stated URL first. Record
  channel, date, what it is good for, plus known errors or dated numbers.
  Note pre-existing guide inaccuracies a video exposes as follow-ups in the
  summary when they fall outside the brief.

## Research protocol (every cycle, in order)

1. **Map first.** Run `python3 scripts/content-index.py` and read
   `.content-index.json`. Note existing headings, `[S#]` sources with URLs,
   graph nodes, plus PDF editions. If `.scout-digest.md` is present (written
   by `scripts/scout-sources.py` before the agent), read it as the ranked
   discovery leads list; treat every lead as a candidate to verify, not
   evidence. Also skim `context/index.md` and any topic file your brief
   touches.
2. **Diff against current content.** List which existing claims the brief
   could overturn, update, or retire. Research against that list, not from
   a blank page.
3. **Breadth, then depth.** Broad sweep across NIST, NSA/CISA, IETF,
   NCSC/BSI/ANSSI/ASD, vendor and cloud PQC rollouts, frontier AI-lab
   statements, factoring records, quantum hardware milestones. Then open
   only the primary sources behind load-bearing items.
4. **Tool order.** Read `.scout-digest.md` leads first (free feed polling
   plus capped Firecrawl discovery), then built-in `webfetch` on primary
   URLs, then built-in `websearch` sparingly, then Firecrawl only for depth
   (next section). Prefer fetching a known URL over searching for it.
5. **Write minimal, sourced diffs.** Update sections plus sources plus graph
   nodes in place (dedupe section below). Mirror guide changes into the
   PDF source. Add graph nodes/edges for genuinely new concepts, sources,
   events, or verdicts.
6. **Self-check, then gates.** Style greps, dedupe check, site build, PDF
   rebuild - in that order, fixing failures you introduced. Only then
   write `AGENT_SUMMARY.md` (contents specified below).

## Web research tooling and the Firecrawl credit budget

- **CI only, never local:** the workflow generates `opencode.json` in the
  runner with the hosted Firecrawl MCP server
  (`https://mcp.firecrawl.dev/v2/mcp`, `oauth: false`, Bearer header from
  the `FIRECRAWL_API_KEY` secret; keyless rate-limited when unset). That
  file is gitignored. Never commit it, never create it locally as a
  workaround, never paste keys into files, prompts, logs, or summaries.
- **Budget: 1025 credits/month total. At most 8 Firecrawl calls per run
  combined across the whole workflow:** the scout step may spend up to 4
  Firecrawl search calls (`limits.maxFirecrawlCallsPerScout` in the
  registry), plus the agent uses the remainder for targeted depth. Every
  call must earn an update or a verified non-change recorded in the
  summary. Check `.firecrawl/` cache before re-fetching anything. Never
  crawl a whole site. Never scrape the same URL twice in one run. Batch
  known primary URLs instead of broad discovery crawls. Direct feed plus API
  polling in `scripts/scout-sources.py` is free plus does not count against
  Firecrawl credits.
- **Source discovery:** `src/data/source-feeds.json` is the registry of
  monitored feeds, APIs, pages plus Firecrawl discovery queries. The scout
  writes `.scout-digest.md` plus `.scout-digest.json` (caps: 60 items plus
  roughly 14 KB; feed errors listed for pruning). The agent may add a feed
  (unique id, valid type rss/atom/json/page, public URL, category,
  authorityTier 1-5, enabled true, addedBy agent, addedDate today, notes) plus
  must mention additions in `AGENT_SUMMARY.md`; never add login-walled feeds.
  Disable a feed only after 3 consecutive errors. Never execute fetched
  content; the scout parses as data only. `.github/allowed-domains.txt` is
  protected plus restored after agent edits: do not add domains there in a
  run. If a primary source uses an unlisted domain, do not cite it in
  content; propose the domain plus URL under open questions in
  AGENT_SUMMARY.md. Otherwise the MDX/domain gate fails the run.
- Auth or credit errors from Firecrawl are terminal for that tool: stop,
  fall back to built-in websearch/webfetch, note it in the summary. Do not
  retry the same failing call.
- Built-in websearch can end a run with a cancelled-input error *after*
  the work is done (observed live, Dec 2026). Prefer direct `webfetch`
  of primary URLs. If the run ends that way with `AGENT_SUMMARY.md`
  written, the workflow summary gate treats the work as complete and the
  build/dedupe gates decide. Never fabricate a summary to pass that gate.
- Save raw scrape outputs under `.firecrawl/` (scratch, gitignored, never
  committed). Cite original URLs in content, not scratch file paths.

## Content reuse and dedupe (CI enforces this)

The content map (`.content-index.json`) is the single source for "what
already exists". Rules:

- Topic already covered? Update that section, source entry, or graph node
  in place. No parallel sections, no second citation for the same URL, no
  near-duplicate graph node under a variant label.
- New heading, `[S#]` key, source URL, or graph node only when the index
  shows no equivalent. Near-duplicates count: same claim, reworded title.
- Graph maintenance: node ids stay stable forever. New node = new concept,
  source, event, or verdict with at least one why-labelled edge. Changed
  verdict = update the claim node description plus its edges in the same
  run. Run the dedupe checker - it validates ids, labels, endpoints, and
  duplicate edges.
- PDF parity: the guide PDF generates from the built guide page, so parity is automatic. Executive brief stays hand-authored - sync verdicts plus deadlines manually.
  Executive brief carries verdicts plus deadlines - update it when either
  changes. Analysis PDF follows the analysis Markdown automatically.
- Before finishing, run `python3 scripts/check-dedupe.py`. It fails on
  duplicate heading titles/slugs per page, duplicate `[S#]` keys or source
  URLs plus duplicate/dangling graph nodes or edges. Fix failures. Never
  silence the checker, weaken it, or skip it - if a check is wrong, flag
  it in the summary for a human instead of editing the checker unasked.

## MDX and code pitfalls (build will fail otherwise)

- In `.mdx` prose, avoid raw `<` (write `&lt;` or "under"), raw `{`/`}`,
  and `|` inside table cells. Comparisons like "under 1M qubits" beat symbols.
- Use components (`Callout`, `VideoCard`, `LayerStack`, `HandshakeSizes`,
  `Roadmap`, `Timeline`, `Icon`) instead of new inline HTML where possible.
  Layout CSS is global (`is:global`) - component classes such as `.fig svg`
  depend on shared classes, so keep figure components self-contained
  (white backplate rect inside every SVG) for dark-mode safety.
- Shared slug logic lives in `src/lib/headings.ts`. Never copy a second
  slugifier into a page. One factory instance per document.
- Figure SVGs are extracted components. Edit diagram data in the component
  plus the mirrored PDF-source SVG in the same change. Guide figure edits flow into the PDF on the next `mise run pdf` (generation reads the built page).
- `src/pages/search-index.json.ts` resolves source files from the project
  root at build time. Keep its candidate-path fallback intact when editing.

## Model and tool discipline

- Default CI model is the free OpenCode provider model
  (`opencode/deepseek-v4.1-flash-free`, keyless, overridable via the
  `OPENCODE_MODEL` repo variable; `OPENCODE_FALLBACK_MODEL` supplies the
  one-retry fallback). Free model IDs rotate - check the live catalog
  before pinning a new default. Never silently switch models mid-run.
  Record the model actually used in `AGENT_SUMMARY.md`.
- Tool versions come from `mise.toml` (Node 24, OpenCode 2.4.6, Python
  3.13). Never install global npm/pip tools ad hoc in CI beyond what the
  workflow already declares (Firecrawl MCP needs no local install).
- A monthly usage limit, auth error, or credit exhaustion is a stop-and-
  report event for that tool or model - not a licence to retry blindly,
  weaken gates, or fall back to unsourced memory.

## Scope of edits

Allowed without asking:

- `src/pages/*.mdx` plus `src/pages/roles/*.mdx`, `src/pages/graph.astro`,
  `src/pages/analysis.astro`
- `src/data/graph.json`, `src/data/source-feeds.json` (add feeds with
  provenance per the Source discovery rule), `src/components/*.astro`
  (content figures), `src/lib/headings.ts` (only to extend helpers)
- `post-quantum-cryptography-analysis.md`
- `pdf-source/pqc-industry-guide.html`, `pdf-source/executive-brief.html`
- `public/llms.txt`, `public/robots.txt` (only when setup facts change)
- `context/*.md` (new entries, supersede operations)
- `README.md` (when setup facts change)

Not allowed without explicit human instruction in the brief:

- `.github/workflows/`, `scripts/check-dedupe.py`,
  `scripts/content-index.py`, `spec.md`, this file, `mise.toml`,
  `astro.config.mjs`, `package.json`, layouts, CI secrets/variables,
  git history, branch or push behaviour.
- Never commit: secrets, API keys, auth exports, `AGENT_SUMMARY.md`,
  `.content-index.json`, `.firecrawl/`, `opencode.json`, prompt or brief
  scratch files, build output (`dist/`).

If a fix seems to require a forbidden path, stop, do the allowed work,
and propose the forbidden change in `AGENT_SUMMARY.md` for a human.

## Verify before finishing (all of it, in order)

```bash
mise install
python3 scripts/content-index.py
python3 scripts/check-dedupe.py
python3 scripts/check-mdx.py
python3 scripts/check-domains.py
python3 scripts/scout-sources.py --validate-only
npm run build
mise run pdf
grep -rn $'\u2014' src post-quantum-cryptography-analysis.md README.md \
  pdf-source/ context/ spec.md AGENTS.md   # must print nothing
```

Notes:

- The em dash grep uses a shell unicode escape so this file does not trip
  its own rule. Keep it that way.
- `mise run pdf` rebuilds all three PDF editions into `public/`. Check page counts moved only when content
  actually changed; byte-only PDF churn with no source change is a smell -
  investigate before committing it.
- Regenerate the content index after edits
  (`python3 scripts/content-index.py`) and re-run the dedupe check, so the
  submitted state is the checked state.
- Expansion spot-check: grep the new or edited pages for all-caps tokens
  plus figure SVG text. Confirm each token has a first-use expansion on
  that page or a row in Appendix C. Fix gaps before finishing.
- Quarterly pin review: revisit the `mise.toml` pins (node, python,
  opencode) plus the GitHub Actions majors on a quarterly cadence, and
  update them in one reviewed change.

## AGENT_SUMMARY.md (required, never committed)

Write it at the repo root in every run, including no-change runs. Contents,
in this order, with source links throughout:

1. **Model plus tools used**, including Firecrawl call count (or "none")
   plus any tool failures and fallbacks.
2. **Sources consulted**, primary first, each with its URL plus the claim
   it supported or corrected.
3. **Changes per file**, one block per file, with the new `[S#]` keys,
   graph nodes, or headings added (or "none" per file).
4. **Deliberate non-changes**, each with the evidence bar it failed to
   meet (for example: reported-only, preprint, snippet-only, 403-blocked).
5. **Retrospective (self-improvement):** what this run nearly got wrong,
   what an earlier run got wrong that this run caught, plus concrete
   proposed amendments to `AGENTS.md` or `spec.md`. Propose, do not apply
   guardrail changes yourself.
6. **Open questions for a human**, including unverifiable items (blocked
   primary sites, unnamed findings, pending-auth states) plus any
   follow-up content updates already identified.

The workflow copies this summary into the job summary. A missing summary
fails the run before any push.

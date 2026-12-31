# Content and evidence decisions

## Source hierarchy plus verdict policy govern every update

**Id:** bd4fd250-717a-4c25-adc4-7831d5f9cfd4
**Type:** decision
**Status:** active
**Evidence:** confirmed
**Source:** spec.md sections 4-6, Dec 2026 research cycle
**Revisit when:** a new source class earns tier placement by track record

**Decision:** claims are sourced in a fixed trust order: standards and
government first (NIST, NSA/CISA, IETF), company primary statements next,
peer-reviewed or formal research after that, reputable reporting labelled
as reported, videos and social posts last as discovery aids only. Standing
verdicts (section 6 of spec.md) change only on tier 1-3 evidence.

**Reason:** the December 2026 episode showed the cost of inverting that
order in public: rumour outran primary sources for a week, markets moved,
and corrections never catch the first headline. The hierarchy makes the
correction path boring by construction.

**Rejected alternative:** equal-weight ingestion of everything the search
surface returns. It maximises recall and destroys trust in exactly the
verdicts readers come for.

## References live on their own tab, knowledge graph is data not decoration

**Id:** 6ff2c607-8a0f-4c8c-9a54-0d5e5f7a9c31
**Type:** decision
**Status:** active
**Evidence:** inferred
**Source:** layout and graph build-out, Dec 2026
**Revisit when:** citation counts grow past what one page scans well

**Decision:** the guide keeps inline `[S#]` citations and points to the
References tab for full entries. The knowledge graph is curated data in
`src/data/graph.json`, rendered by `/graph/` and served raw at
`/graph.json` for agents. Edge labels state the relationship (breaks,
replaces, standardised by, assessed, mitigated by) instead of bare lines.

**Reason:** a bibliography at the foot of a long guide buries the
evidence trail readers need mid-argument. A separate tab keeps the guide
readable while every claim stays one click from its source. The graph
earns its place only if its edges carry meaning an agent can traverse -
hence data first, picture second.

**Rejected alternative:** inline bibliography only. Simpler, and the
reason the first version felt cluttered at exactly the sections that
matter most.

**Rejected alternative:** a decorative graph generated from hyperlinks.
Link graphs show where pages point, not why concepts relate. Curated
edges cost more per node and repay it every agent run.

## Relax the comma-and ban in body prose (adopted 10 Dec 2026)

**Id:** b87f39f2-3701-40dd-917e-cefccb3fdd45
**Type:** decision
**Status:** active
**Evidence:** inferred
**Source:** readability review of guide prose, 10 Dec 2026 (forced plus substitutions counted in guide text; AGENTS.md style rules plus mise.toml check task); owner approved 10 Dec 2026
**Revisit when:** review after one agentic content cycle

**Decision (proposed, not in force):** allow natural comma-plus-conjunction
sentences in body prose of the guide, the analysis plus References. Keep the
current restrictions where scanning matters: headings, tables plus
bibliography entries stay terse. Keep the no-em-dash rule unchanged. Until
the owner approves, AGENTS.md stays binding exactly as written - agents keep
obeying the current rule.

**Reason:** the ban was aimed at a recognisable AI tic: long compound lists
joined by repeated conjunctions. Enforced absolutely, it pushes writers
toward plus substitutions plus hyphen pivots that read machine-formatted to
ordinary readers. The replacements now cause the exact perception the ban
was meant to avoid. A narrower rule targets the tic directly: short
sentences, lists capped at three items in body prose, conjunctions carried
by sentence structure rather than forced vocabulary swaps.

**Rejected alternative:** keep the absolute ban. It gives a one-grep gate
plus perfect predictability for agents, at a readability cost readers notice
on every page.

**Rejected alternative:** drop style gates entirely. Headings plus tables
lose the consistency the scroll-spy, search index plus PDF parity rely on.

**If adopted, the change set is:** rewrite the style bullets in AGENTS.md,
narrow the mise.toml check task to headings plus tables, supersede this
entry to active, then run one human-voiced rewrite pass starting with guide
sections 1 plus 2. Verbatim paper titles stay exempt either way - a title is
a quotation, not house style.

**Adoption:** Owner approved 10 Dec 2026. Implemented 10 Dec 2026: the
AGENTS.md hard style bullet rewritten to the scoped rule, the comma-and
greps removed from the AGENTS.md verify block plus the mise.toml check
task, plus a human-voiced rewrite pass over guide Sections 1-2. The
no-em-dash rule is unchanged.

## First-use expansion plus lede plus figure gloss rule

**Id:** a992a879-f5d9-4ee3-b750-580bf675ed81
**Type:** decision
**Status:** active
**Evidence:** confirmed
**Source:** 10 Dec 2026 jargon audit plus recount of Appendix C1, site-wide expansion grep, analysis harness lines plus figure SVG labels
**Revisit when:** a new content surface launches, or reader feedback shows gloss clutter outweighing benefit

**Decision:** every acronym gets expanded at first use on each page, with
the full name plus the abbreviation in parentheses. The rule covers
organisation names (NIST, NSA, CISA, ONCD, IETF), standards families
(FIPS), plus protocols plus systems (TLS, SSH, VPN, IPsec, QUIC, PKI,
HSM). Terms used in a page lede, a verdict callout, a heading intro, or a
figure must be glossed no later than that first appearance. A
glossary-only definition later in the document does not count as defined
for lede or figure use. Appendix C must carry every acronym used in the
guide body. A lane introducing a new acronym adds the glossary row in the
same change, mirrored in the web guide plus the guide PDF source. Figure
labels expand or plain-word every acronym or shorthand in SVG text.
Cryptic two-word shorthands are banned - say the plain thing. Headings
stay slug-stable. Gloss inside the section opening line instead of
renaming a heading to carry an expansion. Episode or insider names get a
one-clause gloss at first use on the page. This covers model codenames,
candidate scheme names, plus episode-specific terms like harness.

**Reason:** recount on 10 Dec 2026 confirmed the audit counts. Appendix
C1 in the guide lists 19 terms. Q-Day, hybrid, CBOM plus crypto-agility
appear in the guide lede, verdict callout plus body with definitions only
in Appendix C near the end of the document. A site-wide grep found zero
expansions for NIST, NSA, CISA, IETF, FIPS, TLS, SSH, VPN, IPsec, QUIC,
PKI, HSM, CNSA plus RFC despite heavy use of each token. ONCD was the
sole exception, with one expansion in the analysis. Figure labels carried
the densest unexplained shorthand. The Roadmap SVG carried SIGNS & ROOTS
plus an undefined PKI mention. In the analysis, the substantive harness
section sits at line 190, which is 172 lines after first use on line 18.
The audit rounded that gap to roughly 200 lines. Unexplained jargon reads
as vibecode or AI slop to newcomers even when citations are sound. The
reputation cost lands before the evidence gets a hearing. First-use
glosses keep the plain-language promise visible at the point of confusion.

**Rejected alternative:** glossary-only definitions. Readers do not flip
to Appendix C mid-lede. A definition 300 lines later does not rescue the
first screen.

**Rejected alternative:** renaming headings to carry expansions. Heading
text feeds slugs plus deep links. Renaming breaks external links plus
the scroll-spy TOC for a gloss that belongs in the opening line.

**Rejected alternative:** a practitioner-audience exemption for the home
page. The home page pitches plain language to everyone landing from
search. Exempting the front door undermines the promise made in the title
plus lede.

## PDF editions are generated into public/ only, guide PDF from the built page

**Id:** 350b0a06-be71-444b-adc3-abc2c30f314f
**Type:** decision
**Status:** active
**Evidence:** confirmed
**Source:** repo hygiene pass, 10 Dec 2026 (build-pdfs.py generation spike plus visual QA of cover, figures, tables, video cards)
**Revisit when:** the built-page markup grows print-hostile structure, or a second hand-authored PDF edition joins the guide

**Decision:** PDF builds write only into `public/` (the site-served copies);
the duplicate repo-root PDFs are retired. The guide PDF body generates
from the built MDX page (`dist/guide/index.html`) inside
`scripts/build-pdfs.py`, prepending the print cover plus a generated
contents list from `pdf-source/pqc-industry-guide.html`, which now keeps
only CSS plus cover as a print template. `mise run pdf` is self-contained:
it pip-installs the pinned `requirements.txt` plus runs `npm run build`
before generating. The agentic workflow churn guard now watches guide plus
component sources, so the guide PDF regenerates whenever they change.

**Reason:** hand-mirroring guide text plus inline figure SVGs into a second
HTML file taxed every change twice (31 figure mirrors in one session) plus
drifted silently. Generation makes web plus PDF parity automatic. Single
public copies halve tracked-binary churn in git history. Pinned
requirements end the undocumented system-python dependency.

**Rejected alternative:** keep hand-mirrored PDF source. Full design control
per page, at permanent double-edit cost plus drift risk.

**Rejected alternative:** drop the PDFs entirely. The three editions are a
core content surface readers download; the website alone loses the
shareable print artefact.

**Rejected alternative:** keep repo-root duplicate PDFs. GitHub blob views
of the root copies were the only benefit, outweighed by doubled binary
churn on every rebuild.

## NIST transition page supersedes IR 8547 dates; federal targets stay separate

**Id:** 5f2215b4-9e89-43b7-929e-c5a7e62cfe86
**Type:** decision
**Status:** active
**Evidence:** confirmed
**Source:** NIST CSRC Cryptographic Algorithm Transitions page (created 23 Dec 2026, updated 30 Dec 2026) plus NIST/USG follow-up joint statement (30 Dec 2026) plus NCSC response (30 Dec 2026), verified directly in the 31 Dec 2026 cycle
**Revisit when:** NIST updates the transition page, or OMB/EO 14412 federal dates change

**Decision:** use the NIST CSRC Cryptographic Algorithm Transitions page as the current source for NIST algorithm status plus dates: smaller curves including P-256 plus Ed25519 deprecated now and disallowed after 31 Dec 2027; RSA plus curves of 384 bits or more deprecated after 31 Dec 2028; planned general disallowance after 31 Dec 2032. Note IR 8547 as superseded for those transition dates while retaining its historical entry. Keep US federal 2030/2031 targets, CNSA 2.0 2027/2030/2031 milestones, UK 2028/2031/2035 plus EU 2030/2035 dates stated separately. Label the USCC 24-month proposal as a Commission recommendation, not law.

**Reason:** the page explicitly states its statuses plus dates supersede SP 800-131A plus NIST IR 8547. The 30 Dec joint follow-up names Digital Signature Algorithm (DSA), deprecated Diffie-Hellman groups, pairing-based crypto plus prime-field ECC other than P-384/P-521 as priorities, while NCSC said the US update does not change its UK timelines. Treating all dates as one "2030/2035" deadline misled readers about the 2027 smaller-curve cutoff and concealed the separate statutory federal targets.

**Rejected alternative:** leave 2030/2035 as the only deadline pair. Simpler, but stale against a tier-1 primary page plus misses the 2027 smaller-curve cutoff. Also rejected: describe P-256 or Ed25519 as broken. Deprecated status is a migration deadline, not a cryptanalytic result.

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

## Proposal only: relax the comma-and ban in body prose, pending owner decision

**Id:** b87f39f2-3701-40dd-917e-cefccb3fdd45
**Type:** decision
**Status:** proposed
**Evidence:** inferred
**Source:** readability review of guide prose, 10 Dec 2026 (forced plus substitutions counted in guide text; AGENTS.md style rules plus mise.toml check task)
**Revisit when:** owner approves or rejects this proposal; if adopted, review after one agentic content cycle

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

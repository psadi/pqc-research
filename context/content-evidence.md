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

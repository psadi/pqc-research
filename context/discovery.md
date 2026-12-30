# Source discovery decisions

## All-source PQC discovery uses a scout over free feeds plus capped Firecrawl search

**Id:** a558e560-3c32-4d26-ac9d-44b7ba5f57bc
**Type:** platform
**Status:** active
**Evidence:** confirmed
**Source:** owner direction 31 Dec 2026: scrape all PQC sources, not only the known list, inside existing Firecrawl limits; repo review of agentic workflow plus source tests
**Revisit when:** Firecrawl credit pool or rate limits change materially; free feed coverage misses a source class for two consecutive months; the free model cannot handle the digest reliably

**Decision:** a deterministic standard-library script (`scripts/scout-sources.py`)
polls registered RSS, Atom, JSON APIs plus HTML pages from
`src/data/source-feeds.json` before the weekly agent step. It writes a ranked,
deduplicated `.scout-digest.md` (plus `.scout-digest.json`) capped at 60 items
and roughly 12 KB, with feed errors listed for pruning. The registry seeds
NIST, CISA, Federal Register, IETF datatracker, NCSC, UK government plus
research, vendor, project, plus reporting feeds verified on 31 Dec 2026.
In CI the scout also runs a bounded number of Firecrawl search queries
(through the existing `FIRECRAWL_API_KEY` secret), default at most 4 calls
per run, to surface sources outside the registry. Total Firecrawl calls per
run stay capped at 8 including the agent's own calls, and the monthly pool
stays at 1025 credits. Direct feed polling is free; Firecrawl is used for
discovery plus JS-heavy depth only. The agent consumes the digest as
research leads, verifies load-bearing claims via primary fetch, and may add
new feeds to the registry with `addedBy` plus date recorded.

**Reason:** known-URL scraping alone cannot find new sources, but crawling
the whole web burns the finite credit pool plus floods the agent with noise.
Free feed polling covers the established ecosystem cheaply every week;
budgeted Firecrawl search opens the long tail without violating the owner's
budget guardrail. Deterministic dedupe plus keyword ranking keep the free
weak-model context small plus repeatable. Verified 31 Dec 2026: 30+ feeds
return 200 plus valid structured data; failing seeds were dropped or kept
out until they return useful content.

**Rejected alternative:** Firecrawl site-wide crawl or sitemap crawl of each
publisher. It consumes credits per page plus breaks the 8-call cap, plus
most sources already expose feeds or APIs.

**Rejected alternative:** agent-only ad-hoc discovery with search. It is
unrepeatable, depends on the free model's judgement for breadth, plus
misses quiet feeds.

**Rejected alternative:** daily scout runs. The site publishes weekly plus
the agent runs weekly; daily state would make each digest empty or require
extra aggregation complexity for no reader benefit.

**Rejected alternative:** letting the agent edit the registry without
bounds. Registry edits are validated by schema plus URL safety checks,
enabled feed count capped at 80, and every addition is attributed in the
agent summary for human review.

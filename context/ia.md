# Information architecture decisions

## One-stop PQC hub: fundamentals, role playbooks, source ecosystem - RSA as worked example only

**Id:** 7d3ebd11-fabd-4781-8f21-1c6575506ccf
**Type:** design
**Status:** active
**Evidence:** confirmed
**Source:** owner feedback 31 Dec 2026: RSA was only a reference thread; site must be general industry advice plus research material for engineers, security, network plus infrastructure roles; home page led with RSA scare
**Revisit when:** a role needs its own sub-site, or a distinct reader audience emerges that cannot fit one of the role playbooks

**Decision:** the site is a vendor-neutral PQC industry hub, not an RSA
explainer. New page set:
- `/learn/` - PQC fundamentals: what it is, why it exists, the standards,
  plus the five practical moves, linking to the deeper guide.
- `/roles/` - hub plus five playbooks: engineers, security, network,
  infrastructure, leadership. Each has concrete tasks, pitfalls, research
  materials, plus links to the Industry Guide sections/appendices.
- `/ecosystem/` - source directory grouped by authority category, separate
  from `/references/` citations; `/sources.json` exposes the feed registry
  plus machine-readable source metadata.
The home page leads with the full PQC scope plus role paths. The December
2026 RSA material stays available as one explicitly labelled worked example
(Evidence Analysis plus videos), never the site's headline framing. No
separate `/prepare/` page: guide sections 4-8 plus Appendix B already own
checklists, so role playbooks link into them rather than duplicating.

**Reason:** readers arrive with different jobs (ship code, approve risk,
operate networks, run infrastructure, sponsor budget). One generic RSA
narrative hides the research plus operational material they need. Role
playbooks concentrate decisions per audience while keeping one canonical
deep guide plus one bibliography.

**Rejected alternative:** keep only the single long Industry Guide. It is
thorough but too long for a reader seeking their role's next step.

**Rejected alternative:** separate standalone sites per role. Splits search
visibility, duplicates maintenance, plus multiplies stale content.

**Rejected alternative:** a third "what to do" page duplicating guide
checklists. Dedupe gate plus editorial discipline prefer role pages that
link into canonical sections. Headings remain unique per page; role pages
cross-link rather than paste checklists.

**Rejected alternative:** RSA-led homepage. The December 2026 scare was a
timely worked example, not the subject of the site.

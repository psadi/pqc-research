# Publishing and CI decisions

## mise pins the SDLC tool versions

**Id:** 4116708f-c917-4fb8-85fb-102dcf01b599
**Type:** decision
**Status:** active
**Evidence:** confirmed
**Source:** maintainer direction, Dec 2026
**Revisit when:** mise registry names change, or a tool needs an out-of-band install channel

**Decision:** `mise.toml` pins Node 22 plus OpenCode 2.4.6. Local work runs
through `mise run dev|build|pdf|check`. The agentic CI job installs tools
with `jdx/mise-action` instead of ad-hoc global installs.

**Reason:** one file now answers "which Node, which OpenCode" identically
on a laptop and in CI. Drift between local Astro builds and CI builds
costs an afternoon per incident; pinning costs one file. Python for the
PDF build stays a system-level step (WeasyPrint needs system Pango
libraries that mise does not manage), documented in the workflow.

**Rejected alternative:** global npm installs plus `setup-node` alone.
That was the first CI shape: workable, but the OpenCode version lived in
workflow text, a second place to keep in sync with local practice.

## The agentic workflow opens a PR and never pushes to main

**Id:** 6ca5ba02-6ff2-43bb-b5cd-aed78c926868
**Type:** decision
**Status:** superseded
**Superseded by:** 577a8a00-0913-4e08-a64f-71b74bf74b4f
**Evidence:** confirmed
**Source:** maintainer direction, Dec 2026 (self-improving KB requirement)
**Revisit when:** the agent earns merge rights through a track record of
clean PRs, decided by a human

**Decision:** `.github/workflows/agentic-update.yml` runs OpenCode
headless (`opencode run --standalone --auto`) with the repo secret
`OPENCODE_API_KEY`, edits content inside `AGENTS.md` guardrails, validates
with the site build, regenerates all PDFs, then pushes one
`agentic/update-*` branch and opens a pull request. Credentials are not
persisted during the agent run. The token is attached only afterwards to
push the branch. Auto-merge exists as an explicit dispatch input, off by
default.

**Reason:** an autonomous researcher that can publish directly to the
live site will eventually publish a confident error. A PR keeps the speed
(loop runs weekly or on demand with a brief) while keeping a human on
verdicts, dates, and new sources. Secret scoping (dedicated key, spend
limit, agent-step-only env) bounds the blast radius of a bad run.

**Rejected alternative:** direct pushes to `main` from the agent. Faster,
and unacceptable for a site whose whole value is sourced claims.

**Rejected alternative:** a third-party OpenCode GitHub Action. The
direct CLI gives control over timeouts, credential lifetime, branch
naming, and the build/PDF gates without trusting another action with the
repo token.

## Agentic workflow pushes directly to main (docs collation, no MR)

**Id:** 577a8a00-0913-4e08-a64f-71b74bf74b4f
**Type:** decision
**Status:** active
**Evidence:** confirmed
**Source:** maintainer direction, Dec 2026
**See:** publishing-ci.md#the-agentic-workflow-opens-a-pr-and-never-pushes-to-main - 6ca5ba02-6ff2-43bb-b5cd-aed78c926868 - as of 2026-12-10

**Decision:** the agentic workflow commits validated content updates
directly to `main` in the same run, with no pull request gate. The gates
before that push are unchanged: content index consulted first, dedupe
check, site build, PDF regeneration, allow-listed paths only, agent runs
without persisted credentials, token attached only for the push.

**Reason:** this repository is public documentation collation. Agents
gather, deduplicate, and link already-published sources. There is no
product code to protect, and a review queue on every weekly cycle costs
more than the rare correction it would catch - the machine gates catch
mechanical errors, and git history makes any bad push revertible in one
commit. Observed in a live test run: the free-model agent completed a
corrections-only pass with no edits, then exited 1 on a cancelled
web-search input request, so the workflow now treats a written
AGENT_SUMMARY.md plus passing gates as completion evidence.

**Rejected alternative:** the PR gate from the superseded entry above.
Right instinct for code, wrong ceremony for docs collation. Revisit if
the repo grows executable product code, or if an agent error reaches the
live site and a human gate would plausibly have caught it.

## Allowlist caps raised to 24 files / 500 lines for broad scout updates

**Id:** 08a9d630-ec96-4179-afe8-0ec810812405
**Type:** platform
**Status:** active
**Evidence:** confirmed
**Source:** first full all-source scout run 31 Dec 2026 (run 52846799540): 19 changed files, 366 lines, all build/dedupe/MDX/domain/PDF gates passed, blocked only by 12-file cap
**Revisit when:** a normal update routinely exceeds 24 files or 500 lines, or agent output quality degrades

**Decision:** allowlist gate caps move from 12 files / 400 lines to
24 files / 500 lines per run. The allowlisted path set is unchanged.

**Reason:** the new one-stop hub spans fundamentals, role playbooks,
ecosystem, guide, analysis, references, graph plus the source registry, and
the scout-led refresh legitimately touches many of them in one pass. 19
files / 366 lines published nothing only because the old file cap assumed
a single-page weekly diff. All safety gates (protected restore, allowlist
paths, build, dedupe, MDX, domain, PDF churn guard) still enforce.

**Rejected alternative:** keep 12 files. It forces agents to split one
coherent update across multiple runs or drop valid role-page changes.

**Rejected alternative:** remove caps entirely. Caps bound blast radius
plus make runaway edits visible in the job log.


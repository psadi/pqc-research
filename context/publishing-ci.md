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
**Status:** active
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

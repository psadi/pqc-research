# Agentic workflow runs ledger

Purpose: one row per run of the agentic content update workflow
(`.github/workflows/agentic-update.yml`). This file is the dataset for
allowlist caps (audit C2, tuned after first broad scout run: 24 files / 500 lines per run) plus kill-switch
thresholds (audit C6).

Who writes it:

- The workflow commit step appends exactly one row per run, fail-soft: a
  ledger problem never fails the workflow.
- Agents must not edit this file. The protected-files restore step resets
  it from the base commit after the agent step. The workflow appends its
  row after that restore.
- Keep rows short. No transcripts, no copied summaries, no secrets.

Columns: Date (UTC) - Run id (GitHub Actions run id) - Trigger (event
name) - Result (`completed` / `pushed` / `no-changes` / `failed`) - Files
changed (count or commit ref; `-` when the row was written before staging)
- Notes (short: model, gate events, containment events).

Pre-ledger history: runs before this file existed are recorded in the
Phase 0 run-history table in `AUDIT_REPORT.md` (run ids 48390452624,
48390322997, 48389614344, 48386538718, 48384339190, 48383549197). Only
rows verifiable from git history are seeded below; unknowns stay marked
`unknown` rather than guessed.

| Date | Run id | Trigger | Result | Files changed | Notes |
| --- | --- | --- | --- | --- | --- |
| 2026-12-09 | unknown | workflow_dispatch | pushed | 0651564 | Small text diff plus PDFs (pre-churn-guard) |
| 2026-12-09 | 48386538718 | workflow_dispatch | pushed | 2bdf917 | PDFs only (pre-churn-guard) |
| unknown | 48390452624 | workflow_dispatch | no-changes | - | First Firecrawl-token run; summary gate passed |
| 2026-12-14 | 49373597396 | schedule | completed | - | agentic update |
| 2026-12-30 | 52707542678 | workflow_dispatch | completed | - | agentic update |
| 2026-12-31 | 52869443519 | workflow_dispatch | completed | - | agentic update |

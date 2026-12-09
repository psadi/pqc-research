# Contributing - PQC - Readiness, Where We Are

Thanks for being here. This site is a public collation of post-quantum
cryptography sources: standards, deadlines, deployment guidance, plus a
knowledge graph. Contributions that correct, update, or extend it with
primary sources are welcome.

## Ways to contribute

1. **Report an error (fastest, most valuable).** Open an issue with:
   - the page plus section you mean,
   - what is wrong or stale,
   - a link to a primary source that proves it (NIST, NSA/CISA, IETF,
     standards body, or the organisation's own statement).
2. **Suggest a source.** Same format as an error report. Say what claim or
   section it supports. Vendor material is welcome when labelled as such;
   pure marketing links will be declined.
3. **Fix or extend content by pull request.** Follow the rules below.
4. **Report a broken link or a wrong deadline.** Include the replacement
   official link when you have one.

## Content rules for pull requests

- Every factual claim needs a source link. Primary sources first using the
  hierarchy in `spec.md` section 4.
- Never renumber bibliography keys. Guide sources are `[S#]`, evidence
  analysis sources are `[A#]`. New sources take the next free number in
  their family.
- Check before you write: run `python3 scripts/content-index.py` and reuse
  the existing section, source entry, or graph node when the topic is
  already covered. Updates in place beat parallel new sections.
- Run `python3 scripts/check-dedupe.py` plus `npm run build`. Both must
  pass. If you change guide content, mirror it in
  run `mise run pdf` (the guide PDF generates from the built page - no manual mirroring).
- Style: English only. No em dash character (use a hyphen). No ", and" or
  "and, " constructions. Plain language first, jargon second.
- Vendor-neutral: describe industry patterns. Name a product only as a
  labelled example with a source link.

## Code contributions

- Tool versions are pinned in `mise.toml`. Run `mise install`, then
  `mise run build` plus `mise run check` before opening a PR.
- Workflows, scripts, layouts, `AGENTS.md`, plus `spec.md` are maintainer
  territory (see the scope section in `AGENTS.md`). Propose changes to
  them in an issue first instead of editing them in a PR.
- Keep diffs small, focused, and explained. One concern per PR.

## Automated updates

A scheduled agent re-checks primary sources weekly and pushes validated
documentation updates directly to `main` after build, dedupe, and PDF
gates pass. Human corrections via issues/PRs always win over automation.
If you are a rights holder and want material corrected or removed, see
`NOTICE` for the contact process.

## Licence

By contributing, you agree your contribution is licensed under CC BY 4.0
(written content) or MIT (code), matching `LICENSE-CONTENT.md` plus
`LICENSE`. Third-party material stays under its own terms - link it,
do not copy it wholesale.

## Conduct

Be respectful, assume good faith, and keep discussion on the evidence.
Disagree with sources, not people. The maintainer may close threads that
turn abusive or promotional.

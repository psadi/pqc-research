# Design decisions

## Graphite palette with a Ghostty-style three-column layout

**Id:** 49160c18-388f-4f6b-a911-c13c32e562ae
**Type:** decision
**Status:** active
**Evidence:** confirmed
**Source:** maintainer direction, Dec 2026 (Graphite.itermcolors scheme, Ghostty docs layout reference)
**Revisit when:** readability testing on phones or projectors says otherwise

**Decision:** colours come from the Graphite iTerm2 scheme (background
`#1C1E22`, foreground `#D2D6DC`, selection `#2E333B`, blue `#8DB4D0`, cyan
`#A8C6D4`). Dark mode uses those values directly; light mode is a
paper-toned derivation. Layout follows the Ghostty docs pattern: sticky
top bar, fixed left navigation sidebar, centered content column, sticky
right TOC rail with scroll-spy markers. Ghostty blue (`#4353ff`) marks the
active nav pill and TOC underline.

**Reason:** the maintainer supplied the scheme and the Ghostty reference,
and both solve real problems: graphite is calm in both themes, and the
three-column docs layout puts navigation, content, and section markers in
fixed places at any width. Screen space got reclaimed in iterations:
sidebars slimmed to 232px/248px, content stretched full-width between the
rails with fluid padding, header duplicate links hidden on wide screens.

**Rejected alternative:** the original light corporate blue theme. It
looked bland, wasted the middle column, and fought the dark-mode toggle.

## Diagrams carry a white backplate so dark mode cannot break them

**Id:** 2f9f45cf-6a10-4083-bef3-bf31aa826328
**Type:** workaround
**Status:** active
**Evidence:** confirmed
**Source:** incident - timeline labels unreadable in dark mode, Dec 2026
**Revisit when:** figures are redrawn natively in theme-aware SVG colours

**Decision:** every figure SVG starts with a white background rect, and
the layout CSS is global (`is:global`) so figure components actually
receive the `.fig svg` card styling.

**Reason:** figure text was drawn in dark inks for a white page (the PDF).
In dark mode the scoped layout CSS did not match component-owned SVGs, so
labels landed dark-on-dark. A backplate inside each SVG makes the figure
self-contained in web and print alike, at the cost of a light card inside
a dark page - which reads as a deliberate figure plate.

**Rejected alternative:** recolouring every SVG label per theme. More
code that must be kept in sync across web and PDF sources, for decoration
only. The backplate fixes contrast in one move.

## Logo wording is PQC - Readiness, Where We Are

**Id:** 4e5cca9a-72e7-4314-9fe1-792760347a8d
**Type:** decision
**Status:** active
**Evidence:** confirmed
**Source:** maintainer direction, Dec 2026
**Revisit when:** audience feedback prefers a plainer site name

**Decision:** the wordmark reads `PQC` with sub-line
`READINESS · WHERE WE ARE`, linking home from the header.

**Reason:** the site tracks readiness state - standards, deadlines,
rollouts, verdicts - not a problem catalogue.

**Rejected alternative:** `PQC - Issues, Readiness`. Accurate but
negative framing: it promises an issue tracker this site is not.

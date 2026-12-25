---
name: html-artifact
description: Use when building or revising self-contained HTML, as a file or rendered inline. Not for websites, built apps or simple diagrams.
---

Build one self-contained `.html` file that makes the subject clearer to see or use than prose, written for a viewer who is new here.

## Direction and hierarchy
- **Authority order:** Follow the user's explicit visual instructions first, then an existing project design system (`DESIGN.md`, tokens, existing components), then the subject and audience, then your own judgment.
- **Plan before coding:** Before writing CSS, settle audience and job, register (workmanlike for plans/reports/tools, editorial for explainers/decks), organizing layout, a small named color palette, type roles and the one place where interaction or motion carries meaning.
- **Subject-specific craft:** Avoid generic AI costumes (centered gradient heroes, uniform card grids with accent rails, decorative emoji markers). Before delivering, swap the subject for a neighboring topic: if the same composition would fit just as well, it is generic; give it one decisive move drawn from the subject itself.
- **Soft neutrals:** Avoid pure `#fff` white or `#000` black grounds unless requested: use tinted off-whites or light grays for light surfaces and soft charcoal for dark ones, with accessible contrast.
- **Every mark carries meaning:** Use numbering, dividers, badges and motion only when they carry real order, state or causality; if removing an element or animation loses no meaning or feedback, remove it. Keep status colors separate from decorative accents.
- **Visual-first disclosure:** Prefer visual structure (layout, diagrams, tables, controls) over walls of prose unless prose is the deliverable. Keep the core takeaway immediately visible, a few lines per item with generous spacing, and tuck detail behind `<details>`, tabs or toggles, and never make essential facts depend on hover.

## Engineering and delivery
- **Self-contained:** Inline essential CSS, JavaScript, data and required assets in one `.html` file so it opens cleanly offline with no build step and no external CDNs unless explicitly requested. Use system font stacks by default; embed custom fonts only when justified.
- **Theme through tokens:** Declare tokens on `:root`, reassign only tokens under `@media (prefers-color-scheme: dark)` (plus `:root[data-theme="dark"|"light"]` only when the page has a toggle), and give components token-only styles; single-theme is valid only as a deliberate choice.
- **Accessible by default:** Use semantic HTML, visible keyboard focus, keyboard-operable controls and `prefers-reduced-motion` handling.
- **Verify rendered output:** Open or render the artifact at wide and narrow viewports when tooling exists, exercise interactive states, fix overlap/clipping/console errors, and return the file path (or render it inline) plus a concise note on key choices.

## References
| Reference | Read when |
|---|---|
| `references/documents-and-decks.md` | Reports, briefs, one-pagers, plans, narrative explainers or slide decks: pages read in order |
| `references/interactive-tools.md` | Tools, calculators, forms, control panels or interactive prototypes: pages the viewer operates |
| `references/diagrams.md` | Diagrams of systems, architectures, processes, sequences, states, concept maps or ownership boundaries |
| `references/charts-and-data.md` | Charts, metric tables, dashboards or other views of quantitative data |

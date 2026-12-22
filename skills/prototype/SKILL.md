---
name: prototype
description: Use when asked to prototype, or when competing design or logic options must be built, seen or tried to judge them. Not for choices clear on paper.
---

Build throwaway artifacts that settle a concrete design or logic question fast.

## Choosing the shape
- **State the question first:** Write the exact question being tested in one line before building. If the choice can be ranked in one defensible sentence without seeing or running it, skip prototyping.
- **Pick realistic winners:** Build roughly 1–3 competing variants that could each realistically win. List weaker ideas instead of building them; fold a single good trait from a weaker idea into a toggle on a stronger variant.
- **Match output to the question:** For visual UI or interactive logic, read the matching reference; for interface design, use minimal side-by-side code variants with realistic call sites; for non-software questions, use side-by-side drafts (outline, model, wording).

## Building
- **Throwaway and zero-friction:** Place prototypes in one marked folder outside anything that gets built, published or shipped, runnable in one command or a double-clicked file.
- **Never a live datastore:** Keep state in memory, or in a clearly marked scratch store or local file when persistence is the question.
- **Skip production polish:** Omit tests, broad error handling and premature abstractions.
- **Show the state:** Surface the relevant state visibly on every action or variant switch.

## Capture
- **Report findings:** State where each design fought back, what fell into place, and any clear recommendation (optionally run a fresh-eyes review on competing variants).
- **Capture the verdict:** State the chosen option in the reply (and as a decision record only if hard to reverse); implement the winner only when asked.
- **Keep deliverables clean:** Keep throwaway variants out of the deliverable: archive them on a throwaway branch if version-controlled and worth keeping, else delete them.

## References
| Reference | Read when |
|---|---|
| `references/ui.md` | Visual questions: layout, visual hierarchy or how an interaction looks and feels |
| `references/logic.md` | Behavior questions: a state model, business rules, workflow or data shape to click through |

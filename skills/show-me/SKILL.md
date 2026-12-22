---
name: show-me
description: Use when an inline visual helps the user grasp a structure, flow, comparison or change clearer than prose. Not for standalone HTML files.
---

Make the idea visible inline so the reader grasps structure, relationships, sequence or change at a glance without reconstructing it from prose.

## Choosing the view
- **Smallest sufficient view:** Pick the simplest visual form that exposes the key point. Combine views only when each adds a distinct insight; never repeat the same content in two formats.
- **Layer complexity:** When one picture would overload the reader, start with an overview and follow with focused views of the relevant parts. Keep each view to a few moving parts.
- **Lead with the visual:** Put the diagram, table or sketch first (or one takeaway line above it) and keep supporting prose brief beside it.
- **Stands on its own:** If the visual does not carry the point without the prose, simplify it.

## Medium
- **Prefer native inline forms:** Use Markdown tables, Mermaid diagrams, annotated trees, schematic diffs (`diff` with enough surrounding context for ownership/nesting) and aligned text sketches before heavier media.
- **Mermaid:** Put it in a top-level fenced `mermaid` block and check its syntax; claim it renders only if you rendered it, and fall back to a readable text sketch where the viewer cannot render it.
- **Signal without color:** Use alignment, spacing, grouping and labels so meaning holds without color or theme assumptions.
- **Know when to escalate:** Honor explicit inline requests. Otherwise, when layout, progressive disclosure or interaction materially beats an inline view, switch to a standalone HTML artifact. Reserve image generation for imagery these forms cannot express.

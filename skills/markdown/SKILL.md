---
name: markdown
description: Use when creating or editing Markdown notes and files, or condensing source material into a Markdown overview. Not for agent instructions.
---

Make Markdown notes easy to scan while preserving substance and minimizing the context a reader must retain; project conventions win where they conflict.

## Structure and spacing
- **Headings:** Use H2–H4 in bodies with descriptive topic headings; never use H1 in Obsidian notes, whose filename is the title. Start any short lead directly with the point or function instead of repeating the heading as the subject.
- **Grouping:** Group related bullets under meaningful subheadings; aim for at most three bullets directly under a heading and exceed five only when splitting would hurt clarity.
- **Whitespace:** Inside an Obsidian vault (an ancestor folder contains `.obsidian/`), omit blank lines before headings; outside Obsidian, put one blank line before each heading except directly below another heading. Omit blank lines after headings and extra blank lines elsewhere while keeping spacing required for valid rendering.

## Text and emphasis
- **Length:** Keep each paragraph and bullet to roughly two rendered lines (~50 words max), splitting semantically rather than forcing line breaks.
- **Labels:** Start bullets with `- **Topic:** explanation` where the bold label captures the point's essence so readers can locate it quickly.
- **Restrained emphasis:** After a bullet's label, use `*italics*` sparingly for genuine emphasis, never additional bold.
- **Tables and visuals:** Use tables only for real comparisons with short cells (move long cell content into headed bullet groups), and add small diagrams or sketches only when they clarify relationships without repeating prose.
- **Coverage:** Keep essential reasons, conditions, distinctions and uncertainties explicit; cut repetition and filler, never correctness or completeness.

```markdown
## Recommendation
Keep the conclusion and its reason together.

### Evidence
- **Status:** Proposed behavior; *not yet verified*.
```

## Review
- **Read it as the reader:** Verify factual claims against available sources, then reread the finished note and revise until it is compact, coherent, complete and easy to scan: labels, emphasis, grouping, lengths and whitespace.

## References
| Reference | Read when |
|---|---|
| `references/overview.md` | Condensing slides, PDFs, lectures or reference material into a structured overview or study note |

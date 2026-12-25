---
name: writing-docs
description: Use when writing, restructuring or auditing documentation for a project or product. Not for chat or general prose.
---

Structure documentation so every page does one job, every fact has one home linked with a one-line gloss, and every example is true at the commit that lands it.

## Structure (Diátaxis)
- **One mode per page:** Tutorial (learning by doing; every step shows a visible result), how-to (steps to one goal; assume competence), reference (dry, complete, mirrors what it describes) or explanation (why and trade-offs; the only place for opinion). Split and link instead of mixing.
- **Open with the reader's problem:** Start each page with what it solves and for whom.
- **Working quick start:** When readers use or run the subject, give each primary mode a shortest path that ends in a verified working result, linking concepts to Tutorial or Explanation and symbols to Reference.

## Sentences and accuracy
- **Tired-engineer test:** Write so a tired engineer understands on the first read: "you", present tense, commands for steps, the condition before the instruction, the real symbol or command name, and specific consequences ("a column rename fails the build", not "schema changes can cause issues").
- **Verify every example:** Run or check every example, command, figure and count against the current source, and include the command that regenerates any generated listing.
- **Automate drift checks:** Where CI exists, run example execution, link resolution and reference coverage there; add redirects when public URLs move.

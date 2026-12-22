---
name: decisions
description: Use when making or reversing a hard-to-reverse choice, or asked why something is built this way. Not for runtime walkthroughs.
---

Keep project decisions durable and non-stale via `Decision:` trailers in git history, or `DECISIONS.md` where there is no repository.

## Recording
- **When to record:** Record a decision only if all three hold: it is hard to reverse, a future reader would be surprised by it, and it came from a real trade-off.
- **Where:** Put it in the implementing commit when you commit (an empty commit if no file changed); otherwise hand the trailer over with the work.
- **Format:** Give context and rejected alternatives in the body, a one-line `Decision:` trailer stating what and why, and `Supersedes: <hash>` when replacing an earlier decision.
- **Without a repository:** Offer a local `git init` once; if declined, append date, context, alternatives, `Decision:` and `Supersedes: <date>` to `DECISIONS.md`.
- **Preserving on squash:** When squashing commits, preserve the rationale and place every `Decision:` and `Supersedes:` line in the final trailer block.

## Checking history
- **Answer from the record:** Inspect the commits that introduced or changed the target (else `DECISIONS.md` and file history) plus linked discussions. Cite what authors wrote, mark inferences clearly, and state what the record leaves open.
- **Check before reversing:** Before removing, redesigning or reversing a consequential choice, inspect its history, name any recorded decision and state what has changed since.
- **Listing decisions:** `git log --grep='^Decision:'` lists candidates; confirm the line sits in the trailer block. Otherwise read `DECISIONS.md`. A reversal may be missing from the list, so check later commits to the affected files, and trust the code over the list.

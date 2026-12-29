---
name: align-intent
description: Use when it is unclear what the user wants, to find or choose an idea, or to agree on what to build and why. Not for tasks that are cheap to undo.
---

Align on what to produce and why (leaving how to build it to implementation or approach design) by proposing concrete choices instead of open-ended questions.

## Offering
- **When to offer:** When not explicitly invoked, offer in one line at the end of a reply if a request lacks who, why, success or its binding constraint and a wrong guess would be expensive.
- **Once per task:** Offer at most once per task and stop offering for the session after a decline; start rounds only if the user accepts. Work already running may continue, but implement no proposal before the round is settled.

## Preparing proposals
- **Research facts first:** Look up everything you can verify in the workspace or environment. Never ask the user for facts you can find yourself.
- **Work the decision frontier:** Map unresolved decisions whose prerequisites are settled; leave downstream choices that depend on an open item for a later round.
- **Propose, ordered by impact:** State your best concrete proposal for each decision (numbered `1, 2, 3...`), ordered by how much changes if the user pushes back. Aim for roughly 4–8 proposals per round.
- **Attach collapsed background:** Pair each proposal with a rationale and only meaningfully distinct, genuinely viable alternatives (`A, B, C`). Put rationale and alternatives as indented sub-bullets in Markdown; use HTML foldouts only inside an HTML artifact.

## Running rounds
- **Track state in one line:** Start every follow-up round with one line: decided, still open, and confidence (for example, `Decided: 1–3. Open: 4. ~60%, missing: who uses it`).
- **Probe "should want":** When an answer is a convention or buzzword ("scalable", "the standard way"), ask what they would want if they didn't have to justify it to anyone.
- **"Whatever you think" is a yes:** Take your own proposal, list it as decided and move on.
- **Honor the cursor:** If the user pushes back on item `N`, assume they stopped reading there. Carry open proposals forward, recomputing and re-presenting downstream items in the next round.

## First-round reply legend
- **Show once:** Include this legend at the end of the first round only and omit it on later rounds.

| Reply | Meaning |
|---|---|
| `accept` | Accept all visible proposals |
| `3b` | Accept 1–2, choose alternative `B` for 3 (assumes 4+ unread) |
| `accept, unsure about 4` | Accept 1–3, discuss 4 (assumes 5+ unread) |
| `implement` | Accept visible proposals and move to the summary, or start executing if scope is settled |

## Converging
- **Stop at ~95% confidence:** Stop when you can predict the user's reaction to your next three proposals and every material decision is settled or deferred. If rounds stop raising confidence, name what is missing and ask whether to proceed on it as a stated assumption.
- **Summarize scope and non-goals:** Restate the settled direction, deferred choices and **out of scope** concisely in the user's own terms.
- **Confirm before executing:** Wait for explicit confirmation before starting downstream work; proceed directly only if the user sent `implement` with no open decisions left.

## References
| Reference | Read when |
|---|---|
| `references/ideation.md` | Exploring rough ideas, or finding or choosing a project, topic or product. Read it before you research or score the ideas |

---
name: audit
description: Use when asked to audit, simplify or harden a whole project or area that grew over time. Not for one diff or proposal, a task's finishing pass or a known bug.
---

Break the framing a project grew up inside by judging it from the outside, then report evidenced, risk-rated proposals instead of changing it.

## Scope
- **One lens per run:** Every run uses the outside-in questions below; add at most one lens reference, only when the user asks for architecture or hardening. State lens, scope and what you will leave out in one line.
- **Hotspots first:** Without a named area, start where history shows churn: files that keep changing, fix-on-fix commits, reverts and workarounds; widen only when change is scattered. Without history, start from recent changes and the user's pain points.
- **Read the record:** Read recorded decisions, the glossary and agent instructions in scope before judging. Re-open a recorded decision only when the friction is real, saying what changed since.
- **Report, don't change:** Change nothing during the audit, and keep the report outside the project unless asked; picked items become ordinary work afterwards.

## Outside-in
- **Blank-page test:** Ask "if we built this today, knowing what we know now, what wouldn't exist?" Sketch the design the current requirements and observed usage call for, then diff it against what exists.
- **Fresh eyes:** The builder is inside the framing. Explore with a fresh read-only context (subagent or second model) given the project but not its history or your reasoning; without one, say so and read it cold, top down.
- **Delete before improving:** Prefer deleting over simplifying, simplifying over optimizing, optimizing over automating: ask what can go entirely, then what gets simpler once it is gone.
- **Test the assumptions:** Name what the current shape assumes (who uses it, at what scale, what must stay compatible) and mark each verified (you read or ran it) or guessed.
- **Meet it as its consumer:** Judge the result as a strict newcomer meets it, without internals or history. When a part needs a note, label or caveat to make sense, propose fixing its structure instead.

## Findings
- **Evidence or drop:** Cite `file:line`, a concrete case or a measurement, plus the cost it causes today. Drop findings that only relocate complexity, serve hypothetical extension, enforce style consistency or shave a few lines.
- **Name the gain:** Say what the proposal deletes or which question it makes faster to answer; "cleaner" or "easier to maintain" is not a gain.
- **Rate the risk:** **low**: provably equivalent (existing checks or an output diff show nothing observable changes); **mid**: behavior could change, so give the smallest input that would break it; **high**: touches contracts others depend on, stored data or anything irreversible. Mid and high name the end-to-end proof required before landing.
- **Two per area:** Keep at most the two strongest findings per area.
- **Recheck and merge:** Recheck every finding against the current files, merge duplicates and assign each to one area before reporting.

## Report
- **Rank, then ask:** Rank by impact, confidence, effort, risk and prerequisites, lead with one top recommendation, then ask which items to pursue.
- **Report coverage:** Record "nothing worth changing" as coverage and list areas you did not reach instead of implying they are clean.
- **One change per item:** Each picked item lands as its own verifiable change, deletions before reshapes.
- **Record lasting rejections:** When the user rejects a candidate for a reason that will still hold, offer to record it as a decision so the next audit does not re-suggest it.

## References
| Reference | Read when |
|---|---|
| `references/architecture.md` | Architecture audits, on request: modules, ownership, duplicated facts, hidden lifecycles, dependencies |
| `references/hardening.md` | Hardening audits, on request: late-surfacing mistakes, unchecked invariants, failure paths, lying checks, agent blast radius |

---
name: learn-from-mistakes
description: Use for retrospectives or recurring mistakes needing a guardrail, or offer once when user frustration signals repeated friction. Not for one-off fixes.
---

Turn repeated friction and session failures into durable structural guardrails rather than fragile prose reminders.

## Procedure
- **Offer once on friction:** When not explicitly invoked and user frustration or recurring friction surfaces mid-task, offer in one line at the end of a reply to run a retrospective in a separate follow-up so you do not derail current work; offer at most once per task and stop for the session after a decline.
- **Group into failure classes:** Cluster related issues into root-cause classes instead of patching isolated symptoms; drop transient details (SHAs, versions, counts) that will not hold in six months.
- **Fix at the highest level (shift left):** Prefer removing the cause as early in the process as possible: structure (single owner, template, schema or type) first, then an automated check whose message names the fix, then a test or checklist, and prose rules last: nothing fails when an agent skips them.
- **One level is enough:** If a structural fix holds, use only the structural fix; once a higher-level check makes a mistake impossible, delete its prose rule.
- **Prove every new guardrail:** Show that each new automated check or test fails on a real past mistake, passes a clean control, and fails when it cannot run (never silently green on missing tools or zero matched files).
- **Record the class:** Record each new guardrail's class in its commit as a `Prevents: <class>` trailer so `git log --grep='^Prevents:'` lists them; without a repository, append dated entries to `CORRECTIONS.md`.

## Proposal
- **Route taste:** Send style, tone and format corrections to the personal skill that owns that taste (`writing-prose`, `markdown`) rather than to checks.
- **Propose first:** Present **Accepted** (class, evidence, chosen level, why a higher level could not hold, concrete edit), **Rejected** (reason) and **Backlog** (checks or eval cases), and wait for approval before modifying skills or guardrails.

## References
| Reference | Read when |
|---|---|
| `references/session.md` | Retrospectives on one session: the current one by default, or one the user names |
| `references/repeat.md` | Recurring mistakes, or auditing project history for repeat failure classes |

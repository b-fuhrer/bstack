---
name: adversarial-review
description: Use when reviewing or before finishing high-impact, irreversible, ambiguous or unverified work. Not for routine review.
---

Subject high-stakes work (plans, analyses, models, docs or code) to fresh-context adversarial scrutiny where only evidenced findings survive.

## Frame and dispatch
- **Contract and blast radius:** Hand over the smallest reviewable unit (a diff, before/after copies, or a short proposal), its intended contract, and where breakage hides beyond grep: data formats, stored data, downstream consumers, timing and teardown. Strip your own reasoning, not evidence.
- **Fresh adversary:** Give that package to a read-only fresh subagent or second model with the brief "Break this: find real defects, broken consumers, contract mismatches and dead weight; never validate." If none is available, say so in one line and verify directly.
- **Don't trust your own write-up:** A review that sounds right reads as convincing whether or not it is true. Name the one fact safety depends on and push it down this ladder as far as is cheap: asserted, cited `file:line`, failure walked through, check run, reproduced live. Say where it stopped; short of "check run" it is unproven.

## Reviewer standard
- **Require proof:** A finding counts only when the reviewer shows the failure can actually occur via a check, counterexample or concrete reachable path (`file:line`). List suspected defects without that proof separately as `unproven`, one line each. Leave out pure taste.
- **Cut weight and weak checks:** Flag unneeded parts, speculative guards and low-value checks. Ask for a new test or check only when naming the realistic failure and why existing verification misses it.
- **Classify findings:** `blocker` (breaks correctness, safety, security or data integrity), `should` (real defect users or callers will hit) or `nit`, with no target count.
- **Approve on net health:** Approve when quality improves and no proven `blocker` or `should` remains; taste never blocks. Stop early when only nits remain.

## Reconcile and rounds
- **Verify before accepting:** Re-read the artifact against every finding; the reviewer decides whether a finding is proven, while the author decides the smallest structural fix (preferring types or invariants over extra guards).
- **Bound the loop:** Default to one review round. Run a second round (at most once) only for a disputed `blocker` with concrete grounds: a contradicting check, a missing `file:line` fact or proof the fix breaks a requirement.
- **Settle cleanly:** After round two, the reviewer's ruling stands for reversible changes. Escalate to the user only for irreversible changes or priority disputes, as a short choice with a recommendation.

---
name: debugging
description: Use when diagnosing a bug, failure, crash, wrong output or unexpected behavior. Not for routine feature work or optimizing code that already works correctly.
---

Build a tight failing reproduction first, isolate the root cause with falsifiable probes, and fix the fault at its origin.

## Build a tight loop
- **Reproduce before fixing:** Spend disproportionate effort getting one fast, reliable check (command, test, or scripted browser step with a screenshot) that fails on the exact reported symptom (deterministic by default, or a measured high reproduction rate via stress/looping for flaky bugs).
- **No fix before a red check:** Read only enough code to construct the loop; do not guess fixes before a red-capable check exists: with one you will find the cause, without one staring at code won't.
- **Stop if no loop is possible:** If you cannot reproduce it, list what you tried and ask for environment access, redacted artifacts or temporary instrumentation.
- **Redact secrets in captured output:** Strip credentials and auth headers before showing logs, traces or repro commands.
- **Minimize the repro:** Shrink inputs, steps and config one cut at a time until every remaining element is load-bearing for the failure.

## Hypothesize and fix
- **Test falsifiable hypotheses:** Form competing explanations before probing, each with a concrete prediction ("if X is the cause, changing Y will make it pass/worse"). Probe one variable at a time using a debugger or uniquely tagged temporary logs.
- **Attack the premise:** If two or more fixes sharing one assumption fail the same gate, stop fixing, write down that assumption and test it directly before trying another fix, starting with which cases fail rather than how much.
- **Fix the root cause, not the symptom:** Trace back to the first wrong decision. A guard, retry, clamp or caught error is a fix only when the state is legitimate; if it should never exist, fix what produced it.
- **Fix the pattern, not the instance:** Find every place with the same fault.

## Lock down and clean up
- **Lock down with a regression check:** Turn the minimized repro into a failing test at a real seam, watch it fail for the predicted reason, apply the smallest fix, then rerun both the test and the original un-minimized repro.
- **No clean seam:** If no clean seam exists or a permanent test would need brittle mocks or heavy infrastructure, verify with the executable repro and note the seam gap instead of adding a bad test.
- **Remove all debug scaffolding:** Delete temporary probes, tagged logs and throwaway scripts before finishing.
- **Report the proven root cause:** State it in your report, and in the commit message when you commit.

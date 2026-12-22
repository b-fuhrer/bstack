---
name: check-numbers
description: Use when scrutinizing numbers, research or survey claims, evals, benchmarks or speed claims. Not for arithmetic, exact lookups or verification suites.
---

Treat every number, claim or speedup as guilty until you know how it was measured and how much it varies.

## Rules
- **Set the bar first:** Before comparing, state the decision, the smallest change worth acting on, and the run-to-run noise. Flag a threshold chosen after seeing the result.
- **Ask what else it measured:** Check the primary source, query or harness for what was counted and what was left out. Rule out whatever could reverse the decision (definition, denominator, cohort, window, failures); recompute like for like or name the gap.
- **Ask "why not double?":** For throughput, latency or capacity, name what limits the number, from a profile or counters taken during a run, never from reading code.
- **Compare evals in pairs:** When models or agents score differently, check that the tasks were really completed, and compare repeated trials on the same cases.
- **Give a verdict with evidence:** Name the number, unit, conditions, run count and spread. A difference inside the noise is unmeasurable; missing decisive evidence means inconclusive. A one-run estimate is fine if labeled as one.

## References
| Reference | Read when |
|---|---|
| `references/benchmarks.md` | Benchmarks: measuring a baseline, comparing speed between candidates, or making or checking a speed claim |

Speed baselines, bars and claims belong to `check-numbers` (`references/benchmarks.md`).

## Diagnose
- **Measure the symptom:** Reproduce it on representative inputs, keeping synthetic and field data distinct. Measure the underlying resource the workload actually consumes, not just wall time or CPU.
- **Falsifiable hypothesis:** From first principles, name what could limit it (compute, memory, I/O, locks, queueing), then try to disprove it with USE or RED, traces, on- or off-CPU profiles or query plans, ruling out backpressure and unrelated load.
- **Largest share first:** Attack the largest causal share farthest from its optimum (bounds via `check-numbers`).
- **Flat profile trap:** Before calling code optimal, check sampling coverage and wait attribution per phase or path; truly flat means unnecessary work.

## Fix measured hotspots
- **Pools:** Find held connections (checkout latency, checked-out count, hold time) before enlarging.
- **Indexes:** Adopt only with before/after query plans and write cost.
- **Caches:** Prove key completeness, freshness and invalidation so results never change.

## Experiments
- **One variable:** Change one reversible thing under fixed command, workload and budget; remeasure combined; keep only what clears the `check-numbers` bar with green checks; revert the rest.
- **Prior attempts:** Before repeating a costly idea, check its issues, PRs or benchmarks and revalidate old numbers.
- **Evidence:** Log trials (baseline -> result, verdict, reason) in uncommitted scratch, never a tracked `PERF.md`; record a win's number, runs, revision, command and limiter in its commit, PR or benchmark artifact.
- **Regression guard:** Only for real user-facing risk, in existing CI or monitoring, variance-tolerant; recheck firings against a fresh baseline.

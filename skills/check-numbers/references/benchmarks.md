## Designing fair runs
- **Control noise and drift:** Run on a quiet host, record load and environment, match realistic input sizes, contention and initialization or cache state, and interleave comparable sides when drift is possible.
- **Tune both sides fairly:** Give credible alternatives comparable tuning for the workload. If a necessary tuning or equivalence check cannot be done, withhold an adoption winner and report only a scoped "as configured" result.
- **Run enough repeats:** Use five runs per side as a practical starting floor for short benchmarks (not a significance threshold); report median, spread and run count, and collect more runs when sides are close.

## Proving the limiter and work
- **Test the limiting resource:** Use a separate diagnostic run to map the bound to a resource or code path, confirm the load generator or instrumentation did not set the result, and revisit the limiter if a proposed fix leaves the number flat.
- **Compute the upper bound:** Check savings against the changed slice's share and physical limits (if a slice was 10% of serialized elapsed time, removing it cuts elapsed time by at most 10% or ~1.11x; a 2x claim means changed workload, another mechanism or a broken measurement).
- **Check physical limits:** Check that CPU time per item times the claimed rate fits the available core-seconds, and that bytes moved fit the bandwidth.
- **Count work and errors inside the run:** Prove equivalent work completed inside the timed boundary and outputs match required behavior (a fast error or unconsumed generator can win a timer-only harness). Print completed-work and error counts in every repeated harness run.
- **Pair micro with end-to-end:** Pair a component speedup with the realistic user-facing path and quantify the component's share before promoting the claim.

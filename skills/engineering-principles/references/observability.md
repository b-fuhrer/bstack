## Signals
- **Questions first:** Name two to four questions someone debugging production will ask; every signal must answer one. Metrics show that something is wrong, traces where, logs why.
- **Log at the edges:** Keep decision and domain functions pure, returning structured outcomes or reasons instead of logging internally; emit structured logs with stable event names at I/O boundaries, with a correlation ID wherever a request, job or trace context exists. Never log secrets or personal data.
- **Metrics:** Use bounded label values only; record latency as distributions (histograms or samples) and compute percentiles over the aggregated workload, never averages or per-process quantile gauges.

## Alerts and proof
- **Alerts:** Alert on symptoms users feel, only when someone must act, each with a short runbook.
- **Verify:** Induce a failure and find it through telemetry alone.

## Inspect the project
- **Observe before asking:** Inspect the project to determine what outputs or surfaces matter, how it builds or runs, what checks already exist, what proof can be captured and whether parallel runs need isolation. Ask the user only what cannot be observed.
- **Require a working base:** Resolve environment or harness setup issues within verification scope, and report underlying build, startup or data blockers with the exact failing check before building verifiers on top. Never weaken a check to pass missing preconditions.

## Build and prove
- **One documented entry point:** Provide executable verification entry points with verbatim commands documented in one guide.
- **Launch, doctor, cleanup:** For stateful or server-backed projects, include `launch` (usable state from clean data), `doctor` (one read-only health/ownership check) and `cleanup` (tearing down only started instances while preserving a named evidence directory for logs, screenshots or clips).
- **Seed a coverage map:** Create an index plus files for the top 3–5 critical journeys, outputs or invariants, each stating what is checked, how to reach or run it, what observable proof confirms success (including side effects) and known gotchas.
- **Run end to end once:** Execute setup/launch, health check if applicable, at least one mapped check, evidence capture and cleanup.

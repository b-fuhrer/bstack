---
name: engineering-principles
description: Use when designing, building or reviewing technical systems (software, data, infrastructure or architecture). Not for pure prose, non-technical work or tiny mechanical edits.
---

Builds on `working-principles`; this adds only what is specific to engineering.

## Principles
- **Push guarantees down to the artifact:** Enforce every invariant as close to the artifact as it holds: structure and types first, then static checks and linters, then tests, then runtime checks, prose last.
- **Use the project's gate:** Before changing anything, check how the project builds, tests, lints and gates merges. Run focused checks while working and the full gate before finishing (with none, use the stack's standard check command and say so).
- **Shape before logic:** Settle core structures, contracts and boundaries before implementation. For anything non-trivial, sketch two distinct shapes and pick the one where each piece of state has one owner, each task one way, and callers know least.
- **Redesign, don't patch:** When logic gets convoluted or workarounds repeat, redesign the shape instead of patching.
- **Minimize reader load:** Reader load has two independent axes: layers to trace between the question and the answer, and hidden or mutable state to hold in their head. Guard both. A new reader should answer "where does X come from?" and "what can change X?" in under 30 seconds; if not, cut layers or cut state.
- **Invalid states unrepresentable:** Make wrong combinations impossible to express instead of checking for them. Use the highest level that works: one owner and write path per state, then data shapes and store constraints, then schemas or types, then runtime checks.
- **Untrusted until parsed:** Trust follows who wrote a value, not which channel delivered it: validate and parse untrusted values (user input, model output, env, argv, shared files, job payloads) into strict domain representations once at the boundary; inside, trust them and don't re-validate.

## References
| Reference | Read when |
|---|---|
| `references/code.md` | Writing or reviewing source code: structure, types, functions, errors, comments |
| `references/design-and-boundaries.md` | Module boundaries, interfaces callers depend on, or a hard-to-reverse design; data models, schemas or domain rules; a flag or branch that must stay in sync with others |
| `references/testing.md` | Writing, changing or pruning tests |
| `references/multi-step-changes.md` | Refactors, sweeps, migrations, rewrites, removals or deprecations: changes landed in several verified steps |
| `references/concurrency-and-retries.md` | Concurrent writers, crash recovery, retries, at-least-once delivery or duplicate requests |
| `references/security.md` | Untrusted input, auth or tenant data, money, outbound URLs, agent tools, or deleting or overwriting input-derived paths |
| `references/observability.md` | Logs, metrics, traces or alerts, or code that fails out of sight: background jobs, external calls |
| `references/performance.md` | Slow paths: profiling, hot loops, caching, query plans, pool sizing or iterative speed experiments |
| `references/demo.md` | Preparing visual or recorded proof of the real app for a PR, UI change or unsupervised run |

Find where a mistake would surface late or never, and propose moving its discovery earlier at the highest level that holds.

## Correctness
- **Time to discovery:** For each realistic mistake, ask where it is caught first (types, lint, tests, CI, production, never); every "production" or "never" is a finding. Recurring agent mistakes go to the `learn-from-mistakes` procedure instead.
- **Past fixes:** For each fixed bug in history, check that something would fail if it came back; a fix without such a check is a finding, and a bug that was a class gets a property test.
- **Invariants enforced by hope:** List what the code relies on that nothing checks (ordering, uniqueness, non-empty, single writer, runs once), then propose the highest-level enforcement or show a counterexample.
- **Happy-path debt:** Find what only works when inputs are small, data arrives fast, nothing fails, lists are not empty and nothing runs twice. Report only failures you reproduced, never ones predicted from reading code.
- **Checks that lie:** Find tests that still pass when behavior breaks, slow tests with little signal, and checks that need retries or wider timeouts (each hides a bug). Prove a suspect check by planting a real break in a throwaway copy: one that stays green is lying.

## Agent blast radius
- **Reach:** Check what an agent working here could destroy: tests or scripts pointing at production data, readable production credentials, deletes from unguarded variables, infrastructure without deletion protection, and automation running agents on untrusted input while holding secrets.
- **Rules nothing enforces:** For every prose rule ("never", "ask before", "code freeze"), name what enforces it outside the model, and propose a real control for each safety rule.
- **Hazard in the output:** When a risky command must stay, make its own output name the hazard and its consequence; an agent reads the output it acts on, not the rule it skipped.
- **Setup reach:** Flag unpinned tool servers, unknown hooks, permission-bypass modes and hidden Unicode in rule files. Report names and paths only, never secret values.

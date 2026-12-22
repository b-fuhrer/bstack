## Adopting in an existing codebase
- **Recover reality:** Pick one painful entity. Inventory every writer (jobs, callbacks, imports, admin paths), group live data by status and flag combinations (impossible rows are the real bug list), and pin current behavior with characterization tests.
- **Funnel, then shadow:** Route all writes through one function without changing behavior, add a direct-write check, and compare the transition function's verdict and resulting state against the legacy outcome from the same pre-state.
- **Cut over on full coverage:** Cut over once every inventoried writer and transition has been seen and every mismatch is classified as a missing transition or a real bug.
- **Enforce and retire:** Enforce the transition function, replace scattered `status in (...)` checks with named predicates on the owner, and migrate flags into one state column via expand, migrate, contract.
- **Keep only if it pays:** Spread it beyond the pilot only if it visibly cuts sequencing bugs or review effort.

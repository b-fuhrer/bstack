Applies the `engineering-principles` standard across a whole codebase; this adds where to look and what counts as evidence.

## Structure
- **Friction walk:** Trace two or three real questions through the code ("where does X come from?", "what can change X?") and note where the answer crosses many small modules, meets an interface nearly as large as its implementation, or depends on how an extracted helper is called. Apply the deletion test to each suspect: would its complexity vanish, or reappear across callers?
- **Copyable wrong ways:** List duplicate implementations, legacy paths and dead code that a newcomer or agent would copy as the right way. Each is a deletion candidate; the target is one supported way per task.
- **Facts and identities:** Find facts stored or computed in two places and drifting, hand-synced lists, and objects referenced without a stable canonical ID.
- **Hidden lifecycles:** Status fields, coupled flags and the same status check in several places mark an implicit state machine. Show one reachable invalid combination as evidence and propose making the worst one explicit.
- **Dependencies:** Focus on heavyweight, lightly used, overlapping or high-churn dependencies (not vetted core foundations); for each suspect, choose remove, consolidate, replace or build a small own version, weighing its cost (size, upgrade churn, supply-chain reach) against how much of it is used.

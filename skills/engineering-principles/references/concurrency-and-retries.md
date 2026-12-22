## Shared state
- **Separate before serializing:** When actors may write the same target, give each its own structurally and never by instruction, merging where the result is read. Serialize only when a single shared writer is a real invariant.

## Retries and crashes
- **Converge:** Make state-changing operations read the current state and apply only the difference, so any number of runs from any stopping point ends correctly. Test it: run twice, and kill the process at every step (a raised exception is not a crash, a mocked transaction is not a rollback).
- **Leftovers:** Make anything a run leaves behind recognizable as stale. Write to a temporary location, then move it into place.
- **Three outcomes:** An external effect succeeds, fails or ends unknown. Record the durable intent before calling out, and assume at-least-once delivery.
- **Idempotency keys:** Derive the key from the intent, not the attempt. Claim it atomically through a uniqueness constraint, never check-then-act. Reject a reused key with a different payload.

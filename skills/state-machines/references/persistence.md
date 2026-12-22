## Atomic persisted transitions
- **One transaction per transition:** Atomically claim the idempotency key with its payload hash, run a conditional update on `(id, state, version)`, then write state-coupled fields, the transition log and outbox rows. If zero rows match, roll everything back.
- **Effects after commit:** The effects `transition` returns become outbox rows in that transaction; a worker delivers them to idempotent consumers after commit and retries until done.
- **Stable codes:** Store stable state codes; evolve them with expand, migrate, contract.
- **Decode at one boundary:** Turn a stored row into the typed state in one function that rejects unknown codes and missing state-coupled fields instead of defaulting, and back it with database `CHECK` constraints for writers that bypass the code.
- **Logs and compaction:** Frame appended records so an incomplete tail is ignored safely; compacted snapshots must preserve replay history and behave identically after restart.

```text
apply(id, event, ctx, key):
  transaction:
    claim key with payload hash (atomic try_insert)
      taken, same hash, completed   -> return stored result
      taken, same hash, in progress -> reject RetryInProgress
      taken, different hash         -> reject IdempotencyConflict
    state = decode(load(id))                        else reject CorruptRow
    next, effects = transition(state, event, ctx)   else reject with its typed error
    update code and fields of next, version + 1
      where id, state code and version unchanged    else rollback & reject Conflict
    append transition log and effects as outbox rows; store result on key
```

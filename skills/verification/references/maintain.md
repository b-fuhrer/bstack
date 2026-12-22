## Outcomes and source audit
- **Report one outcome:** End every pass with **clean** (full source and live coverage, no edits needed), **changed** (proven doc, map or verifier fixes ready to review) or **blocked** (coverage or safe execution could not finish, naming the exact blocker).
- **Reconcile map and source:** Check the coverage-map index against its files, then inspect each mapped item against current source material (using concurrent read-only readers when practical) to flag drift and gather one live check recipe per item.
- **Sweep churn for gaps:** Sweep recent churn (git log, else recently modified files) for unmapped outputs or surfaces.

## Mandatory live pass and triage
- **Run every mapped check live:** Even when source looks clean, execute every mapped verification item using the project's own setup model.
- **Doctor before driving:** For stateful or running targets, run `doctor` before the first drive, on each fresh session and after any failure, resetting or relaunching wedged states.
- **Mark gaps with proof:** Mark an item `verified-unreachable` only with the concrete missing prerequisite and attempted path.
- **Triage and re-prove fixes:** Fix doc drift and verifier gaps within verification scope, restart whatever a repair invalidated before retrying once, and re-run every verifier fix live before finishing.
- **Prune dead checks:** Delete checks or rules that no longer catch a realistic failure not already prevented by structure or other checks, since a stale check blocks legitimate work without catching anything.

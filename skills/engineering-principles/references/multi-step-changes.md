## Refactors and sweeps
- **Preserve behavior:** Keep observable behavior and public contracts unless a change is asked for. Show a check is redundant before removing it.
- **Verifiable units:** Split large work into independently verifiable units unless callers must migrate in one wave: known-good state, one change, the check, then the next unit, also when a script makes the edits.
- **Order that proves:** Failing test before the fix, removal before reshaping, baseline before treatment. Each commit stands on its own.

## Replacing internal interfaces
- **One wave:** Without external users, migrate every caller and delete the old interface together, with no compatibility layer. Delete tests that only pinned old internals.
- **Declared breakage:** In a planned rewrite, state where temporary breakage is allowed, and verify everything at the end.

## External users and data
- **Deprecation:** Ship a working replacement first. Whoever owns the old thing migrates its users.
- **Data migrations:** Expand, migrate, contract: additive changes first, destructive ones last and on their own. Each step must deploy and revert independently; backfill in batches.

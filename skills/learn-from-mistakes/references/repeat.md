## Finding repeat classes
- **Inspect project history:** Read only what changed since the last retro or guardrail change (`git log --grep='^Prevents:'`, or dated entries in `CORRECTIONS.md` without a repository): commits, reverts, review comments, workaround notes and agent instruction files.
- **Require recurrence:** Treat an issue as a class once it has happened twice.

## Enforcing and tracking
- **Design for the nearest-example agent:** Assume every contributor is an agent that sees only the files it opened, copies the nearest example and takes the shortest path that works; design so a change that looks right from one file is right for the whole project.
- **Fix top classes atomically:** Implement the highest-frequency classes as focused changes wired wherever the project's checks run (locally, and in CI if any).
- **Ratchet common patterns:** If the pattern is already common, fail only when a change adds more, and delete old ways an agent would copy.
- **Exceptions on the line:** Put each exception on the offending line with a reason, expiry date and human approval.
- **Track only unenforced rules:** Keep a short table in the agent instruction file only for judgment rules nothing enforces yet; delete each row once a check exists, because checks fail loudly on their own.
- **Retire dead guardrails:** Retire old checks or prose rules whose failure class no longer exists or that block legitimate work without catching real defects.

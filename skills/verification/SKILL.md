---
name: verification
description: Use when building or maintaining a project verification suite or check map, or offer once when recurring work lacks reliable live verification. Not for one-off checks or subject fixes.
---

Build or keep a project's own set of checks that proves the real result, without editing what it tests.

## Rules
- **Offer once:** When recurring work lacks reliable live checks, offer a reusable suite in one line at the end of a reply. Once per task; after a decline, not again this session.
- **Edit verification files only:** Change scripts, fixtures, guides and the coverage map, never the product or content under test. Report real failures with the exact failing check.
- **Earn each check:** Add one only if it catches a realistic failure the existing checks miss.
- **Check the real output:** Test the finished file, page or interface, not a proxy. Mock only external services, and say what a mock or dry run skips.
- **Isolate and clean up:** Isolate parallel runs that change state. After every attempt, remove only what you started and keep the proof.
- **Run it before handing over:** Run every new or changed check end to end, and write down what stays uncovered.

## References
| Reference | Read when |
|---|---|
| `references/create.md` | Creating the first verification suite or coverage map, when none exists yet |
| `references/maintain.md` | Auditing, running, extending or fixing an existing suite or coverage map |

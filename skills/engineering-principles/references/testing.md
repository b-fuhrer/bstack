## What to test
- **Behavior, not implementation:** Assert what users of the code observe: return values, errors, readable state, effects on outside systems. A test must fail when the behavior breaks and pass when only internals change.
- **Level:** Prefer component, integration and end-to-end tests at the highest level that stays fast and deterministic. When touching a suite, delete tests that catch nothing others don't or only pin superseded internals.
- **Kind:** Examples for documented behavior, properties for invariants, mutation testing to find tests that catch nothing, fuzzing for parsers and untrusted input.

## How
- **Real over fake:** Fake only what is slow, nondeterministic or external.
- **Expected values:** Derive them from the requirement, never from the code under test. Assert the error kind callers branch on, not its message.
- **Proof:** A new test or check earns its place only if it catches a realistic failure existing checks miss and fails without the change for the predicted reason.

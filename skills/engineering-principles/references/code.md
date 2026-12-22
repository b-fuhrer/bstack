Strong defaults; the project's conventions win where they conflict.

## Structure
- **Flat first:** Three similar lines beat a premature abstraction. Extract when a shape keeps repeating, logic is genuinely complex, or it names a stable domain concept.
- **Few layers:** Inline pass-through wrappers with one caller, adapters with one implementation and methods that only forward without naming a concept.
- **Small state scope:** Return values over mutation, locals over fields, fields over module state, module state over globals; derive instead of sync.
- **Names:** One concept, one name across the codebase. Name identifiers in the language's casing for what they mean so code reads like plain prose without comments (e.g. `timeout_seconds` over `t`; no cryptic abbreviations).
- **Portable by default:** Keep paths, line endings, shells and OS calls cross-platform unless the project targets one OS; never hardcode the host machine's layout.

## Types and functions
- **Precise types:** Give values with different meanings their own types even when they share a primitive. Handle every variant exhaustively. Derive types from the authoritative schema instead of copying it.
- **Predictable functions:** Pass dependencies in, return results out. Keep decisions free of I/O and push I/O to the edges.
- **Explicit errors:** Make expected failures visible in the signature. Never swallow errors or catch broadly, and eliminate failure cases where structure can prevent them.
- **No speculative guards:** Handle a state only if it is legitimate. If it should never exist, fix what produces it instead of checking for it.
- **Spot structural smells:** Watch for conditionals bolted onto unrelated flows, boolean flag parameters that switch behavior, and the same condition checked in several places; each calls for restructuring, not another branch.

## Comments
- **Rule:** No comments. What the code does belongs in names and structure, why in the commit message (without version control, a one-line why comment where non-obvious). No TODOs; report them instead.
- **Exception:** Comments a tool consumes: directives, suppressions, and doc comments the toolchain publishes or runs for a public interface.

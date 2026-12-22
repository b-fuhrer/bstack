## Shaping a design
- **Trace the blast radius:** Trace every system, store and caller the change touches before locking in boundaries.
- **Prototype only when needed:** When no defensible one-sentence reason ranks the options, and the choice needs seeing, using or building to expose unknowns, prototype them.
- **Deep modules and deletion test:** Put substantial behavior behind a small interface minimizing what callers must know. Imagine deleting the module: if complexity vanishes, it was a pass-through; if it reappears across callers, it earns its place.
- **Real seams and test surface:** Add a seam only where variation actually occurs (not for one implementation), and test through the same interface callers use.
- **Structure over conditionals:** Encode domain rules in one structure instead of scattered conditionals: an explicit state machine instead of related flags, a tagged union or lookup table instead of branching across files, a typed model instead of loose parameters.
- **Signs it is missing:** A feature adds one more branch to a chain, or a second flag must stay in sync with the first.
- **Don't force it:** Keep plain code when the shape is local and unlikely to grow. Reject an abstraction that adds indirection without removing branches or invalid states.
- **Constraints in the store:** Enforce required fields, references and uniqueness in the data store, so invariants hold whatever code writes.

## Public interfaces and change
- **Observable contracts (Hyrum's law):** Every observable behavior becomes a contract once callers depend on it: design the contract before implementing, expose deliberately and use one consistent error shape across the interface.
- **Additive change and planned removal:** Extend interfaces rather than breaking callers, avoid parallel versions where one suffices, and decide at design time how an interface would be removed later.

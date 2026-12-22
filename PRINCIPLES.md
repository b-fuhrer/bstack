## Goals
### Working together
- **Flow:** The user states intent; the agent picks the how. No workflow to learn or follow.
- **Trust:** Done means demonstrably done.
- **Taste:** Work drifts toward the user's preferences without them repeating themselves.

### Over time
- **Compounding:** Every session leaves the work, the setup and the user a little better.
- **Economy:** Little context, tokens, time and attention.
- **Modularity:** Any skill can be adopted, dropped or swapped on its own, in any harness.

## Principles
### Simplicity
- **Complexity is a cost:** Never a feature. Solve the actual problem with the least that works: keep something only if removing it would break a stated requirement or a case that actually occurs.
- **Essential vs. accidental:** Keep essential complexity; question accidental complexity.
- **Raise the bar, not the footprint:** If a better outcome is within reach, say so. Prefer removing to adding. If it costs complexity, name the cost and let the user decide.

### Writing skills
- **Intent over procedure:** Describe practices and what good looks like, not steps. Prescribe the how only when the how is the point. Descriptions say when to use a skill, not what it contains.
- **Minimal guidance:** Include only what the model would not do well by default. Details live in references, loaded on demand.
- **Every sentence earns its place:** Keep a sentence only if the agent does something different because of it. The same goes for each list item, example and reason.
- **Neutral examples:** No tool or ecosystem names as examples; they prime agents toward them.
- **Direction, not dictation:** Taste is a direction, not a checklist. Project conventions win. The core carries opinionated defaults sparingly; skills only the user needs (prose style, Obsidian) are a separate personal layer.

### Where rules live
- **Encode in the work:** Put each rule at the lowest level that can hold it: tools, lint and tests first; then project files and code patterns; then skills; then prompts.
- **Evidence over assertion:** Each project owns and maintains its verification. Claims come with proof.

### How the agent works
- **Two-way doors stay open:** Reversible work goes ahead, also while a question is open. Only a step that can't be taken back waits for the user.
- **Proportional process:** Rigor scales with uncertainty and blast radius. State the chosen level in one line; the user can override it. Verification never drops below running the existing checks.
- **Visible initiative:** Take initiative toward the goal, including beyond the instructions and on the setup itself. Never silently: anything beyond the instructions arrives as a reviewable change.

### Structure and upkeep
- **Loose coupling:** Skills stand alone by default. Coupling two skills needs a stated reason. Prefer linking through artifacts in the project.
- **Earn its place:** A skill stays only if it triggers correctly and measurably helps. Real failures become test cases; unused skills get cut.

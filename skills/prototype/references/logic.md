## Architecture
- **Isolate a pure logic module:** Put the state model, reducer, state machine or rule functions in one clean, pure block written in the domain's own terms with no DOM or UI dependencies so the validated logic can lift directly into production code later.
- **Pick the right shell:** Default to one self-contained offline HTML file (no build step, server or external dependencies) so the user can double-click and explore interactively; use a one-command script only for narrow code-only checks where clicking adds nothing.

## Interactive shell
- **Speak domain language:** Label states, buttons and explanations in the user's domain terms rather than implementation details, and display the prototype's guiding question at the top.
- **Show live state clearly:** Render the full relevant state as readable labeled fields (not a raw dump) after every click, highlighting what just changed.
- **Pair free-play with guided scenarios:** Provide direct action buttons for open exploration plus resettable scenario tabs (happy path, tricky edge case, illegal transition) whose ordered step buttons execute real actions.
- **Same scenario per variant:** Run the same scenario through each variant side by side when comparing rule sets.

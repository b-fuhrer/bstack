## Placement and variants
- **Prefer the real host page:** Inside an existing app, mount variants on the real host page (with real navigation, data and density) switched via a URL query parameter rather than an isolated empty route; this is the one exception to a separate prototype folder, so gate variants and switcher out of production builds. Use a throwaway route only when no plausible host page exists.
- **Outside an app:** For standalone visual or layout comparisons, build one self-contained HTML file with switchable variants.
- **Make variants structurally distinct:** Vary layout, information hierarchy and primary affordance, never just colors or copy. Keep each variant free to replace the layout instead of sharing one rigid wrapper, and keep content and task identical across variants so only the design differs.
- **Stub mutations:** Keep read-only data real where possible, but stub writes so exploring visuals never mutates real state.

## Switcher and cleanup
- **Add a minimal switcher:** Provide a small, visually distinct floating bar with previous/next controls, the active variant label, URL-parameter sync and left/right keyboard navigation (disabled while typing in inputs).
- **Compare view:** Next to the switcher, offer a compare view showing all variants at once at equal scale with identical data, so differences show at a glance; keep the switcher for full-size, in-context use.
- **Rewrite the winner when asked:** When implementation is requested, rewrite the chosen design (or combined parts) properly in real code and remove throwaway variants and the switcher from the deliverable.

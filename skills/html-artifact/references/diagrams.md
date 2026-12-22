## Choosing the medium
- **Pick the right medium:** Use HTML/CSS for aligned comparisons, grids, timelines and reflowing labels; SVG for relational diagrams, custom routing and interactive vector scenes styled via CSS tokens; Canvas only for dense or rapidly changing scenes where DOM nodes would be wasteful.
- **One question per picture:** Do not cram unrelated questions into one diagram; use selectable layers or coordinated views instead.

## Legibility and interaction
- **Shape carries meaning:** Establish hierarchy via position, containment, scale and whitespace before color, and differentiate distinct kinds of nodes (actors, components, stores, inputs, decisions, boundaries) instead of drawing uniform rounded boxes everywhere.
- **Label in domain terms:** Label systems in the audience's domain concepts rather than implementation internals unless code structure is the question.
- **Keep labels unobstructed:** Route connectors around nodes and labels, make edge direction and meaning clear, and keep prose unrotated and readable at default zoom.
- **Motion shows flow:** Animate only what direction or causality needs: dashes moving along an edge to show which way data flows, a pulse tracing one request, a state lighting up when its event fires.
- **Controllable sequences:** Give longer sequences play/pause/step/reset with durable step labels, and keep the full picture readable when paused or under reduced motion.
- **Pan and zoom sparingly:** Add pan/zoom only when the diagram genuinely exceeds the viewport; transform one containing `<g>`, preserve the cursor anchor on zoom, suppress clicks after drags, and show zoom level plus a reset control.
- **Verify diagram states:** Check default overview, dismissible detail panels and connector-label clearances before finishing.

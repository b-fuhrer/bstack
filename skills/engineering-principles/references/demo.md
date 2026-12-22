Show the changed behavior directly in the real product so a reviewer who knows it intimately can verify the result in seconds without booting the app.

## Choose the lightest proof
- **Match the medium to the change:** Real command output for CLI or API work; before/after screenshots at a real viewport for static visual or layout changes; a short silent clip (10 to 30 seconds) or annotated step screenshots for interactive flows, PRs or unsupervised runs.
- **Use what exists:** Prefer whatever capture tool the project or environment already provides (existing verification harness, browser screenshot tool, Playwright). Never install a heavy framework just for a demo: fall back to a crisp screenshot sequence and state what was not captured.
- **Never fake it:** If a login wall, CAPTCHA or missing environment blocks the flow, capture as far as you genuinely reached and state the blocker plainly instead of mocking around it.

## Video clips
- **Show real use and frame it:** Drive the product like a real user on realistic data, cut loading and typing dead air, and frame the viewport so the changed surface fills the screen legibly.
- **Draw the pointer:** Headless recordings hide the mouse; inject a visible cursor that follows `mousemove` (for example via Playwright `addInitScript`) and glide it in steps so clicks and state changes read clearly.
- **Silent top captions:** Skip voiceover audio; burn short step captions at the top, clear of the active UI, so the clip reads silently in a PR or review.
- **Check and match style:** Inspect the recorded clip or screenshots before attaching (fix cut-offs, tiny text or out-of-sync captions), keep before/after clips in the same framing and style, and attach PR-friendly formats (PNG, MP4 or WebM).

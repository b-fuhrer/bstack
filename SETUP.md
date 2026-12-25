For an agent setting up or updating `bstack`: work in order; before any change, show the exact plan, get approval and back up unversioned files.

## Inventory first
- **Map what loads:** Per harness, list global instruction files (with imports) and installed skills across `~/.agents/skills`, `~/.claude/skills` and any other discovery roots in current harness docs. Read each in full; summaries hide duplicates.
- **Flag drift:** Report `bstack` copies differing from this repo; relink rather than patching copies.

## Ask one topic at a time
- **Explain on request:** If the user asks what is in here or what would help, answer from the skills themselves and their work, and install nothing yet.
- **Recommended first:** Ask about the user's work (code, docs, analysis, study), harnesses and autonomy, each with a recommended answer acceptable in one word; skip what the inventory settled.
- **Smallest profile:** Pick the smallest `profiles.json` profile covering the work (`core`; `engineering` for technical systems; `full` adds personal taste skills); expand `profiles[profile]` into layers, filter `skills` by `layer`, and add extras only once a need recurs.

## Merge, never duplicate
- **One global rules file:** Merge into one existing instruction file (or create it on first install) and let every other harness read it.
  - Claude Code: `@path` import in `~/.claude/CLAUDE.md`.
  - Antigravity: doesn't resolve `@path` in `~/.gemini/GEMINI.md`, so copy the content there and refresh it after every edit, ideally by script. T3 Code takes that file over by itself.
  - WSL: symlink to the Windows file. On Windows, file symlinks need admin rights and hard links break once a harness rewrites the file.
- **Template as a menu:** Offer each `AGENTS.md.template` bullet as a proposal, appending only absent approved rules; keep existing rules unless one contradicts a skill (then ask). Recommend the line that asks agents to load every fitting skill to everyone: without it, Claude models skipped half or more of the fitting skills in our tests.
- **Legacy skills:** Read each installed skill sharing a stack skill's name or trigger and propose keep, replace or move to `archive-skills` beside the harness's `skills` folder, where nothing loads it; never remove or overwrite a user-written directory or foreign link without explicit approval and backup.

## Link and verify
- **One link per tool:** Every link points at this stable checkout, so edits and new skills appear everywhere at once.
  - `~/.agents/skills` to the `skills` folder: Codex, Antigravity, OpenCode and Cursor read it.
  - `~/.claude/skills/bstack` to the repo root: Claude Code loads it as a plugin because of `.claude-plugin/plugin.json`. Do the same in the `skills` folder of any other `CLAUDE_CONFIG_DIR`. Never link that whole folder; Claude Code keeps `synced` there.
  - `~/.gemini/config/skills` to `~/.agents/skills`: only for Antigravity in T3 Code, whose private profile skips `~/.agents` but takes over this folder. Leave the profile under `~/.t3` alone.
- **When to link per skill:** Only if a target folder already holds other skills or the user wants a selection. On Windows the Antigravity app then finds none, because it skips every linked folder inside `skills` ([issue 246](https://github.com/google-antigravity/antigravity-cli/issues/246)).
- **Link type:** Use directory junctions on Windows (`mklink /J`, no admin rights needed) and symlinks on POSIX. Keep repo and links outside `%APPDATA%` and `%LOCALAPPDATA%`, where packaged Windows apps redirect paths and can loop.
- **WSL:** Set the same links there, pointing at the Windows checkout under `/mnt/c/`, so both sides share one copy.
- **Cloud:** Web apps can't follow links, so the user uploads again after skill changes. `git archive -o bstack.zip HEAD .claude-plugin/plugin.json plugin.json skills` packs a plugin for claude.ai (Customize > Plugins) and for ChatGPT accounts that offer plugin upload; Claude reads the first manifest, the others the second. Gemini and Antigravity on the web take one skill folder at a time.
- **No double loading:** Before a claude.ai upload, set `"bstack@synced": false` under `enabledPlugins` in Claude Code's user settings; otherwise the plugin also loads next to the link.
- **Safe unlinking:** Before replacing or removing any link, verify its entry type and stored target point to this checkout and skill, even if dangling; keep foreign entries or real directories on the collision path. Remove only verified entries non-recursively without a trailing slash (`cmd /c rmdir` for Windows junctions; link-only unlink on POSIX).
- **Prove it loads:** In a fresh session per harness, confirm that the instruction file loads, each selected skill is found once, and one of them loads on a fitting request and stays out of an unrelated one.
- **Codex lists names only:** Since 0.176 Codex hides skill descriptions from the model, so triggers don't work there. Propose `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml`, restart Codex, and confirm with `codex debug prompt-input "hi"` that the descriptions appear.

## Re-running
- **Update in place:** Keep earlier choices, change only what differs and report it; unlink only verified retired links from this checkout.

## Repo
- **Language:** Files in English.
- **One home:** Each fact lives in one file; others link to it.
- **Credits:** Adapting text or ideas from a source updates `CREDITS.md`.
- **Plugin manifests:** They list no skills, so skill changes need no edit there.

## Decisions
- **Reversals are visible:** Before merging, splitting or removing a skill, check its recorded decisions (`decisions` skill) and tell the user which one the change reverses.

## Branches
- **`current`:** The user's actual state. Every change goes here first.
- **`main`:** The public version. When the user says `current` is good, squash its new commits, point `main` at the result and push both. CI runs here and on pull requests.

## Live links
- **Edits are live:** Every tool reads the main checkout, so unfinished edits go in a worktree. Don't move the checkout or switch it off `current`.
- **Skills from elsewhere:** They land in `skills/` too. Keep them out of the repo: add `/skills/<name>/` to `.git/info/exclude`.
- **Web copies:** After skill changes, remind the user to upload again.

## Commits
- **Format:** Conventional Commits, one logical change each; the body says why.

## What becomes a skill
- **New skill:** Before drafting, state in one line each what the model gets wrong without it, and why the nearest existing skill or a reference is not enough.
- **Skill or reference:** A skill is a task, or guidance needed where its parent doesn't load.
- **Repeat only across loads:** The same rule may stand in two skills only when each triggers without the other.
- **Names:** At most three words, plain to user and agent; a family shares a prefix (`writing-*`).
- **Copied skills:** Credit the source and try it in real work here; its own evals proved other goals.
- **Skills that need history:** Agents remember nothing across sessions, so name the record the skill reads.

## Skills
- **Size:** Run `python scripts/check-skills.py --since REF` and report the word change with every skill edit.
- **Layout:** `skills/<name>/SKILL.md`; references in `references/`, listed under `## References` with a `Read when` column. Split into a reference only when it loads conditionally.
- **Descriptions:** Trigger-only (`Use when ... Not for ...`), under ~200 characters; never summarize the body.
- **One `agents/openai.yaml` per skill:** Codex shows its name and short description; update both when the skill's purpose changes.
- **Explicit-only, not manual-only:** The user dictates, and a manual-only switch also blocks spoken requests. A skill the user starts stays model-invocable with "Use only when explicitly asked to ..." (`tutor`). `check-skills.py` names the three switches a manual-only skill needs; claude.ai rejects uploads with `disable-model-invocation`.
- **Only current results:** `evals/RESULTS.md` keeps only results for the skills and descriptions as they are now; replace the old ones when those change.
- **Scope neutrality:** General skills stay domain-agnostic (projects, docs, analyses, workflows and code); code-only rules belong in engineering skills. Nothing employer-specific.
- **Anti-erosion:** Keep one-clause reasons that let an agent generalize, never paraphrase a named checkable test into a topic label, and add a new clause only when you can name the realistic misfire it prevents.

## Markdown
- **Structure:** No H1. At most a one-sentence lead, then `##` headings with atomic bullets `- **Label:** text` (about 8 per heading) and no loose prose between them. Tables only for short cells.
- **Punctuation and spacing:** No em dashes (`—`) in skill files. Keep a blank line before each heading (except directly below another heading) and after YAML frontmatter.

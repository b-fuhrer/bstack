# bstack

`bstack` is my curated set of agent skills for programming and everything else I do with agents. The skills give an agent better judgment without a workflow you have to follow.

Each skill covers only what a capable model still gets wrong on its own. The skills keep solutions simple and let the agent go ahead with anything that can be undone. Only verified results count as finished work.

## Install
The skills work in Claude Code, Codex, OpenCode, Antigravity and other tools that read the [Agent Skills](https://agentskills.io) format. Each one also works alone, so take only what you want.

### Let your agent do it
Clone the repo somewhere permanent, open your agent in it and say:

> Read SETUP.md and set up these skills for me.

Not sure yet what you need? Ask first:

> Read the README and the skills. Ask me how I work, then recommend the skills that fit my workflow and say why.

The agent checks what you already have, recommends a selection and links it once you approve the plan. `git pull` then updates the skills everywhere.

### Link them yourself
Two links are enough: `.agents/skills` in your home folder for Codex, OpenCode and Antigravity, and `.claude/skills/bstack` for Claude Code. If you already have an `.agents/skills` folder, let your agent set it up instead.

macOS, Linux or WSL, from the repo root:

```sh
mkdir -p ~/.agents ~/.claude/skills
[ -e ~/.agents/skills ] || ln -s "$PWD/skills" ~/.agents/skills
[ -e ~/.claude/skills/bstack ] || ln -s "$PWD" ~/.claude/skills/bstack
```

Windows PowerShell, from the repo root (no admin rights needed):

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents", "$HOME\.claude\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.agents\skills" -Target "$PWD\skills"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\bstack" -Target "$PWD"
```

Then add one line to your global instructions, such as `AGENTS.md` or `CLAUDE.md`. Without it, e.g. Claude Sonnet 5.6 often answers right away instead of loading a skill ([measured](evals/RESULTS.md)):

> Load every skill that fits the task before you respond.

Codex and Antigravity in T3 Code each need one more step before skills load on their own. [SETUP.md](SETUP.md) describes both under "Link and verify".

### Use them on the web
Pack the skills into a ZIP plugin from the repo root:

```sh
git archive -o bstack.zip HEAD .claude-plugin/plugin.json plugin.json skills
```

Upload it in Claude or ChatGPT under Plugins, and again after an update. The line above goes into your personal instructions there. If you also linked Claude Code, turn the uploaded copy off there so nothing loads twice ([SETUP.md](SETUP.md)).

## Skills

Most load by themselves when a task needs them. Those marked *offers itself* may suggest themselves once in one line; `tutor` starts only when you ask. You can call any skill by name, for example `/audit` in Claude Code or `$audit` in Codex.

### Core
For any substantial work.

| Skill | What it does |
|---|---|
| `working-principles` | Matches care to risk, builds the smallest right change and asks before steps that can't be undone |
| `adversarial-review` | Has a fresh reviewer try to break high-stakes work and keeps only proven findings |
| `align-intent` | Agrees with you on what to build and why before planning (*offers itself*) |
| `audit` | Finds what to simplify or harden in a project that grew over time, and reports instead of editing |
| `catch-up` | Resumes paused or handed-over work from its real state and says whether to continue, rework or drop it |
| `check-numbers` | Tests numbers, benchmarks and research claims before you rely on them |
| `decisions` | Records why something was decided in git, and looks it up before reversing it |
| `domain-glossary` | Settles conflicting terms and keeps one definition for each |
| `html-artifact` | Builds a clean HTML page as one file that works offline |
| `learn-from-mistakes` | Turns recurring mistakes into checks or rules (*offers itself*) |
| `orchestrate` | Coordinates several agents without losing what you asked for |
| `prototype` | Builds competing throwaway variants you can compare |
| `show-me` | Explains a structure, flow or change with an inline visual |
| `verification` | Builds a reusable suite of checks for a project's real output (*offers itself*) |
| `writing-for-agents` | Writes and prunes agent instructions, prompts and skills |

### Engineering
For software, data and infrastructure.

| Skill | What it does |
|---|---|
| `engineering-principles` | Guides the design, building and review of technical systems |
| `debugging` | Reproduces a failure first, then finds and fixes its root cause |
| `state-machines` | Models lifecycles as explicit states and transitions |
| `writing-docs` | Writes project docs checked against the source |

### Personal
My own taste; leave them out if yours differs.

| Skill | What it does |
|---|---|
| `markdown` | Formats scannable Markdown notes, also for Obsidian |
| `writing-prose` | Writes direct prose without the usual AI phrasing |
| `tutor` | Teaches by questioning you and tracks what you have mastered |

[`profiles.json`](profiles.json) groups them into three profiles: `core`, `engineering` (core plus engineering) and `full`.

## What is tested

The [trigger evals](evals/README.md) check whether Claude Code, Codex and Antigravity load the expected skill on their own and leave it alone otherwise. The [results](evals/RESULTS.md) also show the open misses and what two rules change.

## Contributing

[`PRINCIPLES.md`](PRINCIPLES.md) says what a skill has to achieve and [`CONVENTIONS.md`](CONVENTIONS.md) how one is written. [`AGENTS.md.template`](AGENTS.md.template) is an optional start for your own global instructions. Before you commit, run (Python 3.9 or newer):

```sh
python scripts/check-skills.py
python scripts/check-evals.py
python evals/selftest.py
```

[MIT licensed](LICENSE). [`CREDITS.md`](CREDITS.md) names the sources.

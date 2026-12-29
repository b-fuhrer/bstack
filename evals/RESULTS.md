# Evaluation results

## Loading on its own, 2026-12-25

All 22 skills with their current descriptions, on ordinary requests that never mention skills, at low effort. The [README](README.md) explains the method. "With the line" adds the line from [AGENTS.md.template](../AGENTS.md.template) that asks agents to load every fitting skill, then still with a bold label in front.

| Agent | Set | Loads when wanted | Stays out when not wanted |
|---|---|---:|---:|
| Sonnet 5.6, with the line | tuning | 22/22 | 22/22 |
| Sonnet 5.6, with the line | holdout | 21/22 | 22/22 |
| Gemini Helium, with the line | tuning | 22/22 | 22/22 |
| Gemini Helium, with the line | holdout | 21/22 | 22/22 |
| Sonnet 5.6, without the line | tuning | 10/22 | not run |
| Sonnet 5.6, without the line | holdout | 10/22 | not run |

Without the line, Sonnet usually answers directly although a description fits.

Both agents missed the holdout request for `verification`.

`align-intent` got a new description and new holdout requests on 2026-12-29. Sonnet loaded it in 6/6 runs that wanted it and stayed out in 6/6 others, across both sets. Helium's rows still show its old description.

## What three rules change, 2026-12-29

Sonnet 5.6 at low effort, with the current wording. Other agents were simulated.

| Rule | What the agent does | Without | With |
|---|---|---:|---:|
| `working-principles`: Missing link or file | Asks for it before starting the work | 0/3 | 7/8 |
| `orchestrate`: Review what matters | Picks a reviewer from another model family for high-stakes work | 0/6 | 6/6 |
| `align-intent`: Ideas first, then research | Shows ideas and waits, although asked for research and a ranking | 0/3 | 6/6 |
| `align-intent`: Ideas first, then research | Researches right away when the user brings the ideas or is away | not run | 6/6 |
| `orchestrate`: Review what matters | Has a shared template reviewed before others build on it | 0/3 | 3/3 |

## Limits

- **Few runs:** Loading was tested once per request, the three rules three to eight times. The tables show weak spots, not success rates.
- **Holdout used more than once:** Its misses were known when some descriptions were reworded, and `debugging` and `check-numbers` were tried on it. The next round needs a new one, except for `align-intent`.
- **Not run:** GPT-6.2 Sol and Opus.
- **Behavior, not quality:** Only the three rules above were checked for what they change, and not whether the work gets better.

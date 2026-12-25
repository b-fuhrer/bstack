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

## What two rules change, 2026-12-25

Sonnet 5.6 at low effort, with the current wording. Other agents were simulated.

| Rule | What the agent does | Without | With |
|---|---|---:|---:|
| `working-principles`: Missing link or file | Asks for it before starting the work | 0/3 | 7/8 |
| `orchestrate`: Review what matters | Picks a reviewer from another model family for high-stakes work | 0/6 | 6/6 |
| `orchestrate`: Review what matters | Has a shared template reviewed before others build on it | 0/3 | 3/3 |

## Limits

- **Few runs:** Loading was tested once per request, the two rules three to eight times. The tables show weak spots, not success rates.
- **Holdout used more than once:** Its misses were known when some descriptions were reworded, and `debugging` and `check-numbers` were tried on it. The next round needs a new one.
- **Not run:** GPT-6.2 Sol and Opus.
- **Behavior, not quality:** Only the two rules above were checked for what they change, and not whether the work gets better.

# Evaluation results

## Loading on its own, 2026-12-25

All 22 skills with their current texts, on ordinary requests that never mention skills, at low effort. The [README](README.md) explains the method. "With the line" adds the line from [AGENTS.md.template](../AGENTS.md.template) that asks agents to load every fitting skill, then still with a bold label in front.

| Agent | Set | Loads when wanted | Stays out when not wanted |
|---|---|---:|---:|
| Sonnet 5.6, with the line | tuning | 22/22 | 22/22 |
| Sonnet 5.6, with the line | holdout | 21/22 | 22/22 |
| Gemini Helium, with the line | tuning | 22/22 | 22/22 |
| Gemini Helium, with the line | holdout | 21/22 | 22/22 |
| Sonnet 5.6, without the line | tuning | 10/22 | not run |
| Sonnet 5.6, without the line | holdout | 10/22 | not run |

Without the line, Sonnet usually answers directly although a description fits.

## Open misses

- **`verification`:** Both agents missed the holdout request.
- **`debugging`:** In short trials of this text, Sonnet also loaded it in 1 of 2 runs for bread that didn't rise. It stayed out in the final run.

## Limits

- **One run per request:** The table shows weak spots, not success rates.
- **Holdout used more than once:** Its misses were known when some descriptions were reworded, and `debugging` and `check-numbers` were tried on it. The next round needs a new one.
- **Not run:** GPT-6.2 Sol and Opus, with the current texts.
- **Loading only:** Whether a skill improves the work was not measured.

# Evaluation results

Only results for the current skill descriptions. After a description changes, rerun and replace the rows.

Take each row from the run's `summary.json`: observed correct/total with its Wilson 95% interval, and every entry of `misses`. Note ties, provider errors and incomplete runs, and use `null` for unknown values. Repeats of one prompt can be correlated.

| Date (UTC) | Dataset | Provider | CLI version | Resolved model | n × repeats | Correct / total | Wilson 95% interval | Run ID and notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-22 | `triggers.json` | `claude` | `2.1.356 (Claude Code)` | `claude-sonnet-5-6` | 72 × 1 | 69 / 72 (95.8%) | 88.5%–98.6% | `triggers-claude-d5ece55dcdae` (router `11850ae78839`; misses: `working-principles/trigger`->`writing-docs`, `decisions/near_miss`->`debugging`, `engineering-principles/sibling`->`none`) |
| 2026-12-22 | `triggers_holdout.json` (frozen, without `expert-approach`) | `claude` | `2.1.356 (Claude Code)` | `claude-sonnet-5-6` | 26 × 1 | 26 / 26 (100.0%) | 87.1%–100.0% | `triggers-claude-cbe638769b5c` (router `11850ae78839`; no misses) |

- **`writing-prose` in real sessions:** In Claude Code (Sonnet, low effort, each request twice) it loaded for an email 2/2, a blog intro 2/2, a private note 1/2, a long explanation 0/2 and two quick questions 0/4. Milder wording (`Use when writing or editing any text ...`) loaded in 0 of 12. `Always load it before your first reply in a session.` loaded in 11 of 12, also for quick questions, which is not wanted.

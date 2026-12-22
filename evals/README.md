# Skill evaluations

Run from the repo root with Python 3.9 or newer. The harness uses only the standard library.

```sh
python scripts/check-skills.py
python scripts/check-evals.py
python evals/selftest.py
python evals/run.py triggers --dry-run
python evals/run.py triggers --provider codex --model MODEL --repeats 3
python evals/run.py triggers --dataset evals/triggers_holdout.json --dry-run
```

Each prompt is classified against the full skill index or `none`. This measures forced-choice selection, not whether a harness loads the skill or whether it improves the work. A near miss looks close to a skill but expects `none`; a sibling expects a neighboring skill. Use `--skill` to select a skill's cases and `--workers` to control concurrency.

Use [triggers.json](triggers.json) to tune descriptions and the frozen [holdout](triggers_holdout.json) to check generalization.

Live runs save `summary.json` and `evidence.jsonl` under `evals/.runs/<run-id>/`. Provider errors exit 1; after three errors the runner stops scheduling requests and records calls already in flight. Record verified results in [RESULTS.md](RESULTS.md).

## Providers

| Provider | Setup |
|---|---|
| `codex`, `claude`, `opencode` | Sign in to the local CLI. Pin `--model` for comparisons. |
| `openai-compat` | Set `OPENAI_BASE_URL` to the API base, such as `http://localhost:11434/v1`; it defaults to `https://api.openai.com/v1`. Set `OPENAI_API_KEY` if needed and pass `--model`. |
| `custom` | Pass `--provider-cmd` with a command that reads the prompt on stdin and returns only `{"skill":"none"}` or the chosen skill in that JSON shape on stdout. |

Use `--dry-run` to inspect the selected provider without making requests.

## Add cases

Keep the `trigger`, `near_miss`, and `sibling` entries in [triggers.json](triggers.json). Append strings to `extra_triggers` or `extra_near_misses`, or `[expected_skill, prompt]` pairs to `extra_siblings`. The runner also accepts flat case lists with unique `id` and `prompt`, `skill`, `kind`, and `expected` fields. Freeze holdout prompts before tuning descriptions.

- **A miss is a finding:** Fix the description, or keep the miss. Change or remove a missed prompt only when its label is wrong for a human reader, and give the reason in [RESULTS.md](RESULTS.md).
- **Keep prompts independent:** Write them as a user would ask, without distinctive phrases from the skill.
- **Compare like with like:** Compare complete runs of the same model. `prompts_sha256` covers prompts and labels, `router_sha256` the descriptions; only the one you changed on purpose may differ.

## Before building an outcome eval again

The outcome suites were dropped in December 2026: they were rebuilt several times and never showed whether a skill helps.

- **Name the target:** Write down which skill rule each check can catch, and which decision each result would change.
- **One paired pilot first:** Run one rough task with and without the skill, several times each, before writing references, graders or more tasks. Stop if the run without the skill already passes, or if the behavior in the target does not differ.

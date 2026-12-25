# Skill evaluations

Do the skills load on their own when they should, and stay out of the way otherwise? Every request goes unchanged to a fresh agent session. It never mentions skills or asks the agent to pick one. The runner adds only the line "Load every skill that fits the task before you respond." from [AGENTS.md.template](../AGENTS.md.template), which users are asked to add too. Codex and Antigravity may also read your global instructions. The runner reads the session's event log and records which skills it really loaded.

```sh
python scripts/check-evals.py
python evals/selftest.py
python evals/run.py sonnet
python evals/run.py sol --set holdout
python evals/run.py helium --skill debugging --repeats 3
python evals/run.py sonnet --effort low --without-rule
```

The first two are free. The others use your signed-in CLI, one short session per request.

| Agent | Model | What counts as loaded |
|---|---|---|
| `sonnet` | Claude Code, Sonnet 5.6 | A `Skill` call with a successful result |
| `sol` | Codex, GPT-6.2 Sol | A successful read of the skill's `SKILL.md` |
| `helium` | Antigravity, Gemini Helium | A finished read of the skill's `SKILL.md` |

Effort is medium unless you pass `--effort`.

`helium` reads the skills linked in `~/.gemini/config/skills` and refuses to run if they differ from this checkout. The Antigravity CLI updates itself, so point `AGY_CLI` at a copy if another program manages it.

## The two sets
Each skill has one `load` request, where a person would want it, and one `skip` request from nearby, where they wouldn't. Another skill may load on a `skip` request.

- **[cases.json](cases.json):** For tuning descriptions.
- **[holdout.json](holdout.json):** Written by a session that saw a plain summary of each skill's purpose, but neither the descriptions nor the tuning set. Open it only after the descriptions are final, and never tune on it. After that, a new round needs a new holdout.

## Reading a result
- **Stops early:** A session ends once the expected skill has loaded, or after eight other tool calls. The result covers loading, not whether the skill improves the work.
- **No result is not a pass:** Sessions that fail, time out or don't show every skill count as errors. For `helium`, the linked files are compared instead.
- **Small samples:** One request per skill and model shows weak spots, not a success rate.

## Changing a description
- **Fix the wording, not the case:** Never put words from a missed request into the description. It has to read naturally to someone who has never seen the sets.
- **Leave eagerness to the rule:** A description says when a skill fits. That fitting skills get loaded at all is the job of the line in the template.
- **Change what fails widely:** Act when a skill misses with several models or repeatedly with one. Then check the `skip` requests too.
- **Leave a miss standing:** If wordings stop making a difference, record it in [RESULTS.md](RESULTS.md) and stop.

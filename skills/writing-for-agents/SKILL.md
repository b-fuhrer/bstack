---
name: writing-for-agents
description: Use when writing or pruning agent instructions, prompts, skills or pointers. Not for human-facing docs.
---

Keep agent instructions (`AGENTS.md`, `CLAUDE.md`, skills, prompts) dense, terse, concise and predictable with minimal context load.

## Pointers and structure
- **Sharpen pointers:** Front-load trigger words and distinct branches with no synonyms; a pointer decides whether out-of-context material loads.
- **Explicit triggers:** When a skill the user starts by name should also work from natural speech, keep it model-invoked with `Use only when explicitly asked to ...` rather than slash-only; name it so it is natural to speak or type, and keep its description strictly trigger-only.
- **Split skills only when earned:** Make a separate skill only when a distinct trigger branch needs independent reach, or when later steps tempt the agent to rush earlier ones across a real context boundary.
- **Body or reference:** Inline what every branch needs; split into a reference only when guidance loads conditionally. Keep one concept's rules and caveats under one heading.
- **Observable done criteria:** End with checkable conditions covering every touched item (never vague bounds like "understanding reached") so agents don't stop early.

## Language and pruning
- **Sentence test:** Keep a sentence only if the agent acts differently because of it; delete no-ops whole. Keep a one-clause reason only when it generalizes to unnamed cases.
- **Telegraphic imperatives:** Write terse imperatives with zero filler; pair any prohibition with the target behavior.
- **Name the test, not the topic:** Prefer one quotable check ("why not double?", "where does X come from in 30s?") over describing the concern. Never paraphrase a named test, and add a clause only for a named misfire. Widen a rule with concrete cases, never category words, and keep only cases the agent would get wrong.
- **Enforce, then delete:** Never restate what configs, scripts or code show. Turn enforceable rules into checks, prove each fails on a real violation, then delete the prose.
- **Shrink always-loaded files:** Keep `AGENTS.md`/`CLAUDE.md` minimal: every-turn rules and essential pointers only; move task-specific judgment into on-demand skills.

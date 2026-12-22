---
name: domain-glossary
description: Use when conflicting or ambiguous domain terms affect a rule, model or shared project vocabulary, or when editing a glossary. Not for simple definitions.
---

Resolve conflicting domain terms through concrete cases and keep each agreed concept under one authoritative definition.

## Resolving clashes
- **Find the clash:** Locate existing definitions and concrete uses across the relevant code, tests and project materials, and show which uses represent different concepts or disagree on a rule.
- **Respect bounded contexts:** When areas intentionally mean different things by one term, leave each meaning in its area rather than forcing one.
- **Make the difference observable:** Give one real or plausible case with different outcomes (authority, entitlement, transition or result) under the two meanings.
- **Propose names, ask last:** Propose crisp canonical names, distinguish true aliases from concept collisions, and ask for a choice only when domain intent remains unresolved.
- **Challenge drift immediately:** When existing work or a new edit conflicts with an established glossary definition, surface the contradiction explicitly instead of silently picking one side.

## Recording definitions
- **Record in the existing home:** Update the project's existing vocabulary home for approved changes within scope. When none exists, create `GLOSSARY.md` at the active project folder root only for requested glossary work or an agreed term that needs reuse across artifacts.
- **Domain terms only:** Never add generic tech terms, specs or implementation mechanics.
- **Prune dead entries:** Delete entries whose term no longer appears in the work.
- **Tight opinionated entries:** Keep each definition to 1–2 sentences stating what the concept *is*, bold other glossary terms inside definitions to show relationships, and list genuinely contested rejected synonyms under `_Avoid_:`.

```markdown
**Invoice**:
The document stating what a **Customer** owes for an **Order**, sent after delivery.
_Avoid_: Bill, payment request
```

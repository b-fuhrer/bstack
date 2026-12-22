---
name: state-machines
description: Use when designing, changing or auditing stateful lifecycles and transitions, or replacing scattered status logic. Not for plain CRUD or stateless logic.
---

Route every state change through one exhaustive transition function over closed states and events, so illegal transitions can't happen and agents check one definition instead of scattered status checks and coupled flags.

## When
- **Real statefulness:** Use it when what an entity may do next depends on its history: a status field or two or more coupled flags, status checks in several places, retries or timeouts, lifecycles across requests, or a past sequencing or double-submit bug. Plain records stay plain.
- **One owner:** One module owns each machine. Others read a small public state, send events, and state cross-module rules on public states only.
- **Smallest machine:** Model only the lifecycle the task adds or changes. Don't convert working status code beside it unless the task can't be done safely without.
- **Split exploding states:** When a state name combines independent concerns (`PaidAndShipped`), split it into separate machines.

## Transition function and write path
- **States carry their data:** States and events are closed sum types, and each state holds only the fields valid in it (`Paid { receipt_id }`), never optional fields on one shared record, so a paid order without a receipt can't be built.
- **One exhaustive transition:** Route every change to the lifecycle you own or modify through one pure `transition(state, event, ctx)` returning the next state with its data plus effects as data, or a typed error (illegal or guard failed).
- **Exhaustive where a build checks it:** Check guards inside the arm (match guards don't count toward exhaustiveness) and list each live state's illegal events instead of a `_` or `default`, so a new state or event fails the build until decided.
- **No build check, no lists:** Where no compiler, type checker or linter in the project checks this (often Python, JavaScript or Go), skip those lists: match the legal `(state, event)` pairs, reject everything else in one final arm, and let one test walk every pair.
- **Table or typestate only where they fit:** A data table fits only when transitions are runtime data (user-configured workflows) or the machine is large, flat and payload-free (protocol DFAs). Typestate fits only in-process protocols such as builders and handshakes: persisted or network-driven state arrives at runtime and needs the match anyway.
- **One write path:** Every state change goes through `transition` and stores only its result; its effects run after the new state commits.
- **Time and exits are events:** Timeouts, cancellations and refunds are events through the same path. Every waiting state needs an exit whose guard can become true.

```text
transition(state, event, ctx) -> (next, effects) | Illegal | GuardFailed
  Draft,   Submit                 require has_items      -> Pending
  Pending, Pay { receipt_id }     require amount_matches -> Paid { receipt_id }, [EmailReceipt]
  Pending, Expire                 require past_deadline  -> Cancelled
  Paid,    Ship { tracking }                             -> Shipped { tracking }
  Paid,    Refund                                        -> Refunded, [RefundCharge]
  Draft,   Pay | Expire | Ship | Refund                  -> Illegal
  Pending, Submit | Ship | Refund                        -> Illegal
  Paid,    Submit | Pay | Expire                         -> Illegal
  Shipped | Cancelled | Refunded, any                    -> Illegal (terminal)
// Ship carries tracking, so Shipped always has it: the has_tracking guard became a type.
```

## Checks
- **Named invariants:** Keep a short plain-language list (no stuck waiting states, `Refunded only after Paid`, cross-module rules). Make each executable and prove it fails on a deliberately broken transition.
- **Walk every reachable state:** Treat each guard as possibly true or false, confirm counterexamples against the real guards, and explain them in plain words, never formal notation.
- **States with data:** Start with focused invariant checks; add property-based tests that drive random events through the real write path with the pure `transition` as oracle when sequence risk warrants them.
- **Heavier checks only when it pays:** Use throwaway formal models, transition-log replay or concurrency checkers only for one-way designs or real concurrency risk; drop any model nothing checks against code.

## References
| Reference | Read when |
|---|---|
| `references/persistence.md` | Persisted machines: atomic transitions, idempotent retries, effects after commit, decoding stored state |
| `references/brownfield.md` | Converting existing status fields, flags or scattered status checks into one transition function, or deciding whether to extend it beyond the pilot |

## Workflow
- **Abuse tests:** Per entry point, write failing tests: foreign tenant IDs, expired credentials, replays, tampered values.
- **Every path:** Prove each new route, socket action, webhook, API version and scoped-principal job enforces sibling checks and limits; moved checks keep guarantees.

## Authority
- **Per-object authorization:** Scope queries to caller and tenant (policy for shared objects) across referenced IDs, bulk, export and search; 404 hides sensitive existence; keep intentional 403s.
- **Client values are claims:** Recompute or validate authority- and state-critical values (roles, permissions, quotas, ownership, prices, state transitions) against server state at commit; allowlist writable fields per role; trust forwarded headers only from a configured overwriting proxy.
- **Names are not values:** Escaping protects values, not identifiers: allowlist caller-chosen columns and sort keys; end options before argv (`--`).
- **Atomic grants:** Consume grants (invites, reset tokens, quotas) in the effect's transaction or durable idempotent workflow (`concurrency-and-retries.md`).
- **Agent tools:** Authorize the requesting principal on the named resource, not the agent; prompts grant nothing; bind approvals to principal, operation, resource, exact arguments and expiry.

## Failure
- **Fail closed:** Errors, timeouts, empties and missing settings deny; no default secrets, dev fallbacks or permissive unset flags.
- **Check what you use:** Validate the canonical form you act on. Caller URLs: parse once, restrict scheme and destination, pin an approved resolved IP with hostname TLS verification, recheck redirects.
- **Revocation reaches copies:** Logout, downgrade and deletion invalidate or recheck caches, refresh tokens, indexes and queued jobs. Key caches and locks by tenant (and principal when permission-scoped).
- **File paths:** Anchor input-derived reads, overwrites and deletes to a trusted root (not the root itself) without symlink TOCTOU; never widen on refusal.

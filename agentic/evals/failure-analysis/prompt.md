---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

CI is red since this morning. Log:
```
[db] migration 0042_add_currency failed: column "currency" of relation "orders" already exists
...
checkout.spec.ts: TimeoutError waiting for "Order confirmed"
refund.spec.ts: TimeoutError waiting for "Refund sent"
43 tests failed
```
Should I increase the timeouts?

---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

A hotfix changes only `formatPrice()` in shared/money.ts. It is used by the cart, invoices PDF, the admin export and an email template; only cart has tests. We have no time for the 4-hour suite. What do we run?

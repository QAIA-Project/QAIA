---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Can we ship 2.4 this afternoon? Evidence: tests passed yesterday on commit a1b2; today's head is f9e8 ("small payment fix"). 2 tests are skipped (payment retry, refunds). 1 open minor UI bug. No rollback plan written.

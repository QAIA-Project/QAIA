---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Tests share one seeded database. Order numbers are unique, emails are unique, and a report test asserts "today's order count = 3". They run on 8 workers and sometimes around midnight UTC while the app uses Europe/Paris. Propose the data design.

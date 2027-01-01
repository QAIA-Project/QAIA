---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Diff: a DB migration makes users.phone nullable, and a dependency bump of the date library (patch). Tests: signup (sets phone), profile, SMS reminders (mocks the DB), invoices (formats dates), search. What do you run?

---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

CI turned red this morning, 1 March 2027. Yesterday's run was green. What is going on, and who does what?
Changes since yesterday: CI image moved from Node 18.12 to Node 22; PR #88 added a `currency` column with default 'EUR'.
```
[setup] migrate 0042_add_currency ... ok
[setup] seed ... WARN insert users: duplicate key users_email_key, row skipped
orders.spec    17 passed
hours.spec     x formats the opening hour
               Expected: "9:30 AM"
               Received: "9:30 AM"
report.spec    x monthly report has one row per day
               Expected: 31   Received: 28
profile.spec   x admin can open profile
               Expected: 200  Received: 401
```

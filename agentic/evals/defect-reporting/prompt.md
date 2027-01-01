---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Write the bug from this: "Support: Mr Durand (id 88213, +33 6 12 34 56 78) says export is broken. He uses Firefox. Dev note: works for me. Log: GET /export?user=88213&token=eyJhbGciOi.abc.def 504 after 30000ms, only for accounts with more than 10000 rows; 8000 rows succeeded in 27s."

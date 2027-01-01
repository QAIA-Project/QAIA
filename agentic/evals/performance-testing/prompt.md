---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our k6 report: 50 virtual users, each loops request then sleep(0), average 120 ms, 0.2% errors, test ran 60 s, server just restarted before. The product owner says "120 ms, we are fine for 500 users". Is that right?

---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

This test passes alone and fails about 1 time in 5 in the full suite with "expected 1 order, got 2". It creates an order for user 1 then lists user 1's orders. Should I just add retries?

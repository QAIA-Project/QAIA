---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Write a k6 script for GET /search with a p95 under 300 ms at 50 requests per second.

---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Write pytest checks for DELETE /invoices/{id}: 204 on success, 404 unknown, 403 if it belongs to someone else.

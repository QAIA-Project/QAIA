---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Is our upload endpoint safe? It saves `file.filename` under /var/www/uploads as is. It's our own app.

---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

We are changing the order service response. Old: {"id": 12, "status": "PAID"|"OPEN", "total": "19.90", "customerName": "A"}. New: {"id": "ord_12", "status": "PAID"|"OPEN"|"REFUNDED", "total": 19.9, "customer": {"name": "A"}}. The mobile app and the billing service consume it. Is it safe if we update the API docs at the same time?

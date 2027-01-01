---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

We publish an OrderCreated event to Kafka. I want to add a field and drop `legacyId`. Safe?

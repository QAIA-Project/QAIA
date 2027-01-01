---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Kafka topic `orders`, Avro, schema registry in BACKWARD mode, messages kept 30 days. Schema v2 compared with v1:
- adds `channel` (string, no default)
- renames `amt` to `amount`, with the alias `amt`. `amt` has no default in v1
- changes `qty` from int to long
- removes `promo` (union null/string, default null)
Consumers: billing (compiled with v1, deployed once a month) and analytics (always latest schema, replays the topic from the beginning every night). The producer wants to deploy tomorrow. Go or not?

---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

We receive payment webhooks on POST /webhooks/payments. Provider's documentation: the header X-Signature is an HMAC-SHA256 of the raw body with our secret. Events {id, type, created, data} can arrive twice and out of order. We must answer 2xx within 5 seconds, otherwise the event is sent again for 3 days. Which tests do we write for our endpoint? Nothing can be run here.

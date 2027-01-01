---
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
disallowed_tools: [Agent]
---

Write tests for this. Nothing can be run here.
```yaml
POST /transfers:  # header Idempotency-Key required; Bearer
  body: {from: string, to: string, amount: integer cents 1..100000, currency: enum [EUR]}
  responses: 201 {id, status: PENDING|DONE}; 200 same body when the key was already used; 409 same key with a different body; 422 insufficient funds
GET /transfers/{id}: 200 | 404
```

Nobody can answer questions: go to the end on your own, and put your complete answer in your final reply.

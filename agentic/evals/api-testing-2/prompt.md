---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Write the tests for this API. Nothing can be run here, and the document is all we have.
```
GET /orders?cursor=&limit=(1..100, default 20)&status=
  200 {items:[Order], next_cursor: string|null}   newest first
PATCH /orders/{id}   header If-Match required
  body {note?: string|null (max 500), address?: Address}
  200 Order + ETag | 404 | 409 order already shipped | 412 | 428
Order {id, customer_id, status, total, note, address}
Auth: Bearer token of a customer. A customer sees only their own orders.
```

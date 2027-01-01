---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Write the ticket(s) from my notes.
"Preprod 5.3.1, Firefox 133, logged as Marie Dupont marie.dupont@gmail.com. In the cart I set the blue mug (10 EUR) from 2 to 3, total stays at 20 EUR. F5 and it shows 30. Happened 2 times out of 5. Tried once in Chrome, was fine. Also the logo is blurry. I think the browser cache is the problem. Network tab: PUT /cart -> 200 {"qty":3,"total":2000}, after F5 GET /cart -> 200 {"qty":3,"total":3000}. Bearer eyJhbGciOi..."

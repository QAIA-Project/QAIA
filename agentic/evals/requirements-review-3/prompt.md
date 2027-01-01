---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Three sources for the same feature, the sprint starts tomorrow. What do we ask the product owner?
Story: "A promo code can be used once per customer."
API: `POST /cart/coupon` -> 200 cart with discount, 404 unknown code, 409 already used
Mock-up, cart page: "SUMMER: used 1 of 3 times"
Help page, already online: "SUMMER is valid until 31 August."

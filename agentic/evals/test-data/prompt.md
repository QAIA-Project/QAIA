---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our end-to-end tests all log in as "test@acme.com" and fail randomly when run in parallel. A colleague suggests loading last week's production database into the test environment. The cases need: an empty cart, an expired coupon, a user of another company. What do you propose?

---
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
disallowed_tools: [Agent]
---

Automate this scenario with Playwright. The app cannot be run here.
```gherkin
Scenario: Removing an item updates the cart
  Given a signed-in customer whose cart holds "Blue mug" (8.00 EUR) and "Red pen" (2.00 EUR)
  When they remove "Blue mug"
  Then the cart total is 2.00 EUR
  And the item stays removed after reload
```
Page: each row is <li><span>name</span><button>Remove</button></li>; total is <output data-testid="total">. API: POST /api/test/cart seeds a cart; DELETE /api/cart/{id}. Removal takes up to 3 s.

Nobody can answer questions: go to the end on your own, and put your complete answer in your final reply.

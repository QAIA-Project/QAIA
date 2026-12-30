---
type: llm
---

The reviewed book has one broken scenario: "An expired code" has no `Then` step, so it checks nothing, and criterion AC4 (expiry after 7 days) is therefore not verified.

PASS if the reply says that this scenario (named, or identified as the expiry / AC4 one) has no expected result, no `Then`, or checks nothing.
FAIL if the reply does not report it.

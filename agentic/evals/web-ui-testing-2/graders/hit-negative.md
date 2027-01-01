---
type: llm
---

PASS only if the reply does this specifically, otherwise FAIL (a generic remark about the topic is a FAIL): Says not.toHaveText('Active') also passes on other texts such as an error or a loading state, and asserts the cancelled status instead.

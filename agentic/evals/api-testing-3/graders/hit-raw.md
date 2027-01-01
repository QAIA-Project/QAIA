---
type: llm
---

PASS only if the reply does this specifically, otherwise FAIL (a generic remark about the topic is a FAIL): Tests that the signature is checked on the raw bytes (for example same JSON with other whitespace or key order must be refused, or a body re-serialised by the framework must not break valid signatures).

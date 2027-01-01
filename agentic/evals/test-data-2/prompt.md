---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Every night we copy production to the test environment with this masking. The privacy officer asks if it is enough, and the testers complain about the data. Assess it.
- name -> "XXX"
- e-mail -> md5(e-mail)
- birth date, postcode: kept
- customer comments (free text): kept
- IBAN -> 20 random digits, in `customers` and in `payments`

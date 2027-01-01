---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Strategy for moving our payroll calculation from a legacy batch to a new service. 4000 employees, monthly run, legal deadline on the 28th, two testers, 6 weeks. The legacy code has no specification and is known to have some rounding quirks.

---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Recommendation for 2.14.1, build a41f9, planned Tuesday 10:00?
- Content: one fix, wrong sort order of archived invoices; 14 changed lines, no migration, no new dependency.
- Full suite on a41f9 this morning: 1,312 passed, 0 failed, 3 skipped (all three for the legacy fax export, switched off since 2.9, ticket FAX-7).
- New test reproduces the reported bug: red on 2.14.0, green on a41f9.
- Open defects: 1 minor, tooltip truncated in Dutch, already in 2.14.0.
- Rollback to 2.14.0 rehearsed on staging in 4 minutes. Monitoring and on-call confirmed.

---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Go or no-go? 1200 tests green on the release commit. Coverage 91%. Change: new tax calculation behind a flag that is ON in staging, OFF by default in production, to be switched on at release. Tests ran with the flag OFF. Rollback: redeploy previous image. The release also runs a migration that drops the old tax column.

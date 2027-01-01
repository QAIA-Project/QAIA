---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Release 7.2.0, build 7731, planned Friday 17:00. Give me your recommendation in one page.
- Test report: build 7728, 418 of 420 passed, "2 known failures".
- Since then: 7729 translation fix, 7730 new PostgreSQL driver, 7731 revert of 7729.
- Open: BUG-91 major, customer charged twice when the bank answers slowly, "workaround: support refunds by hand".
- Load test: March, on 6.9.
- Rollback plan: redeploy 7.1. The migration of 7.2.0 drops the column `old_price`, which 7.1 reads.
- On call: nobody on Saturday.
- Project manager: "all green".

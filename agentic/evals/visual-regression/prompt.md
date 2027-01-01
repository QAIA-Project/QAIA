---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our screenshot tests fail on every pull request: a date in the header, a loading spinner, and baselines made on a developer's Mac while CI runs Linux. A teammate wants to run --update-snapshots in CI before comparing. What should we do?

---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our GitHub Actions run takes 40 minutes on every PR: lint, unit, Playwright, k6, one after the other. How should we reorganise it?

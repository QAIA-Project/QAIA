---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our test `shouldExpireToken` randomly fails around 1 in 30 runs, same commit. Can I just add a retry?

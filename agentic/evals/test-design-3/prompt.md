---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Test cases for support tickets. open -> assigned -> resolved -> closed. Only the assignee can resolve. The customer can reopen a resolved ticket within 7 days, it goes back to assigned. After 7 days a resolved ticket closes by itself.

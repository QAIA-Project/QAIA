---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Rewrite this so it stops breaking: `await page.locator('div > div:nth-child(3) > button').click(); await page.waitForTimeout(3000);`

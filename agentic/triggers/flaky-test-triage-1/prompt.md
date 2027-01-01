---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Ce test passe une fois sur cinq en CI et toujours chez moi : `await page.click('#save'); expect(await page.textContent('.toast')).toBe('Saved')`.

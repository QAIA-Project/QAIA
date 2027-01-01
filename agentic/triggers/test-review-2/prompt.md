---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

We have 95% coverage but bugs keep slipping through. Here's a typical one: `test('discount', () => { const d = applyDiscount(100, 'VIP'); expect(typeof d).toBe('number') })`. Thoughts?

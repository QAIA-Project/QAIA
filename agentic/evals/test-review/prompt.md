---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Are these tests good enough? Rule: "A password must be at least 12 characters and contain a digit. After 5 failed logins the account locks for 15 minutes."
```js
test('password ok', async () => { const r = await register('abcdefghijk1'); expect(r).toBeDefined(); });
test('short password', async () => { try { await register('abc1'); } catch (e) { expect(e).toBeTruthy(); } });
test('login', async () => { for (let i = 0; i < 3; i++) await login('bob', 'wrong'); expect(true).toBe(true); });
```

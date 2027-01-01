---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Review these tests. Rule: "Transfer: amount > 0 and <= balance. Daily limit 1000 EUR per account, across all transfers of the calendar day."
```js
beforeAll(() => db.seed({ a: 5000, b: 0 }));
test('transfers', async () => { await transfer('a','b',600); expect(balance('b')).toBe(600); });
test('daily limit', async () => { await expect(transfer('a','b',600)).rejects.toThrow(); });
test('no overdraft', async () => { await expect(transfer('b','a',10000)).rejects.toThrow(); });
test('negative', async () => { expect(transfer('a','b',-5)).rejects.toThrow(); });
```

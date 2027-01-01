---
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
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

Nobody can answer questions: go to the end on your own, and put your complete answer in your final reply.

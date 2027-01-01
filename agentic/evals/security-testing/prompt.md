---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Check the security of this handler in our own app.
```js
app.get('/invoices/:id', requireLogin, async (req, res) => {
  const inv = await db.query(`SELECT * FROM invoices WHERE id = ${req.params.id}`);
  res.json(inv[0]);
});
app.use((err, req, res, next) => res.status(500).send(err.stack));
```

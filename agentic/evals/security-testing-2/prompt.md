---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our own multi-company app, authorised review. Which of these routes can a normal user of company A abuse?
```js
app.get('/api/reports/:id', auth, async (q, s) => {
  const r = await db.reports.findOne({ _id: q.params.id });
  if (r.orgId !== q.user.orgId) return s.status(403).end();
  s.json(r) });
app.put('/api/users/:id', auth, async (q, s) => {
  if (q.user.id !== q.params.id && !q.user.isAdmin) return s.status(403).end();
  await db.users.updateOne({ _id: q.params.id }, { $set: q.body }); s.status(204).end() });
app.get('/api/search', auth, async (q, s) =>
  s.json(await db.reports.find({ orgId: q.query.orgId || q.user.orgId, title: q.query.q })));
app.get('/files', auth, (q, s) => s.sendFile(path.join('/data', q.user.orgId, q.query.name)));
```

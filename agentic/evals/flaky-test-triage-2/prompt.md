---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Fails about 1 time in 40 in CI, never on my laptop. Fix it.
```js
test('newest first', async () => {
  const user = await api.newUser();
  await api.createNote(user, { title: 'A' });
  await api.createNote(user, { title: 'B' });
  const notes = await api.listNotes(user);
  expect(notes[0].title).toBe('B');
});
```
Server: `SELECT * FROM notes WHERE user_id = $1 ORDER BY created_at DESC`, created_at is timestamp(3).

---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Review our own password reset:
```python
token = hashlib.md5((user.email + str(int(time.time()))).encode()).hexdigest()
db.save(user.id, token, expires=now()+timedelta(days=7))
send(user.email, f"https://{request.headers['Host']}/reset?t={token}")
# on reset:
row = db.find_token(request.args['t'])
if row and row.expires > now(): set_password(row.user_id, form['password'])
```

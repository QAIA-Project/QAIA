---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Authorised check of our own web app, staging. Which tests, in which order, and what do you already suspect?
- Session: JWT in a cookie, 24 h, `HttpOnly; Secure; SameSite=None`
- CORS: answers with the caller's Origin and `Access-Control-Allow-Credentials: true`
- JSON API; the body parser also accepts `text/plain`
- Logout clears the cookie in the browser. Changing the password does nothing to the session.

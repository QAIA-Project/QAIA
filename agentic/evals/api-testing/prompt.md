---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Write the API tests for this. I cannot run anything here.
```
POST /users  (auth: Bearer, role admin)  body: {email (required, email), age (integer 18-120)}  201 {id, email, age}; 400; 409 duplicate email
GET /users/{id}  (auth: Bearer; a user may read only themselves, admin any)  200 {id,email,age}; 404
```

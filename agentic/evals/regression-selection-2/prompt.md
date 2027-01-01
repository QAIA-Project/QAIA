---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

We must ship today and have 45 minutes of test time, one runner. Suites: auth 5 min, invoices 8, checkout-old 12, checkout-new 10, search 9, customer-import 6, report 5, long-upload 7. Change:
```
migrations/0091.sql   ALTER TABLE users ALTER COLUMN email TYPE citext
config/prod.yml       SESSION_TTL: 3600 -> 900
src/utils/money.ts    round half up -> round half to even
package-lock.json     jsonwebtoken 8.5.1 -> 9.0.2
flags.yml             new_checkout default: false -> true
```
Which suites?

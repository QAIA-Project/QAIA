---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our impact tool (coverage map built 5 weeks ago) selects 14 unit tests for this change, all green in 40 seconds. Merge?
```
templates/emails/invoice.html   | 22 ++++---
db/views/v_open_invoices.sql    |  6 +-     -- WHERE status <> 'paid'  ->  WHERE status = 'open'
src/mailer/render.py            |  3 +
```
Statuses in the code: open, partially_paid, paid, disputed. Tests of the mailer mock the database.

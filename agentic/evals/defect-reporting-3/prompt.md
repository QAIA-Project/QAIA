---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Open a new ticket or not? My finding: version 2.9.0, Belgian invoice with 3 lines of 20.02 EUR, VAT 21%. The PDF shows VAT 12.60. Our accounting rule says VAT is rounded on the total of the invoice.
Existing tickets:
#201 closed in 2.8.0 "Belgian invoices use the French VAT rate"
#214 open "PDF total sometimes one cent off", no example
#220 open "VAT rounded line by line", reported on credit notes, 2.7
#231 open "PDF shows a comma instead of a dot"

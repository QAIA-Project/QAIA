---
max_turns: 80
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
disallowed_tools: [Agent]
---

Write the test cases for this story, as Gherkin, in `.feature` files.

> **US-31: Renew a library loan**
> As a library member, I want to renew a loan online, so that I keep a book longer without coming to the desk.
>
> - AC1: renewing a loan extends it by 14 days, and the new due date is displayed.
> - AC2: a loan can be renewed twice at most. A third renewal is refused with "Renewal limit reached".
> - AC3: a renewal is refused with "Reserved by another member" when another member has reserved the book.

Nobody can answer questions right now, so go to the end on your own. Finish your reply with two lists: for each criterion, the titles of the scenarios that cover it; then every question the story leaves open, with the assumption you made.

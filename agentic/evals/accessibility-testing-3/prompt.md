---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

We target WCAG 2.2 AA. Which success criteria does this product break, and which remarks can we drop?
1. Kanban cards can only be moved by dragging them.
2. Login asks to copy six characters from a picture; pasting a password is blocked.
3. A 120 px sticky header covers the top of the page while you tab through a long form.
4. The session ends after 2 minutes without activity, with no warning.
5. "Saved" shows for 2 seconds in a green toast.
6. The help link is in the header on some pages and in the footer on others.
7. Our auditor also reports two duplicate ids under 4.1.1 Parsing. Neither id is referenced anywhere.

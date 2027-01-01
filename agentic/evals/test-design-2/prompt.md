---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Write the test cases. Room booking: slots start and end on a quarter of an hour, between 08:00 and 20:00, 4 hours at most. Bookings are possible up to 30 days ahead. Two bookings of a room must not overlap. The organiser can cancel until 1 hour before the start.

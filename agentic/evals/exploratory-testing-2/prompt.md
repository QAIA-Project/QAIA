---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Debrief my session. Charter: explore the CSV customer import to discover lost or altered data. Box: 60 minutes, 10:00 to 11:00.
10:00 start, staging build 88
10:05 200 rows, message "200 customers imported". List shows 198
10:12 same file again: "200 customers imported". List still 198
10:20 same file with ; as separator: green message "0 customers imported"
10:31 row "Łukasz Żak" is listed as "Lukasz Zak"
10:40 phone call
10:55 back, tried a file of 5 rows with an empty e-mail: accepted
11:00 stop

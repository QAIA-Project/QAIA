---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Target: 350 requests/s with p95 under 400 ms. Ops proposes to double the number of application servers (2 to 4). Good idea?
| offered rps | achieved rps | p95 ms | errors | app CPU | DB pool in use (2 x 25) | dropped iterations |
|---|---|---|---|---|---|---|
| 100 | 100 | 180 | 0% | 35% | 20 | 0 |
| 200 | 200 | 210 | 0% | 52% | 40 | 0 |
| 300 | 298 | 950 | 0.1% | 55% | 50 | 0 |
| 400 | 310 | 4200 | 2% | 56% | 50 | 5400 |

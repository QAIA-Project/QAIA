---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

All our Pact checks were green and production still broke on Friday: the provider removed `user.phone`, and the mobile app 5.1 shows a blank profile. Our setup: each consumer's main branch publishes its pact; the provider's pipeline verifies the latest pact of each consumer, then deploys. The mobile team stopped reading `phone` in 5.2, which is on main and in beta. 70% of users are on 5.1. What was wrong and what do we change?

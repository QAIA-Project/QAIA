---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Which of these changes break consumers? The consumers are a mobile app released 8 months ago (still used) and a Java billing service with strict enum parsing.
1) add optional field "note" to the response 2) add value "ON_HOLD" to response enum status 3) make request field "phone" optional (was required) 4) response field "total" changes from always present to omitted when zero 5) add a new required request header "X-Client-Version"

---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Android app v6 next week. Changes: login token moves from SharedPreferences to encrypted storage (Keystore), local database from schema 11 to 14, minimum Android goes from 8 to 10, we start to send push notifications. Users today: 60% on v5 (schema 11), 25% on v4 (schema 9), 15% older. Give the upgrade test plan. No device here.

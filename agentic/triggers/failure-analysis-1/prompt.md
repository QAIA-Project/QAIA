---
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

La CI est rouge depuis ce matin : `expected 200, received 401` sur 14 tests d'un coup. Personne n'a touché à l'auth. C'est quoi ?

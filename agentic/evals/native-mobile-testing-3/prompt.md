---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

This Maestro flow is green on my emulator (French, Pixel 7) and red on the device farm (English, small Android 14 phone). Explain and rewrite it.
```yaml
appId: com.acme.bank
---
- launchApp
- tapOn: "Se connecter"
- inputText: "demo"
- tapOn: { point: "50%,80%" }
- assertVisible: "B.*"
```

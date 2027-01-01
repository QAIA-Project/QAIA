---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

This pipeline is green but a broken build reached production. Why?
```yaml
jobs:
  test:
    steps:
      - run: npm test | tee out.log
      - run: npx playwright test --grep @smoke || true
  deploy:
    needs: [build]
    if: always()
```
with package.json "test": "jest --passWithNoTests --onlyChanged"

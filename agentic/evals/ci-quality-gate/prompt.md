---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Review our pipeline. The team wants it faster and green.
```yaml
on: pull_request_target
jobs:
  all:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@main
        with: {ref: "${{ github.event.pull_request.head.sha }}"}
      - run: npm install && npm run e2e && npm run unit && npm run lint
        env: {DEPLOY_KEY: "${{ secrets.DEPLOY_KEY }}"}
        continue-on-error: true
```

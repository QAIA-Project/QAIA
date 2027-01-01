---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Required check on main: `report`. Review this workflow, a broken checkout page got merged last week.
```yaml
on:
  pull_request_target:
    paths: ['src/**']
jobs:
  e2e:
    runs-on: ubuntu-latest
    strategy: { matrix: { shard: [1, 2, 3] } }
    steps:
      - uses: actions/checkout@v4
        with: { ref: "${{ github.event.pull_request.head.sha }}" }
      - run: npm ci
      - run: npx playwright test --shard=${{ matrix.shard }}/4
        env: { API_KEY: "${{ secrets.STAGING_KEY }}" }
  report:
    needs: e2e
    if: always()
    runs-on: ubuntu-latest
    steps:
      - run: echo "see the artifacts"
```

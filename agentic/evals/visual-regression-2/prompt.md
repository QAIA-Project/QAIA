---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our screenshot tests are always green, yet last week the basket button was missing for two days. Why?
```ts
await expect(page).toHaveScreenshot({ fullPage: true, maxDiffPixelRatio: 0.05, mask: [page.locator('.price')] })
```
Page size about 1280 x 4000. CI step: `npx playwright test || npx playwright test --update-snapshots`. Developers create the reference images on their Macs, CI runs on Linux.

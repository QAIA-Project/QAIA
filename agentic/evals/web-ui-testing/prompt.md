---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Fix this flaky Playwright test and make it good. The save takes 1 to 6 seconds.
```js
test('save', async ({ page }) => {
  await page.goto('/profile');
  await page.locator('div.form > div:nth-child(2) input').fill('Ada');
  await page.locator('.btn-primary').click();
  await page.waitForTimeout(3000);
  expect(await page.locator('.toast').count()).toBeGreaterThanOrEqual(0);
});
```

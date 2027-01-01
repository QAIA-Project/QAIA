---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Why can this Playwright test pass while the feature is broken? Rewrite it.
```js
test('remove item', async ({ page }) => {
  await page.route('**/api/cart/**', r => r.fulfill({ status: 200, body: '{}' }));
  await page.goto('/cart');
  await page.getByRole('button', { name: 'Remove' }).first().click();
  expect(await page.getByText('Blue mug').isVisible()).toBe(false);
});
```

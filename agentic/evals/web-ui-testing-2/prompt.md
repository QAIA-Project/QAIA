---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Green for months, and cancelling an order has been broken since Tuesday. Explain and repair.
```ts
test('cancel order', async ({ page, request }) => {
  const o = await (await request.post('/api/orders', { data: { email: 'qa@test.com', qty: 1 } })).json();
  await page.goto(`/orders/${o.id}`);
  page.getByRole('button', { name: 'Cancel order' }).click();
  page.on('dialog', d => d.accept());
  await page.waitForLoadState('networkidle');
  await expect(page.locator('.status')).not.toHaveText('Active');
  await expect(page.getByTestId('total')).toContainText('1');
});
```

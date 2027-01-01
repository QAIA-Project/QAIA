---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Fails about 1 in 30 runs in CI only:
```js
const before = await api.count('/orders');
await page.getByRole('button',{name:'Order'}).click();
await expect(page.getByText('Thank you')).toBeVisible();
expect(await api.count('/orders')).toBe(before + 1);
```
The page shows "Thank you" optimistically as soon as the button is clicked. The button has no disabled state. Other tests create orders too.

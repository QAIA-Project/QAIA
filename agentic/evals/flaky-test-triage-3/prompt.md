---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Our sign-up test fails 1 in 15, in CI only. Trace of a failing run: the e-mail field is filled, then empty again; the click works; the browser goes to `/signup?email=`; the test times out waiting for "Welcome". The page is rendered on the server with Next.js. My colleague wants `waitForLoadState('networkidle')` and two retries.
```js
await page.goto('/signup');
await page.getByLabel('Email').fill('a@b.co');
await page.getByRole('button', { name: 'Join' }).click();
await expect(page.getByText('Welcome')).toBeVisible();
```

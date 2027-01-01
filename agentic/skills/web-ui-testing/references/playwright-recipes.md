# Playwright recipes

## Dialog

```ts
page.once('dialog', async d => { expect(d.message()).toContain('Delete'); await d.accept() })
await row.getByRole('button', { name: 'Delete' }).click()
```
Also test the refusal: dismiss, and the item is still there.

## One row in a table

```ts
const row = page.getByRole('row').filter({ hasText: 'Blue mug' })
await expect(row).toHaveCount(1)
await row.getByRole('button', { name: 'Remove' }).click()
await expect(row).toHaveCount(0)
await page.reload()
await expect(page.getByRole('heading', { name: 'Cart' })).toBeVisible()   // the page is really there
await expect(row).toHaveCount(0)
```

## Two tabs, two users

Two tabs of one person: two pages of the **same** context. Two people: two contexts. Open the second before the action when it must update by itself,
and do not reload it.

```ts
const second = await context.newPage()
await second.goto('/board')
```

## Background work

`await expect(x).toHaveText('Ready', { timeout: 30_000 })`, or `expect.poll` on the API. Give the test itself a longer limit than the assertion
(`test.setTimeout`). Assert also that the intermediate state is shown, if the requirement says so.

## A picture really changed

Visible is not enough: a broken or an old picture is "visible" too.

```ts
const before = await img.getAttribute('src')
// ... action ...
await expect(img).not.toHaveAttribute('src', before!)
await expect.poll(() => img.evaluate((i: HTMLImageElement) => i.complete && i.naturalWidth > 0)).toBe(true)
```
When the address stays the same and only the content changes, compare the bytes of the answer, or ask for an observable sign.

## Files

Upload: `setInputFiles` on the input, even a hidden one. Without a reachable input, wait for the `filechooser` event before the click. Download:
start `page.waitForEvent('download')` before the click, then check name and content.

## Login state

Log in once by the API, keep `storageState`, one account for each worker when the tests change the account. One test alone covers the login screen.

## When to replace the network

Replace what is not yours or cannot be provoked: a payment provider, an error 500, a slow answer. Never the thing under test. Name the limit in
the title.

## Time

`page.clock` controls the browser only. The server keeps its own time.

## From Gherkin

One scenario, one test, its ID in the title. `Given` becomes API or fixture, `When` one action, each `Then` at least one assertion with the same
meaning. A `Then` that cannot be observed is reported as blocked, not replaced by something easier. Keep `test.step` for reading, not for
chaining scenarios.

## Before you deliver

Would the test fail if the button did nothing? If the page was blank? If another item was changed? If the change was lost on reload?

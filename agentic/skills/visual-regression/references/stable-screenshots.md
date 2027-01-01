# Stable screenshots

## Configuration to adapt

```ts
// playwright.config.ts
expect: { toHaveScreenshot: { maxDiffPixels: 50, animations: 'disabled', caret: 'hide', scale: 'css' } },
use: { viewport: { width: 1280, height: 800 }, locale: 'en-GB', timezoneId: 'Europe/Paris', colorScheme: 'light' },
```

```ts
test('basket summary', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2027-01-15T10:00:00+01:00'))
  await page.goto('/basket?fixture=two-items')
  await page.evaluate(() => document.fonts.ready)
  const box = page.getByRole('region', { name: 'Summary' })
  await expect(box.getByRole('button', { name: 'Pay' })).toBeVisible()
  await expect(box).toHaveScreenshot('basket-summary.png')
})
```

An absolute number of pixels on a small area is easier to reason about than a ratio on a long page.

## References

- Made in the container used by the CI, by a job started by a person, which proposes the images in a change that someone reviews.
- In the repository, one folder for each platform that is really compared. Delete the others.
- The CI refuses to write missing references (`--update-snapshots=none`).
- A browser update: its own change, before or after, never mixed with a feature.

## Mask or replace?

Replace first: fixed picture, fixed text, fixed date. Mask only what you cannot fix, as small as possible, and check its content by an assertion.

## What to cover

| Worth a picture | Better with an assertion |
|---|---|
| Components and their states: normal, focus, disabled, error, loading, empty | A text, an amount, a presence |
| Dense layouts, tables, printed documents | The order of elements |
| Dark theme, longest language, narrow width | Accessibility names |

Ten useful pictures are looked at. Six hundred are accepted without looking.

## Review

For each difference: old, new, and the difference, at real size. Ask: can it still be read, reached, understood? Is a state still told apart
from another? Was it asked for? A tiny area can be the whole difference between active and disabled.

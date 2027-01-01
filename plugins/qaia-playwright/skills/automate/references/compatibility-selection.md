# Browser and device compatibility: choose, do not cover

Playwright runs natively on Chromium, Firefox and WebKit, and emulates devices. The mechanics are
therefore already there: `examples/medibook` has carried an `e2e-mobile` project on a Pixel 7 for
several sprints.

**What was missing is not the mechanics, it is the reasoning.** This note supplies it. There is no
separate skill, because multiplying a suite by an array of browsers is not a competence, it is a
line of configuration. The competence is choosing what to replay.

## The trap, named first

An exhaustive matrix — every scenario × every engine × every device — **costs a lot and catches
little**. It triples CI time and multiplies flakiness, and the vast majority of the extra runs
re-check business logic that depends on no engine.

A scenario that calls an API and checks a status gives exactly the same result on three engines.
Replaying it three times buys nothing.

## What really depends on the engine

Replay on several engines whatever touches **rendering, input or a browser API**:

| Subject | Why it diverges |
|---|---|
| Layout, `flex`/`grid`, overflow | distinct rendering engines |
| `date`, `number`, `file` fields | native controls, very different between WebKit and Chromium |
| Focus, tab order, keyboard navigation | diverging native behaviour |
| `localStorage`, third-party cookies, `SameSite` | privacy policies that differ by engine |
| Media formats, fonts | uneven support |
| Gestures, `viewport`, system bars | this is the very subject of mobile |

## What does not depend on it

- **Everything that goes through `request`** — an API test has no engine. In `examples/expense-demo`
  that is 43 tests out of 56: replaying them on three browsers would add 86 runs that cannot
  discover anything.
- **Business logic checked through text** — an amount, a status, a message.
- **Visual snapshots** — they are already per platform (`*-win32.png`); crossing them with several
  engines multiplies the references to regenerate, not the defects found.

## The rule

**One `e2e` project per engine, never more, and never on the other types.**

```js
projects: [
  { name: 'api',          testMatch: /api\..*\.spec\.js/ },                       // no engine
  { name: 'e2e-chromium', testMatch: /e2e\..*\.spec\.js/, use: devices['Desktop Chrome'] },
  { name: 'e2e-webkit',   testMatch: /e2e\..*\.spec\.js/, use: devices['Desktop Safari'] },
  { name: 'e2e-mobile',   testMatch: /e2e\..*\.spec\.js/, use: devices['Pixel 7'] },
  { name: 'a11y',         testMatch: /a11y\..*\.spec\.js/, use: devices['Desktop Chrome'] },
  { name: 'visual',       testMatch: /visual\..*\.spec\.js/, use: devices['Desktop Chrome'] },
]
```

WebKit before Firefox if only one extra engine is possible: it diverges the most, and it is the
engine of every browser on iOS.

## An expected difference is not a defect

Some divergences are **conformant**: an `<input type="date">` does not look the same on WebKit and
on Chromium, and neither is wrong. A test that fails on that is a badly written test, not a
compatibility defect.

This has a direct consequence on how to write: aim at the **observable behaviour** — the value the
application receives — rather than at the mechanics of interacting with the native control. A test
that depends on how an engine opens a date picker does not test the application.

## What to refuse

- **Widening the matrix for reassurance.** Each added project must name what it can discover that
  the others do not.
- **Crossing visual tests and engines without an explicit need.** References are already per
  platform; crossing them multiplies maintenance before it multiplies findings.
- **Replaying API tests on several engines.** They have none.
- **Treating a native rendering difference as a defect** without having checked that the observable
  behaviour differs too.

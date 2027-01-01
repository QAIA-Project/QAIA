# Causes in depth

## The page is visible and not yet interactive

A page rendered on the server shows its form before its code is attached. During this time:

- what is typed can be erased when the code takes over;
- a click on a submit button sends the form the browser's own way: reload, with the fields in the address if the method is GET;
- a click on another button does nothing.

Signs: address with `?field=`, field empty again, fails on slow machines only. Trigger it by delaying the script files. "Network idle" does not
mean "attached". Repairs in the product: button disabled until ready, a form that also works without script (method POST), values kept. Repair in the
test: wait for the state that the product now shows.

Personal data in an address ends in logs and history: report it too.

## Equal timestamps

Two rows created in the same millisecond have no order between them. The database may return either, and may change its mind. It touches users:
a list that moves, a page that repeats or skips a row. Repair: second sort key that follows creation, such as a sequence. A random identifier makes
the order stable but not the order of creation.

Trigger it by writing the same timestamp on two rows.

## Assertions that do not wait

`expect(await locator.isVisible()).toBe(true)` looks once. `await expect(locator).toBeVisible()` looks until the limit. The same goes for
`textContent()` followed by a comparison.

## The answer came before the listener

Register the wait for an answer, a download, a dialog or a new tab **before** the action that causes it.

## Answers in another order

Typing sends several requests. The oldest can come last. Look at the times in the trace. Product defect: the page must ignore an answer that is no
longer the last question.

## Order of tests

Run the failing test alone, then after each half of the others, and halve again: a few runs find the one that disturbs it. Look for globals,
singletons, mocks not restored, rows left, fixed clock not released.

## Around midnight and at the end of the month

List the hour of each failure. Two zones, server and test, give two dates for some hours each day. Repair with a controlled clock, or compute the date in
the product's zone.

## Quarantine

Only with: cause or ticket, owner, end date, and the risk no longer covered. The test still runs, outside the gate. At the end date it is repaired or
deleted. Never for a test that covers the change being merged.

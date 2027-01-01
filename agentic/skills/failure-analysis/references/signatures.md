# What failures usually say

| Signature | Look at first |
|---|---|
| Connection refused, then hundreds of failures | One cause: the service did not start, or started late. Read its own log |
| 401 or 403 on many tests at once | Expired secret, token or certificate, changed account, clock. Not hundreds of defects |
| 401 on one test | The account of this test: was it created? |
| Timeout while waiting for an element | The name changed, something covers it, or the page shows an error. Look at the capture |
| Expected and received look identical | Kind of space, apostrophe, accents in two forms, line ends, text against number |
| One day, one hour or one unit of difference | Zone, summer time, length of the month, included or not |
| Fails from the first of the month or of the year | Value fixed in the test, or period computed from today |
| Count is double | Delivered again, handler registered twice, retry without protection |
| Passes alone, fails with others | Shared state: go to flaky-test-triage |
| "Out of memory", killed, exit 137 | The machine, or a real leak |
| Snapshot differs everywhere | Browser, fonts or runtime updated |

## A new runtime or image

Language data changes between versions: names of months, currency and time formats, sort order. Recent Unicode data put a **narrow no-break
space** (U+202F) in some formats where there was a plain or a no-break space. The test compares text with the old one. Repair: compare after
normalising spaces, or fix the format used by the product if other systems read it. Show the codes of both characters to prove it.

Also: stricter security defaults, changed time zone of the image, other default for network addresses.

## Failures due to the date

What does today's date make true that was false yesterday: month of 28 days, first day of a period, year, Sunday, summer time, a voucher
or certificate that ended? Decide: does the test have a fixed value, or does the product count wrongly on that day? Both exist.

## Seeds and migrations

"Row skipped", "already exists", "ignored" in the set-up is not noise. The row that exists may have another password, role or status than the test
expects.

## Delivered at least once

Queues give a message again when it is not acknowledged within a time. If the work takes longer, a second copy of the work starts. Signs: two
receptions separated by exactly the limit; slow runs fail, quick ones pass. The defect is in the product: the effect must happen once even
when the message comes twice. A longer limit only makes it rarer.

## Worked analysis

Three reds: `search` (timeout), `login` (expected "Welcome", got "Bienvenue"), `export` (timeout). Changes: image updated, index rebuilt.

- `login`: environment. The image has another default language. Proven by `LANG` printed in the log. Fix: set the language in the test.
- `search` and `export`: same first error, "index not ready", 8 seconds after start. One cause, likely the rebuilt index. Check: run `search` alone, 60
  seconds after start. If green, the set-up must wait for the index. And production: what does a user see during a rebuild? Question for the product.

# Tested against a ticket written by a human

A rubric scores a report against criteria we chose ourselves. An **existing human ticket, on the
same defect**, is a yardstick we did not make. It is rarer, and worth more.

The defect: `_dependent` in `typicode/json-server`. Found by QAIA on 2026-08-08 by generating from
the README alone (`eval/external-application-2026-08-08/`), scenario `@QAIA-EXT-030`. Found by a
human on 2024-05-29, [issue #1551](https://github.com/typicode/json-server/issues/1551), author
`wll8`.

## The human ticket, in full

> **`_dependent` value error**
>
> The parameter in the document is `_dependent`, but in the code it is `dependent`, so the data
> is not retrieved correctly.
>
> - version 1.0.0-beta.0
> - Document location *(link to line 191 of the README at commit 0f392e6)*
> - Code location *(link to line 113 of `src/app.ts` at the same commit)*
> - *(screenshot)*

Four lines. They are enough.

## Comparison, item by item

| | Human ticket (#1551) | QAIA report |
|---|---|---|
| Cause | **named exactly** — `dependent` vs `_dependent`, with the link to the line | `not established` |
| Promise | link to the line of the README | quoted **verbatim** with its position |
| SUT version | `1.0.0-beta.0` | exact commit `8fb0f72` |
| Reproduction | none — the reader has to rebuild it | **replayable test** `@QAIA-EXT-030` |
| Expected / observed | in a screenshot | in text, quoted from the trace |
| Severity | absent | Major, with its argument |
| Traceability to a requirement | implicit | `@QAIA-EXT-030` → `.feature` → frozen README |
| Length | 4 lines | ~25 lines |

## What it says, which is not flattering

**The human ticket wins on the only point that saves time for whoever fixes it: the cause.** `wll8`
opened `src/app.ts`, saw the line, and gave the maintainer the correction in one sentence. The fix
`1b7c0fb` arrived five days later, and it is exactly what the ticket said.

QAIA could not do that: the protocol of the campaign forbade it to open the code. So it wrote
`Cause: not established`, which is honest and **less useful**.

**This is not a limit of the skill, it is a limit of that campaign's protocol.** Reading the source
is observing; a report that quotes the line it read respects the rule "never assert a cause that was
not observed". The rule forbids *guessing*, not *looking*.

## What QAIA brings that the human ticket does not have

- **A test that fails on demand.** `#1551` asks the maintainer to rebuild the case. `@QAIA-EXT-030`
  replays in one command, and will go red again at the first regression.
- **The promise quoted, not linked.** A link to a line of a README points at a file that moves —
  precisely what happened here: the section has changed since. The May 2024 README is frozen in
  `sources/`, so the quote stays checkable (`check_requirement_drift.py`, D148).
- **Expected and observed in text.** A screenshot cannot be searched, cannot be diffed, and does not
  survive the link that hosts it.

## The conclusion, as it is

Neither dominates. The human is better on the cause because they read the code. The machine is
better on reproduction, traceability and form — the less interesting and more tedious half, and
therefore exactly the one worth automating.

The best possible report does both: **start from the contract to find**, then **open the code to
name**. That is what the skill asks for, and the protocol of the external campaign deliberately
forbade the second half.

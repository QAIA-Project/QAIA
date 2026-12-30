# Step 9 — exports, on request

The `.feature` files, `coverage-matrix.md` and `synthesis.md` are already the deliverable. Run this
step only when the user asks for another format: ask which one and where (default
`.qaia/testbooks/<US-ID>/export/`). An export is a projection: fix a discrepancy in the source files,
then export again. If book and matrix disagree, stop and say so.

## Plain-language rendering — `testbook.<lang>.md`

For a reader who does not read Gherkin. Rigid on purpose, so that
[`check_nl_projection.py`](https://github.com/QAIA-Project/QAIA/blob/main/eval/tools/check_nl_projection.py)
can compare it with its source.

```
---
language: en          <- closed list: fr | en
source: booking.feature
---

### QAIA-US-001-014 · A valid request creates the appointment

Requirement: AC2 · Priority: 1 (highest) · Level: API (service contract) · Technique: boundary values

**Preconditions**

1. an authenticated patient
2. slot "S1" opens at 09:00

**Action**

3. they POST /appointments with slotId "S1"

**Expected result**

4. the response status is 201
```

- `Given` → *Preconditions*, `When` → *Action*, `Then` → *Expected result*; `And`/`But` follow the
  previous keyword. `Background` steps open every block's preconditions.
- **Step text is copied verbatim**; only the keyword becomes a heading. Tags become words.
- An outline becomes one block per `Examples` row, ID suffixed `-eN`, values substituted.
- **Check it before handing it over**: every scenario there, same steps, same order, none added.

## Spreadsheet (XLSX)

*Scenarios* (ID, title, criterion, condition, technique, priority, negative, confidence,
preconditions, action, expected result, Gherkin; outlines exploded as above), *Coverage matrix*,
*Decisions & assumptions* (ID, type, statement, checkpoint). Without file tooling, give CSV blocks
and say so.

## Xray or TestRail CSV

One-way files, no API call, no credential. Follow `connectors/xray.md` or `connectors/testrail.md`,
do not improvise the columns, and repeat their caveats: neither was tested on a live instance.

Finish by saying what was produced and where, and that the `.feature` files remain the source of
truth. Never export secrets or environment details.

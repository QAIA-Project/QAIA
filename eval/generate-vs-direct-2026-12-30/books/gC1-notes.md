---
stepsCompleted: [00-ingest-capture, 01-review-extraction, 02-understanding-draft]
lastStep: 02-understanding
lastSaved: 2026-12-30
status: unconfirmed
---
# 02 — Understanding: US-005

**Knowledge base absent**: no project rule could answer any question. **Upstream extraction is `unconfirmed`.**

## Reformulation

Members collect points when an order is delivered, at a rate set by their tier, and spend them at checkout as a discount worth at most half of the eligible amount. Each earning is a separate lot with its own 12-month life; the oldest lots are spent first. Cancelling or returning an order must undo its effect on points without changing the life of the points given back. Points have a cash value (100 = €1), so the main risk is financial: points created, lost, revived or spent twice, with a history that does not explain the balance.

## Questions

> **If you own the product rather than the tests, read this. You do not need the rest of
> this page.**
>
> - **What you're being asked:** the specification does not say what should happen in the
>   cases below. You are being asked what the *correct behaviour* is — not how to test it.
> - **Why it matters:** every answer becomes a test that asserts that behaviour. Answer, and
>   the test checks what you decided. Don't answer, and we write a test asserting our best
>   guess — which will then pass, look green, and prove nothing about your actual rule.
> - **If you don't answer:** for low-risk points we apply a stated default and mark it as an
>   assumption. For anything touching money, safety, health data, minors or legal evidence we
>   apply **no** default: those stay open, and every test that depends on them is flagged as
>   resting on an unconfirmed guess. That flag follows the story to the release decision.
>
> "I don't know" is a useful answer, and it does one of two things depending on the subject:
>   on a low-risk point it becomes a flagged assumption; on anything touching money, safety,
>   health data, minors or legal evidence it leaves the question **open** and the scenario
>   marked, because no default is safe there. Either way it beats inventing a certainty.
>   The unusable answer is silence.

No human answered. For `open` rows the last column is the guess a `@low-confidence` scenario asserts, not a decision.

### First pass — highest impact

| ID | AC | Question | Why it matters | Status | Proposed default |
|---|---|---|---|---|---|
| Q1 | AC1, AC2 | Is rounding down applied once after the multiplier, or before it? | €33.90 at silver gives 50 or 49 points. | open | Once, after: floor(eligible amount × multiplier) |
| Q2 | AC1, AC4 | Does the part of an order paid with points still earn points? | €100 with €20 redeemed earns 100 or 80. | open | Yes: AC1 excludes only shipping and taxes |
| Q3 | AC2 | Which amounts count as "spent": eligible or total, delivered or placed, net of returns or not? | Decides who gets ×1.5 or ×2. | open | Eligible amount of delivered orders, returned orders excluded |
| Q4 | AC2 | Is "12 months" a rolling window or a calendar/membership year? | Decides when a member is upgraded or downgraded. | open | Rolling, the 12 months up to the moment the tier is read |
| Q5 | AC2, AC6, AC7 | Which tier applies: at order placement or at delivery? Does the order that crosses a threshold earn at the new rate? | A tier can change between the two dates. | open | Tier held at delivery, before this order's own amount is counted |
| Q6 | AC4, AC6 | An order is returned after its points were already spent. What happens to the balance? | Negative balance, zero floor or a charge are three different products. | open | Full reversal, balance may go negative |
| Q7 | AC4 | A member asks for more points than the cap or the balance allows. Refused, or reduced to the maximum? | It is the main refusal path of the story. | open | Refused, no points consumed, order total unchanged |
| Q8 | AC4 | Can any number of points be redeemed (150 = €1.50), or only blocks of 100? How is a cap that falls on a half cent rounded? | Changes the valid inputs and the largest discount. | open | Any whole number, 1 point = €0.01; cap rounded down to the cent |
| Q9 | AC3 | At what exact instant do points expire, on which clock, and what about 29 February? | Points usable or lost at checkout on the last day. | open | Same time of day 12 calendar months later, server clock in UTC, unusable from that instant; 29 Feb → 28 Feb |
| Q10 | AC3, AC5, AC8 | Points are returned after a cancellation but their original expiry has already passed. Lost, or given a grace period? | AC5 taken literally returns points nobody can use. | open | Returned, then expired at once, both recorded |

### Second pass

| ID | AC | Question | Why it matters | Status | Proposed default |
|---|---|---|---|---|---|
| Q11 | AC5, AC6 | AC5 covers cancelled orders only. Are redeemed points also given back when a delivered order is returned? | The member loses the points or not. | open | Yes, same as a cancellation |
| Q12 | AC1, AC4 | Can a shopper who is not a member (or not signed in) earn or redeem? | Access boundary never stated. | open | No: no redemption, no points earned |
| Q13 | AC4 | Two checkouts redeem the same points at the same time. | Points spent twice are money lost. | assumption | Only one succeeds, points are never spent twice |
| Q14 | AC4 | Two earnings have the same date. Which is consumed first? | Same expiry, so only the trace differs. | assumption | Either order; the total consumed is what counts |
| Q15 | AC8 | Which fields and which timestamp format does a record carry? One record per event, or one per lot consumed? | A made-up format would be a false oracle. | assumption | One record per event with type, points, timestamp, resulting balance; no format asserted |
| Q16 | AC6, AC8 | Is removing points only shown provisionally a "reversal" that must be recorded? | AC6 calls it a reversal, but the balance never moved. | assumption | Yes, recorded with an unchanged balance |
| Q17 | AC1, AC8 | An order earns 0 points (eligible amount under €1). Is a record written? | "Every earning" may or may not include zero. | assumption | No record |
| Q18 | AC5, AC6 | The same delivery or cancellation is notified twice. | Points could be credited twice. | assumption | The second notification changes nothing |
| Q19 | AC4 | Points are applied at checkout but the order is never placed. | Points could vanish without a purchase. | assumption | Points are consumed only when the order is placed |
| Q20 | AC1, AC6 | Only part of an order is returned. How many points are reversed? | Partial returns are common; the story only knows whole orders. | open | Points recalculated on the amount kept, the difference reversed |

### Raised while designing (step 4)

| ID | AC | Question | Why it matters | Status | Proposed default |
|---|---|---|---|---|---|
| Q21 | AC3, AC4 | Points applied at checkout expire before the order is placed. Still accepted? | The discount was shown to the member. | open | Checked again at placement: expired points are refused |
| Q22 | AC2, AC7 | On an upgrade, are points already earned recalculated at the higher multiplier? | AC7 only describes the downgrade. | open | No, only future earnings use the new tier |
| Q23 | AC8 | Who may read a member's points history? | Access boundary never stated. | open | The member only; another member is refused |

**Counts:** 23 questions: 0 answered, 16 open, 7 assumption. No question is `[out-of-slice]`, but the order lifecycle itself is: which transitions are legal (e.g. cancelling a delivered order) belongs to an order-management story not named by the source.

### Read literally from the source (no question)

- Thresholds are inclusive: "from €500", "from €2000" (AC2).
- The cap is inclusive: exactly 50 % is allowed ("capped at", AC4).
- Points of an undelivered order are not earned, so not redeemable (AC6).
- The 12 months of a lot start at delivery, because that is when points are earned (AC3 + AC6).

## Category sweep (step 2)

| Category | Result |
|---|---|
| Undefined terms and units | Q3, Q12 |
| Durations and clocks | Q4, Q9 (on AC3, which computes the date), Q5 |
| Contradictions | Q10, Q16. No knowledge base to contradict |
| Missing behaviour: error paths | Q6, Q7 |
| Missing behaviour: empty states | Q17; zero balance falls under Q7 |
| Missing behaviour: concurrency | Q13, Q18 |
| Missing behaviour: permissions | Q12, Q23 |
| Data rules: formats | Q15 |
| Data rules: rounding | Q1, Q8 |
| Data rules: limits | Q7, Q8 |
| Data rules: uniqueness | Q14, Q18 |

## Adversarial pass (by AC type)

| AC | Type | Findings |
|---|---|---|
| AC1 | Thresholds / quantities | Rounding order Q1; base of the calculation Q2; zero result Q17; currency other than € not mentioned, not tested |
| AC2 | Thresholds / quantities | Bounds inclusive (literal); basis Q3; reference clock Q4; crossing order Q5 |
| AC3 | Thresholds, lifecycle | Exact bound and clock Q9; `expired` is terminal, except the return case Q10 |
| AC4 | Thresholds, sorting | Over-limit Q7; unit Q8; tie-break on equal dates Q14; concurrency Q13; abandoned checkout Q19 |
| AC5 | Lifecycle | Re-entrance: returned points can be spent and returned again, the original expiry always comes from the first earning, not from the last return (literal: "original"); repeated notification Q18; return instead of cancellation Q11 |
| AC6 | Lifecycle | Reversal after spending Q6; partial return Q20; provisional points Q16; repeated notification Q18 |
| AC7 | Lifecycle | Tier change between placement and delivery Q5 |
| AC8 | Data rule | Fields and format Q15; Q16; Q17 |
| AC1, AC4, AC8 | Permissions | Access boundary Q12, Q23. No tokens in this story |
| — | Pagination | Not applicable: no list display is specified |

## Cross-AC interaction pass

| Pair | Interaction | Result |
|---|---|---|
| AC1 × AC2 | Fractional result of the multiplier | open, Q1 |
| AC1 × AC4 | Earning on a discounted order | open, Q2 |
| AC2 × AC6 | A return takes spend back under a threshold | open, Q3 |
| AC2 × AC7 | Tier change between placement and delivery; upgrade with points already held | open, Q5, Q22 |
| AC3 × AC4 | Oldest lot expired at checkout: skipped, not consumed | covered (literal); exact instant open, Q9; expiry during checkout open, Q21 |
| AC3 × AC5 | Original expiry already passed | open, Q10 |
| AC3 × AC7 | Downgrade does not alter the expiry of existing lots | covered (literal) |
| AC4 × AC5 | Redemption across several lots, then cancelled: each lot recovers its own expiry | covered (literal) |
| AC4 × AC6 | Returned order whose points were spent | open, Q6 |
| AC5 × AC6 | A cancelled order both gives back redeemed points and earns none | covered (literal); return case open, Q11 |
| AC6 × AC8 | Provisional reversal recorded or not | assumption, Q16 |
| AC3/AC4/AC5 × AC8 | Each event recorded with resulting balance | covered (literal) |

## Triple-AC contradiction pass

The pattern "protected state × scoping × anti-disclosure" is not applicable: the story has no restricted data, no scoping and no disclosure rule. Triples sharing the points entity were still enumerated:

- **AC3 × AC5 × AC8** — points returned after their original expiry: give back (AC5), expired (AC3), each recorded with a balance (AC8). Undecided: Q10.
- **AC4 × AC6 × AC8** — points earned, spent, then reversed by a return: the resulting balance to record may be negative. Undecided: Q6.
- **AC2 × AC6 × AC7** — an order returned after delivery drops the member's spend below a threshold: orders delivered in between keep their multiplier (AC7), the returned order loses its points (AC6). Consistent once Q3 is answered.

## Knowledge capture

No answer was given, so no rule is offered for `knowledge/`. Q1, Q3, Q4, Q5, Q8 and Q9 would be reusable once answered.


---

---
stepsCompleted: [00-ingest-capture, 01-review-extraction, 02-understanding-draft, 03-design-draft, 04-priorities-draft, 05-testbook-draft]
lastStep: 05-testbook
lastSaved: 2026-12-30
status: pending-validation
---
# Synthesis — US-005 Loyalty points earning & redemption

**Date:** 2026-12-30. **Status:** for review. No human validated any step of this run.

| Measure | Value |
|---|---|
| Scenarios | 61 (8 outlines), 77 executable cases |
| Cases by priority | P1 60, P2 16, P3 0, plus 1 journey |
| Cases by level | e2e 76, api 1 |
| ACs covered | 8 / 8 |
| Conditions covered | 65 / 69; 4 P3 deferred |
| Refusal paths covered | 12 / 12 |
| Negative ratio (signal only) | 16 / 76 cases = 21%, journey excluded |
| Low-confidence scenarios | 33 (38 cases) |
| Unanswered questions | 16 open, 7 assumptions |

**Why the ratio is low:** most ACs are calculations or balance movements with no refusal. Refusals sit in AC4, plus AC1 (non-member), AC3 (expired points), AC6 (undelivered points) and AC8 (someone else's history).

**Knowledge base absent:** vocabulary was unified within this book only, against no glossary.

**Boundary values** are reported by technique below, not in the ratio.

## Review order

1. Low-confidence scenarios, P1 first:

| Scenario | Title | Priority | Question |
|---|---|---|---|
| BOOK-US-005-003 | The part of an order paid with points still earns points | P1 | Q2 |
| BOOK-US-005-009 | Returning an order whose points were spent makes the balance negative | P1 | Q6 |
| BOOK-US-005-010 | A partly returned order keeps points for the amount kept | P1 | Q20 |
| BOOK-US-005-011 | A delivery notified twice earns points once | P1 | Q18 |
| BOOK-US-005-014 | The 12 months are counted back from the day the tier is determined | P1 | Q4 |
| BOOK-US-005-015 | An order not delivered yet does not count towards the tier | P1 | Q3 |
| BOOK-US-005-016 | A returned order does not count towards the tier | P1 | Q3 |
| BOOK-US-005-019 | Points are rounded down once, after the multiplier | P1 | Q1 |
| BOOK-US-005-020 | The order that crosses a threshold earns at the previous tier | P1 | Q5 |
| BOOK-US-005-021 | An upgrade does not recalculate points already earned | P1 | Q22 |
| BOOK-US-005-024 | An order placed before a downgrade earns at the tier held on delivery | P1 | Q5 |
| BOOK-US-005-027 | Points expire at the same time of day, 12 months later | P1 | Q9 |
| BOOK-US-005-033 | A request above the cap is refused | P1 | Q7 |
| BOOK-US-005-034 | A request above the cap sent directly to the server is refused | P1 | Q7 |
| BOOK-US-005-039 | Points can be redeemed in quantities other than hundreds | P1 | Q8 |
| BOOK-US-005-040 | An invalid quantity of points is refused | P1 | Q8 |
| BOOK-US-005-041 | A request above the points balance is refused | P1 | Q7 |
| BOOK-US-005-043 | A shopper who is not a member cannot redeem points | P1 | Q12 |
| BOOK-US-005-046 | The same points cannot be redeemed in two checkouts at once | P1 | Q13 |
| BOOK-US-005-047 | Placing the order twice in a row uses the points once | P1 | Q13 |
| BOOK-US-005-049 | Points that expire during checkout are refused when the order is placed | P1 | Q21 |
| BOOK-US-005-054 | Points given back after their original expiry are expired at once | P1 | Q10 |
| BOOK-US-005-055 | A cancellation notified twice gives points back once | P1 | Q18 |
| BOOK-US-005-056 | Returning a delivered order gives redeemed points back | P1 | Q11 |
| BOOK-US-005-061 | A member cannot read another member's points history | P1 | Q23 |
| BOOK-US-005-004 | An order from a shopper who is not a member is denied points | P2 | Q12 |
| BOOK-US-005-017 | Shipping and taxes do not count towards the tier | P2 | Q3 |
| BOOK-US-005-029 | Points earned on 29 February expire on 28 February | P2 | Q9 |
| BOOK-US-005-037 | A cap that falls on a half cent is rounded down | P2 | Q8 |
| BOOK-US-005-038 | One point above a cap rounded down is refused | P2 | Q8 |
| BOOK-US-005-048 | Leaving the checkout does not use the points | P2 | Q19 |
| BOOK-US-005-059 | A redemption using two earnings creates one record | P2 | Q15 |
| BOOK-US-005-060 | Removing provisional points is recorded without changing the balance | P2 | Q16 |

2. Then the other scenarios:

| Priority | Scenarios |
|---|---|
| P1 | 002, 005, 006, 008, 012, 018, 022, 025, 026, 028, 030, 032, 035, 036, 042, 044, 045, 050, 051, 052, 057, 058 |
| P2 | 001, 007, 013, 023, 031, 053 |

## Questions to answer

Each scenario above asserts the proposed default. `open` means no default is safe; `assumption` means low risk.

| ID | AC | Question | Status | Default asserted | Scenarios |
|---|---|---|---|---|---|
| Q1 | AC1, AC2 | Is rounding down applied once after the multiplier, or before it? | open | Once, after: floor(eligible amount × multiplier) | 019 |
| Q2 | AC1, AC4 | Does the part of an order paid with points still earn points? | open | Yes: AC1 excludes only shipping and taxes | 003 |
| Q3 | AC2 | Which amounts count as "spent": eligible or total, delivered or placed, net of returns or not? | open | Eligible amount of delivered orders, returned orders excluded | 015, 016, 017 |
| Q4 | AC2 | Is "12 months" a rolling window or a calendar/membership year? | open | Rolling, the 12 months up to the moment the tier is read | 014 |
| Q5 | AC2, AC6, AC7 | Which tier applies: at order placement or at delivery? Does the order that crosses a threshold earn at the new rate? | open | Tier held at delivery, before this order's own amount is counted | 020, 024 |
| Q6 | AC4, AC6 | An order is returned after its points were already spent. What happens to the balance? | open | Full reversal, balance may go negative | 009 |
| Q7 | AC4 | A member asks for more points than the cap or the balance allows. Refused, or reduced to the maximum? | open | Refused, no points consumed, order total unchanged | 033, 034, 041 |
| Q8 | AC4 | Can any number of points be redeemed (150 = €1.50), or only blocks of 100? How is a cap that falls on a half cent rounded? | open | Any whole number, 1 point = €0.01; cap rounded down to the cent | 037, 038, 039, 040 |
| Q9 | AC3 | At what exact instant do points expire, on which clock, and what about 29 February? | open | Same time of day 12 calendar months later, server clock in UTC, unusable from that instant; 29 Feb → 28 Feb | 027, 029 |
| Q10 | AC3, AC5, AC8 | Points are returned after a cancellation but their original expiry has already passed. Lost, or given a grace period? | open | Returned, then expired at once, both recorded | 054 |
| Q11 | AC5, AC6 | AC5 covers cancelled orders only. Are redeemed points also given back when a delivered order is returned? | open | Yes, same as a cancellation | 056 |
| Q12 | AC1, AC4 | Can a shopper who is not a member (or not signed in) earn or redeem? | open | No: no redemption, no points earned | 004, 043 |
| Q13 | AC4 | Two checkouts redeem the same points at the same time. | assumption | Only one succeeds, points are never spent twice | 046, 047 |
| Q14 | AC4 | Two earnings have the same date. Which is consumed first? | assumption | Either order; the total consumed is what counts | none (P3 deferred) |
| Q15 | AC8 | Which fields and which timestamp format does a record carry? One record per event, or one per lot consumed? | assumption | One record per event with type, points, timestamp, resulting balance; no format asserted | 059 |
| Q16 | AC6, AC8 | Is removing points only shown provisionally a "reversal" that must be recorded? | assumption | Yes, recorded with an unchanged balance | 060 |
| Q17 | AC1, AC8 | An order earns 0 points (eligible amount under €1). Is a record written? | assumption | No record | none (P3 deferred) |
| Q18 | AC5, AC6 | The same delivery or cancellation is notified twice. | assumption | The second notification changes nothing | 011, 055 |
| Q19 | AC4 | Points are applied at checkout but the order is never placed. | assumption | Points are consumed only when the order is placed | 048 |
| Q20 | AC1, AC6 | Only part of an order is returned. How many points are reversed? | open | Points recalculated on the amount kept, the difference reversed | 010 |
| Q21 | AC3, AC4 | Points applied at checkout expire before the order is placed. Still accepted? | open | Checked again at placement: expired points are refused | 049 |
| Q22 | AC2, AC7 | On an upgrade, are points already earned recalculated at the higher multiplier? | open | No, only future earnings use the new tier | 021 |
| Q23 | AC8 | Who may read a member's points history? | open | The member only; another member is refused | 061 |

**Outside this story:** which order transitions are legal (cancelling a delivered order, returning a cancelled one), how a refund works and how one becomes a member. The source names no sibling story holding these answers.

**Not described in the source, not tested:** points history screen, manual adjustments by support, promotional multipliers, currencies other than €, warning before expiry, immutability of records.

## By technique

| Technique | ACs | Scenarios | Cases | Why |
|---|---|---|---|---|
| Equivalence partitioning | AC1, AC2, AC3, AC4, AC8 | 18 | 23 | Amounts, tiers and members fall into classes treated alike |
| Boundary values | AC1, AC2, AC3, AC4, AC6 | 14 | 21 | Spend thresholds, 12-month life, 50 % cap and rounding are limits |
| State transitions | AC2, AC5, AC6, AC7 | 18 | 18 | Orders, tiers and points change state, and each change moves points |
| Decision table | AC8 | 3 | 7 | Each kind of event must create a record |
| Metamorphic relation | AC8 | 1 | 1 | The last recorded balance must equal the balance, whatever the events |
| Error guessing | AC4 | 6 | 6 | Interrupted, repeated and simultaneous checkouts |
| Scenario-based journey | AC1, AC4, AC6 | 1 | 1 | One journey crossing earning and redemption |

## Priorities

One rationale per condition is in `coverage-matrix.md`. **All 69 assignments need human arbitration**; 49 are P1, so the proposal separates little and your correction of the impact scores matters. The ones resting on an unanswered question are marked low confidence there.

**Deferred (P3, not requested):** AC1-C3 Smallest amount that earns: €1.00 earns 1; AC1-C4 €0.99 earns 0; AC4-C19 Two earnings with the same date; AC8-C5 Order earning 0 points: no record.

## Pending human decisions

| ID | What was not validated | Where |
|---|---|---|
| SIM-01 | US-ID not confirmed; US-005 taken from the source title | `00-source.md` |
| SIM-02 | Captured document and version not confirmed | `00-source.md` |
| SIM-03 | Extraction not confirmed | `01-extraction.md` |
| SIM-04 | Q1-Q23 not answered; proposed defaults used | `02-understanding.md` |
| SIM-05 | Technique map not approved | `03-design.md` |
| SIM-06 | ISO 8601 and ISO 4217 cases not accepted, so not added | `03-design.md` |
| SIM-07 | Priorities proposed, not arbitrated | `04-priorities.md` |
| SIM-08 | Reuse list not reviewed (no duplicates found) | `journey.md` |
| SIM-09 | Scope not confirmed: P1 and P2 generated, 4 P3 conditions deferred | `journey.md` |
| SIM-10 | Synthesis not reviewed | `journey.md` |
| SIM-11 | Export location and deliverables not chosen; the four defaults written | `journey.md` |
| Q1–Q23 | The questions above | `02-understanding.md` |

**One scenario cannot be automated as written:** BOOK-US-005-034 sends a request to the server, but no API contract was provided, so the operation and exact status are unknown.

**Standards:** ISO 8601 and ISO 4217 cases were proposed and not added. No expected result here comes from a standard.

Coverage detail: `coverage-matrix.md`. Priorities are unsuitable for a production Go/No-Go until reviewed.


---

---
stepsCompleted: [00-ingest-capture, 01-review-extraction, 02-understanding-draft, 03-design-draft, 04-priorities-draft, 05-testbook-draft]
lastStep: 05-testbook
lastSaved: 2026-12-30
status: pending-validation
---
# Coverage matrix — US-005

69 conditions: 65 covered, 4 deferred (P3). Priorities are **proposed but not arbitrated**. Knowledge base absent.

**Duplicate scan:** `.qaia/testbooks/` held no `.feature` file before this run and no other test directory was designated, so no duplicates were found.

| AC | Condition | Behaviour | Scenario | Priority | Rationale | Level | Refusal | Confidence | Status | Reuse notes |
|---|---|---|---|---|---|---|---|---|---|---|
| AC1 | AC1-C1 | Whole amount: €100.00 earns 100 | BOOK-US-005-001 | P2 | Base earning rate; simple, but wrong for every order if broken | e2e |  | normal | covered | no duplicates found |
| AC1 | AC1-C2 | Just under a whole euro: €99.99 earns 99 | BOOK-US-005-001 | P2 | Rounding the wrong way gives away a point on most orders | e2e |  | normal | covered | no duplicates found |
| AC1 | AC1-C3 | Smallest amount that earns: €1.00 earns 1 | — | P3 | Smallest earning, one point at stake | e2e |  | normal | deferred, P3, not requested | no duplicates found |
| AC1 | AC1-C4 | €0.99 earns 0 | — | P3 | One point at stake | e2e |  | normal | deferred, P3, not requested | no duplicates found |
| AC1 | AC1-C5 | Shipping and taxes earn nothing | BOOK-US-005-002 | P1 | Wrong base overpays points on every order | e2e |  | normal | covered | no duplicates found |
| AC1 | AC1-C6 | Order partly paid with points earns on the full eligible amount | BOOK-US-005-003 | P1 | Money rule not decided, affects every order using points | e2e |  | low — Q2 (open) | covered | no duplicates found |
| AC1 | AC1-C7 | Order of a non-member earns nothing | BOOK-US-005-004 | P2 | Points given to someone with no account; boundary not stated | e2e | yes | low — Q12 (open) | covered | no duplicates found |
| AC2 | AC2-C1 | Tier at €499.99, €500.00, €1999.99, €2000.00 | BOOK-US-005-012 | P1 | Wrong tier multiplies every later earning | e2e |  | normal | covered | no duplicates found |
| AC2 | AC2-C2 | Multiplier per tier on €100.00: 100, 150, 200 | BOOK-US-005-018 | P1 | Doubles or halves the points of the best customers | e2e |  | normal | covered | no duplicates found |
| AC2 | AC2-C3 | Fractional result: €33.90 at silver earns 50, not 49 | BOOK-US-005-019 | P1 | Rounding order not decided; one point per order | e2e |  | low — Q1 (open) | covered | no duplicates found |
| AC2 | AC2-C4 | Spend older than 12 months does not count | BOOK-US-005-013 | P2 | Old spend kept means a tier never lost | e2e |  | normal | covered | no duplicates found |
| AC2 | AC2-C5 | Window is rolling: spend straddling two calendar years adds up | BOOK-US-005-014 | P1 | Window type not decided, date logic is error-prone | e2e |  | low — Q4 (open) | covered | no duplicates found |
| AC2 | AC2-C6 | Order not delivered yet does not count as spent | BOOK-US-005-015 | P1 | Basis of "spent" not decided | e2e |  | low — Q3 (open) | covered | no duplicates found |
| AC2 | AC2-C7 | Returned order does not count as spent | BOOK-US-005-016 | P1 | Buy-and-return would grant a tier for free | e2e |  | low — Q3 (open) | covered | no duplicates found |
| AC2 | AC2-C8 | Shipping and taxes do not count as spent | BOOK-US-005-017 | P2 | Shifts members near a threshold only | e2e |  | low — Q3 (open) | covered | no duplicates found |
| AC2 | AC2-C9 | Order crossing the threshold earns at the previous tier | BOOK-US-005-020 | P1 | Rule not decided, happens at every upgrade | e2e |  | low — Q5 (open) | covered | no duplicates found |
| AC2 | AC2-C10 | Upgrade does not recalculate points already earned | BOOK-US-005-021 | P1 | Would create points in bulk at each upgrade | e2e |  | low — Q22 (open) | covered | no duplicates found |
| AC3 | AC3-C1 | Points usable the day before 12 months | BOOK-US-005-025 | P1 | Member loses money early | e2e |  | normal | covered | no duplicates found |
| AC3 | AC3-C2 | Points refused the day after 12 months | BOOK-US-005-026 | P1 | Expired points paid out as money | e2e | yes | normal | covered | no duplicates found |
| AC3 | AC3-C3 | One second before the expiry instant: still available | BOOK-US-005-027 | P1 | Clock not decided; a few hours at stake | e2e |  | low — Q9 (open) | covered | no duplicates found |
| AC3 | AC3-C4 | At the expiry instant: expired | BOOK-US-005-027 | P1 | Clock not decided; a few hours at stake | e2e |  | low — Q9 (open) | covered | no duplicates found |
| AC3 | AC3-C5 | Only the older of two earnings expires | BOOK-US-005-028 | P1 | Account-wide expiry would wipe valid points | e2e |  | normal | covered | no duplicates found |
| AC3 | AC3-C6 | Points earned on 29 February | BOOK-US-005-029 | P2 | One day every four years, rule not decided | e2e |  | low — Q9 (open) | covered | no duplicates found |
| AC4 | AC4-C1 | 500 points give €5.00 | BOOK-US-005-030 | P1 | Conversion rate of points into money | e2e |  | normal | covered | no duplicates found |
| AC4 | AC4-C2 | Just under and exactly at the cap: 1900 and 2000 points on €40.00 accepted (multiples of 100, valid whatever Q8 says) | BOOK-US-005-031 | P2 | Legitimate discount refused at the limit | e2e |  | normal | covered | no duplicates found |
| AC4 | AC4-C3 | Above the cap: the discount never exceeds 50 %, whether the request is refused or reduced | BOOK-US-005-032 | P1 | Discount above half the order is a direct loss | e2e |  | normal | covered | no duplicates found |
| AC4 | AC4-C4 | Above the cap: request refused, not reduced | BOOK-US-005-033 | P1 | Refuse or reduce is not decided; loss itself covered by AC4-C3 | e2e | yes | low — Q7 (open) | covered | no duplicates found |
| AC4 | AC4-C5 | More points than the balance, including a balance of 0 | BOOK-US-005-041 | P1 | Spending points one does not have is a direct loss | e2e | yes | low — Q7 (open) | covered | no duplicates found |
| AC4 | AC4-C6 | Cap ignores shipping and taxes | BOOK-US-005-035 | P1 | Wrong base raises the cap on every order | e2e |  | normal | covered | no duplicates found |
| AC4 | AC4-C7 | Oldest points consumed first, across two earnings | BOOK-US-005-044 | P1 | Wrong order makes members lose points to expiry | e2e |  | normal | covered | no duplicates found |
| AC4 | AC4-C8 | Expired earning skipped, next oldest consumed | BOOK-US-005-045 | P1 | Mixing expiry and consumption is error-prone | e2e |  | normal | covered | no duplicates found |
| AC4 | AC4-C9 | 150 points give €1.50 | BOOK-US-005-039 | P1 | Block or free quantity is not decided | e2e |  | low — Q8 (open) | covered | no duplicates found |
| AC4 | AC4-C10 | Cap on a half cent: 1666 points accepted on €33.33 | BOOK-US-005-037 | P2 | One cent at stake, rounding not decided | e2e |  | low — Q8 (open) | covered | no duplicates found |
| AC4 | AC4-C11 | Cap on a half cent: 1667 points refused on €33.33 | BOOK-US-005-038 | P2 | One cent at stake, rounding not decided | e2e | yes | low — Q8 (open) | covered | no duplicates found |
| AC4 | AC4-C12 | Zero, negative, fractional or non-numeric quantity refused | BOOK-US-005-040 | P1 | A negative quantity could create points | e2e | yes | low — Q8 (open) | covered | no duplicates found |
| AC4 | AC4-C13 | Basket reduced after points were applied: the cap follows | BOOK-US-005-036 | P1 | Easy way past the cap, often forgotten | e2e |  | normal | covered | no duplicates found |
| AC4 | AC4-C14 | Same points redeemed in two simultaneous checkouts | BOOK-US-005-046 | P1 | Concurrent spending pays the same points twice | e2e | yes | low — Q13 (assumption) | covered | no duplicates found |
| AC4 | AC4-C15 | Place order pressed twice: points consumed once | BOOK-US-005-047 | P1 | Double press is common, points lost twice | e2e |  | low — Q13 (assumption) | covered | no duplicates found |
| AC4 | AC4-C16 | Checkout abandoned: balance unchanged | BOOK-US-005-048 | P2 | Points lost without a purchase | e2e |  | low — Q19 (assumption) | covered | no duplicates found |
| AC4 | AC4-C17 | Non-member cannot redeem | BOOK-US-005-043 | P1 | Discount given outside the programme; boundary not stated | e2e | yes | low — Q12 (open) | covered | no duplicates found |
| AC4 | AC4-C18 | Redemption above the cap sent directly to the server | BOOK-US-005-034 | P1 | Bypassing the page is a direct loss | api | yes | low — Q7 (open) | covered | no duplicates found |
| AC4 | AC4-C19 | Two earnings with the same date | — | P3 | Same expiry, no visible loss for the member | e2e |  | low — Q14 (assumption) | deferred, P3, not requested | no duplicates found |
| AC4 | AC4-C20 | Points expire between checkout and placement | BOOK-US-005-049 | P1 | Timing case, rule not decided | e2e | yes | low — Q21 (open) | covered | no duplicates found |
| AC4 | AC4-C21 | Journey: earn on a delivered order, redeem on the next | BOOK-US-005-050 | P1 | Main value of the feature | e2e |  | normal | covered | no duplicates found |
| AC5 | AC5-C1 | Cancelled order: redeemed points back with original expiry | BOOK-US-005-051 | P1 | New date would extend points; no return would lose them | e2e |  | normal | covered | no duplicates found |
| AC5 | AC5-C2 | Points taken from two earnings each recover their own expiry | BOOK-US-005-052 | P1 | Each part must recover its own date, complex | e2e |  | normal | covered | no duplicates found |
| AC5 | AC5-C3 | Points redeemed and returned twice keep the first expiry | BOOK-US-005-053 | P2 | Repeated cancel could extend points for ever | e2e |  | normal | covered | no duplicates found |
| AC5 | AC5-C4 | Points returned after their original expiry | BOOK-US-005-054 | P1 | Rule not decided: member loses points or keeps expired ones | e2e |  | low — Q10 (open) | covered | no duplicates found |
| AC5 | AC5-C5 | Cancellation notified twice | BOOK-US-005-055 | P1 | Points credited twice | e2e |  | low — Q18 (assumption) | covered | no duplicates found |
| AC5 | AC5-C6 | Returned (not cancelled) order: redeemed points given back | BOOK-US-005-056 | P1 | Story is silent on returns, money at stake | e2e |  | low — Q11 (open) | covered | no duplicates found |
| AC6 | AC6-C1 | Order delivered: points earned | BOOK-US-005-001 | P2 | Core rule, simple | e2e |  | normal | covered | no duplicates found |
| AC6 | AC6-C2 | Order not delivered: nothing earned | BOOK-US-005-005 | P1 | Early earning allows spending before delivery | e2e |  | normal | covered | no duplicates found |
| AC6 | AC6-C3 | Order cancelled before delivery: nothing earned | BOOK-US-005-006 | P1 | Cancelled orders would create points | e2e |  | normal | covered | no duplicates found |
| AC6 | AC6-C4 | Order returned after delivery: its points reversed | BOOK-US-005-008 | P1 | Buy-and-return would create points | e2e |  | normal | covered | no duplicates found |
| AC6 | AC6-C5 | Points of an undelivered order cannot be redeemed | BOOK-US-005-042 | P1 | Unearned points paid out as money | e2e | yes | normal | covered | no duplicates found |
| AC6 | AC6-C6 | Order returned after its points were spent | BOOK-US-005-009 | P1 | Known fraud path, rule not decided | e2e |  | low — Q6 (open) | covered | no duplicates found |
| AC6 | AC6-C7 | Order partly returned | BOOK-US-005-010 | P1 | Frequent case, story is silent | e2e |  | low — Q20 (open) | covered | no duplicates found |
| AC6 | AC6-C8 | Delivery notified twice | BOOK-US-005-011 | P1 | Points credited twice | e2e |  | low — Q18 (assumption) | covered | no duplicates found |
| AC6 | AC6-C9 | Order cancelled: provisional points no longer shown | BOOK-US-005-007 | P2 | Member counts on points that will never come | e2e |  | normal | covered | no duplicates found |
| AC7 | AC7-C1 | Downgrade keeps points already earned | BOOK-US-005-022 | P1 | Member loses points already earned | e2e |  | normal | covered | no duplicates found |
| AC7 | AC7-C2 | Next order after a downgrade uses the new multiplier | BOOK-US-005-023 | P2 | Old multiplier kept after a downgrade | e2e |  | normal | covered | no duplicates found |
| AC7 | AC7-C3 | Order placed before a downgrade, delivered after | BOOK-US-005-024 | P1 | Reference date not decided | e2e |  | low — Q5 (open) | covered | no duplicates found |
| AC8 | AC8-C1 | Each kind of event recorded with timestamp and balance: earning, redemption, expiry, reversal | BOOK-US-005-057 | P1 | Without a record no balance can be explained | e2e |  | normal | covered | no duplicates found |
| AC8 | AC8-C2 | Points given back by a cancellation are recorded | BOOK-US-005-057 | P1 | Points reappear without explanation | e2e |  | normal | covered | no duplicates found |
| AC8 | AC8-C3 | Last recorded balance equals the member's balance after a series of events | BOOK-US-005-058 | P1 | Balance not explained by the history | e2e |  | normal | covered | no duplicates found |
| AC8 | AC8-C4 | Removal of provisional points recorded, balance unchanged | BOOK-US-005-060 | P2 | No effect on the balance, wording ambiguous | e2e |  | low — Q16 (assumption) | covered | no duplicates found |
| AC8 | AC8-C5 | Order earning 0 points: no record | — | P3 | No effect on the balance | e2e |  | low — Q17 (assumption) | deferred, P3, not requested | no duplicates found |
| AC8 | AC8-C6 | Another member cannot read the history | BOOK-US-005-061 | P1 | Purchase data of another person exposed; boundary not stated | e2e | yes | low — Q23 (open) | covered | no duplicates found |
| AC8 | AC8-C7 | One record per redemption, even when it uses two earnings | BOOK-US-005-059 | P2 | Duplicate or split records make the history hard to reconcile | e2e |  | low — Q15 (assumption) | covered | no duplicates found |

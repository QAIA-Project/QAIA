---
us: US-005
stepsCompleted: []
lastStep: 03-understand
lastSaved: 2026-12-30T02:59:54+00:00
status: unconfirmed
---
# Understanding: US-005

Knowledge base absent. Loyalty points are worth euros here, so silent points about rates, caps,
rounding and deadlines are treated as money: `[open]`.

## Reformulation

A member earns points on the goods value of each delivered order, faster at a higher tier. The
points live 12 months each and pay for up to half the goods value of a later order. Cancelling an
order gives back the points spent on it; an order cancelled or returned earns nothing. A ledger
keeps every movement. Main risk: a wrong balance, that is, money given away or taken from a member
with no way to explain it.

## Questions

All unanswered: no human was available. The defaults are applied, not accepted.

| ID | AC | Question | Why it matters | Proposed default | Status |
|---|---|---|---|---|---|
| Q1 | AC1, AC4 | Are points earned on the eligible amount before or after deducting the redeemed points? | Paying with points may or may not earn points | Before: only shipping and taxes are excluded | [open] |
| Q2 | AC1, AC2 | Is the rounding down applied before the tier multiplier, or once after it? | €33.70 at silver gives 49 or 50 | Multiply, then round down once | [open] |
| Q3 | AC6, AC4 | When a delivered order is returned and its points are already spent, what happens? | Free points, or a member in debt | Full reversal; the balance may go negative | [open] |
| Q4 | AC5, AC6 | Does a *returned* order also give back the points redeemed on it? AC5 only names cancellation | A returning customer loses that value | No: cancellation only | [open] |
| Q5 | AC5, AC3 | What if the original expiry date has already passed when the points are returned? | Points returned but unusable, or revived | Returned, then expired at once; never usable | [open] |
| Q6 | AC2 | "Spent" is computed on which amount, and which orders? | Decides who gets ×1.5 or ×2 | Eligible amount of delivered, not returned orders | [open] |
| Q7 | AC2, AC7 | "In 12 months": rolling window or calendar year, and evaluated when? | Decides when a member is downgraded | Rolling 12 months, evaluated at each delivery; an order stops counting on its anniversary date | [open] |
| Q8 | AC2, AC6 | Which tier applies to an order: at placement or at delivery, and does the order that crosses the threshold benefit from it? | Up to twice the points on one order | Tier held at delivery, before counting this order | [open] |
| Q9 | AC3 | At which instant do points expire, in which time zone? | One day of validity, disputed at checkout | At 00:00 shop time on the 12-month anniversary date of delivery | [open] |
| Q10 | AC4 | Can any number of points be redeemed, or only multiples of 100? Is there a minimum? | 150 points are worth €1.50, €1 or a refusal | Any whole number from 1; 1 point = €0.01 | [open] |
| Q11 | AC4 | Above the 50 % cap, is the request refused or reduced to the cap? | The shopper pays a different amount | Refused; no point consumed | [open] |
| Q12 | AC4 | How is a cap that falls on half a cent rounded? | €20.01 gives €10.00 or €10.01 | Down to the cent | [open] |
| Q13 | AC1, AC6 | What does a *partially* returned order earn? | Very common case, not covered | Points recomputed on the items kept | [open] |
| Q14 | AC4, AC8 | Who may redeem points and read the history: is sign-in required, are guests excluded? | Someone else could spend or read them | The signed-in member only, on their own account | [open] |
| Q15 | AC3 | Points earned on 29 February: which expiry date? | The anniversary date does not exist | 28 February of the next year | [open] |
| Q16 | AC4, AC5 | Are returned points "oldest" by original earning date or by return date? | Changes which points expire first | Original earning date, since the original expiry is kept | [assumption] |
| Q17 | AC4 | Redeeming more than the balance, or the same points in two checkouts at once? | Points spent twice | Refused; points are spent once | [assumption] |
| Q18 | AC5, AC6 | The same "delivered" or "cancelled" event arrives twice: counted once? | Double credit | Counted once | [assumption] |
| Q19 | AC6 | Are "provisionally shown" points usable, and part of the balance? | Spending points not yet earned | Displayed apart; not in the balance, not redeemable | [assumption] |
| Q20 | AC6, AC8 | Is reversing *provisional* points recorded in the history? | "Every reversal" may include it | Yes, with an unchanged balance | [assumption] |
| Q21 | AC1, AC8 | Does an order worth 0 points create a history entry? | Noise, or a missing trace | No entry: nothing was earned | [assumption] |
| Q22 | AC4 | Are points deducted when applied at checkout, or when the order is placed? | An abandoned checkout could cost points | When the order is placed | [assumption] |
| Q23 | AC1, AC4 | Does a promotion code reduce the eligible amount? | Base of both earning and cap | Yes, the discounted goods value | [out-of-slice] promotions / checkout pricing story (not named in the source) |
| Q24 | AC5, AC6 | Can an order still be cancelled after delivery? | Would combine AC5 and an earned credit | No: after delivery, only a return | [out-of-slice] order lifecycle story (not named in the source) |

A second pass can be offered: account closure, manual adjustments, notice before expiry.

## Category walk

- Undefined terms, units, thresholds: Q6, Q10, Q19. "From €500" and "from €2000" are inclusive: answered by AC2.
- Durations and clocks: Q7, Q9, Q15. The 12 months start at delivery: answered by AC6 ("only earned once delivered").
- Amounts, percentages, caps and their base: Q1, Q2, Q6, Q12, Q13, Q23.
- Contradictions: Q4 (AC5 names cancellation only, AC6 treats cancelled and returned alike).
- Missing behaviour: Q3, Q11, Q14, Q17, Q18, Q22.
- Data rules: Q2, Q10, Q12, Q21.

## Passes

- By criterion type. State machine: Q3, Q18, Q24. Permissions: Q14. Sorting: Q16; nothing on
  pagination: the source describes no list screen. Thresholds: Q2, Q9, Q10, Q12.
- By pair. AC1×AC2: Q2. AC1×AC4: Q1. AC2×AC6: Q6, Q8. AC2×AC7: Q7. AC3×AC4: Q9. AC3×AC5: Q5.
  AC4×AC5: Q16. AC4×AC6: Q3, Q19. AC5×AC6: Q4. AC6×AC8: Q20. AC1×AC8: Q21. AC3×AC7: covered, the
  kept points still follow AC3.1. AC3×AC8, AC4×AC8, AC5×AC8: covered by AC8.
- By triple. AC3×AC4×AC5 (points from several earnings, one expired before the cancellation): Q5,
  lot by lot. AC4×AC6×AC8 (spent, then reversed, balance recorded): Q3. AC2×AC6×AC7 (a return
  lowers the spend below a threshold): Q6 for the spend; points earned meanwhile are kept,
  answered by AC7.1.

Validation: simulated, no human available. Pending.


---

---
us: US-005
stepsCompleted: []
lastStep: 07-emit
lastSaved: 2026-12-30T03:03:50Z
status: unconfirmed
---
# Synthesis: US-005 Loyalty points earning & redemption

- **Date**: 2026-12-30. **Status**: in review, no human has validated anything yet.
- **Cases**: 72 executable, from 55 scenarios. P1 38, P2 30, P3 3, plus 1 journey. Level: e2e 72, api 0 (the source describes no API).
- **Criteria with a scenario**: 8 / 8 (25 / 25 clauses).
- **Refusals covered**: 18 / 18. Negative ratio 0.28 (signal only).

## Questions

**33 of 55 scenarios rest on one of these defaults.** On `[open]` points, the default is a guess about money.

| ID | Question | Default applied | Status | Scenario |
|---|---|---|---|---|
| Q1 | Are points earned on the eligible amount before or after deducting the redeemed points? | Before: only shipping and taxes are excluded | [open] | 004 |
| Q2 | Is the rounding down applied before the tier multiplier, or once after it? | Multiply, then round down once | [open] | 009 |
| Q3 | When a delivered order is returned and its points are already spent, what happens? | Full reversal; the balance may go negative | [open] | 048 |
| Q4 | Does a *returned* order also give back the points redeemed on it? AC5 only names cancellation | No: cancellation only | [open] | 040 |
| Q5 | What if the original expiry date has already passed when the points are returned? | Returned, then expired at once; never usable | [open] | 039 |
| Q6 | "Spent" is computed on which amount, and which orders? | Eligible amount of delivered, not returned orders | [open] | 013-014 |
| Q7 | "In 12 months": rolling window or calendar year, and evaluated when? | Rolling 12 months, evaluated at each delivery; an order stops counting on its anniversary date | [open] | 012 |
| Q8 | Which tier applies to an order: at placement or at delivery, and does the order that crosses the threshold benefit from it? | Tier held at delivery, before counting this order | [open] | 008, 011 |
| Q9 | At which instant do points expire, in which time zone? | At 00:00 shop time on the 12-month anniversary date of delivery | [open] | 017 |
| Q10 | Can any number of points be redeemed, or only multiples of 100? Is there a minimum? | Any whole number from 1; 1 point = €0.01 | [open] | 023, 032 |
| Q11 | Above the 50 % cap, is the request refused or reduced to the cap? | Refused; no point consumed | [open] | 025-027 |
| Q12 | How is a cap that falls on half a cent rounded? | Down to the cent | [open] | 027 |
| Q13 | What does a *partially* returned order earn? | Points recomputed on the items kept | [open] | 049 |
| Q14 | Who may redeem points and read the history: is sign-in required, are guests excluded? | The signed-in member only, on their own account | [open] | 005, 033-034, 055 |
| Q15 | Points earned on 29 February: which expiry date? | 28 February of the next year | [open] | 020 |
| Q16 | Are returned points "oldest" by original earning date or by return date? | Original earning date, since the original expiry is kept | [assumption] | 029 |
| Q17 | Redeeming more than the balance, or the same points in two checkouts at once? | Refused; points are spent once | [assumption] | 030-031 |
| Q18 | The same "delivered" or "cancelled" event arrives twice: counted once? | Counted once | [assumption] | 041, 050 |
| Q19 | Are "provisionally shown" points usable, and part of the balance? | Displayed apart; not in the balance, not redeemable | [assumption] | 047 |
| Q20 | Is reversing *provisional* points recorded in the history? | Yes, with an unchanged balance | [assumption] | 054 |
| Q21 | Does an order worth 0 points create a history entry? | No entry: nothing was earned | [assumption] | 003 |
| Q22 | Are points deducted when applied at checkout, or when the order is placed? | When the order is placed | [assumption] | 035 |
| Q23 | Does a promotion code reduce the eligible amount? | Yes, the discounted goods value | [out-of-slice] promotions / checkout pricing story (not named in the source) | 006 |
| Q24 | Can an order still be cancelled after delivery? | No: after delivery, only a return | [out-of-slice] order lifecycle story (not named in the source) | 052 |

## Review order

Numbers are the end of `BOOK-US-005-NNN`.

1. `@low-confidence`: 003-006, 008-009, 011-014, 017, 020, 023, 025-027, 029-035, 039-041, 047-050, 052, 054-055
2. P1, other: 007, 018, 022, 024, 037, 043, 045
3. P2, other: 001-002, 010, 015-016, 019, 021, 028, 038, 042, 044, 051, 053
4. P3, other: 046

## Waiting for a human

- Pending validations, all simulated: US-ID, source, extraction, questions, technique map, priorities, this synthesis.
- Scores to arbitrate: all 65, starting with P1.
- Deferred conditions: AC8-C7.

## Techniques

- `@boundary`: AC1, AC2, AC3, AC4
- `@ep`: AC1, AC2, AC3, AC4, AC8
- `@decision-table`: AC2
- `@state-transition`: AC5, AC6, AC7
- `@error-guessing`: AC4, AC5, AC6, AC8
- `@smoke`: AC4

Reasons for every priority: [coverage-matrix.md](coverage-matrix.md).


---

---
us: US-005
stepsCompleted: []
lastStep: 07-emit
lastSaved: 2026-12-30T03:03:50Z
status: unconfirmed
---
# Coverage matrix: US-005

Priorities are proposed, not arbitrated. Low = `@low-confidence`, with the question it rests on.

| Criterion | Condition | Scenario | Priority | Reason | Confidence |
|---|---|---|---|---|---|
| AC1.1 | AC1-C1 | BOOK-US-005-001 | P2 | Base earning rate, used by every order | Normal |
| AC1.2 | AC1-C2 | BOOK-US-005-002 | P2 | Shipping credited means points given away | Normal |
| AC1.3 | AC1-C3 | BOOK-US-005-002 | P2 | Tax base often confused with total paid | Normal |
| AC1.4 | AC1-C4 | BOOK-US-005-001 | P2 | Rounding errors at each euro bound | Normal |
| AC1.4 | AC1-C5 | BOOK-US-005-003 | P3 | Trace only, no value at stake | Low, Q21 |
| AC1.1 | AC1-C6 | BOOK-US-005-004 | P1 | Base unanswered, affects every order using points | Low, Q1 |
| AC1.1 | AC1-C7 | BOOK-US-005-005 | P2 | Few points at stake, rule unanswered | Low, Q14 |
| AC1.1 | AC1-C8 | BOOK-US-005-006 | P2 | Wrong base on promotional orders | Low, Q23 |
| AC2.1 | AC2-C1 | BOOK-US-005-007 | P1 | Wrong tier changes all future earnings | Normal |
| AC2.2, AC2.4 | AC2-C2 | BOOK-US-005-007 | P1 | Wrong tier changes all future earnings | Normal |
| AC2.3, AC2.4 | AC2-C3 | BOOK-US-005-007 | P1 | Wrong tier changes all future earnings | Normal |
| AC2.4, AC1.4 | AC2-C4 | BOOK-US-005-009 | P2 | One point at most, rule unanswered | Low, Q2 |
| AC2.4, AC4.1 | AC2-C5 | BOOK-US-005-010 | P2 | Would double the discount, unlikely | Normal |
| AC2.2 | AC2-C6 | BOOK-US-005-008 | P1 | Up to twice the points, rule unanswered | Low, Q8 |
| AC2.2 | AC2-C7 | BOOK-US-005-011 | P1 | Tier date unanswered, common with slow deliveries | Low, Q8 |
| AC2.2 | AC2-C8 | BOOK-US-005-012 | P1 | Window unanswered, decides downgrades | Low, Q7 |
| AC2.2 | AC2-C9 | BOOK-US-005-013 | P1 | Buying then returning could buy a tier | Low, Q6 |
| AC2.2 | AC2-C10 | BOOK-US-005-014 | P2 | Affects only members near a threshold | Low, Q6 |
| AC3.1 | AC3-C1 | BOOK-US-005-017 | P1 | Member loses points a day early | Low, Q9 |
| AC3.1 | AC3-C2 | BOOK-US-005-017 | P1 | Expiry instant unanswered, seen by every member | Low, Q9 |
| AC3.2 | AC3-C3 | BOOK-US-005-018 | P1 | Whole account could be wiped at once | Normal |
| AC3.1 | AC3-C4 | BOOK-US-005-019 | P2 | Expired value spent, simple check | Normal |
| AC3.1 | AC3-C5 | BOOK-US-005-020 | P2 | One day every four years | Low, Q15 |
| AC3.2, AC4.3 | AC3-C6 | BOOK-US-005-021 | P2 | Points spent could be deducted again | Normal |
| AC4.1 | AC4-C1 | BOOK-US-005-022 | P1 | Conversion rate, direct money effect | Normal |
| AC4.1 | AC4-C2 | BOOK-US-005-023 | P1 | Allowed amounts unanswered, every redemption concerned | Low, Q10 |
| AC4.2 | AC4-C3 | BOOK-US-005-024 | P1 | Legitimate maximum discount wrongly blocked | Normal |
| AC4.2 | AC4-C4 | BOOK-US-005-025 | P1 | Uncapped discount, behaviour unanswered | Low, Q11 |
| AC4.2 | AC4-C5 | BOOK-US-005-026 | P1 | Wrong base raises every cap | Low, Q11 |
| AC4.2 | AC4-C6 | BOOK-US-005-027 | P2 | One cent at stake | Low, Q12, Q11 |
| AC4.3 | AC4-C7 | BOOK-US-005-028 | P2 | Member loses points that should last | Normal |
| AC4.3, AC5.2 | AC4-C8 | BOOK-US-005-029 | P2 | Order of use after a cancellation | Low, Q16 |
| AC4.1 | AC4-C9 | BOOK-US-005-030 | P1 | Discount granted without points | Low, Q17 |
| AC4.1 | AC4-C10 | BOOK-US-005-031 | P1 | Concurrent use, same points spent twice | Low, Q17 |
| AC4.1 | AC4-C11 | BOOK-US-005-032 | P1 | A negative number could create points | Low, Q10 |
| AC4.1 | AC4-C12 | BOOK-US-005-033 | P1 | Access rule unanswered, points have value | Low, Q14 |
| AC4.1 | AC4-C13 | BOOK-US-005-034 | P1 | Theft of another member's points | Low, Q14 |
| AC4.1 | AC4-C14 | BOOK-US-005-035 | P2 | Member loses points without an order | Low, Q22 |
| AC5.1 | AC5-C1 | BOOK-US-005-037 | P1 | Member loses points on a cancelled order | Normal |
| AC5.2 | AC5-C2 | BOOK-US-005-038 | P2 | Wrong date extends or shortens validity | Normal |
| AC5.2 | AC5-C3 | BOOK-US-005-038 | P2 | Several dates to restore at once | Normal |
| AC5.2, AC3.1 | AC5-C4 | BOOK-US-005-039 | P1 | Expired points revived or lost, unanswered | Low, Q5 |
| AC5.1 | AC5-C5 | BOOK-US-005-040 | P1 | Likely complaint, rule unanswered | Low, Q4 |
| AC5.1 | AC5-C6 | BOOK-US-005-041 | P1 | Points returned twice are free money | Low, Q18 |
| AC6.1 | AC6-C1 | BOOK-US-005-042 | P2 | Points spendable before the sale is final | Normal |
| AC6.1 | AC6-C2 | BOOK-US-005-043 | P1 | Core promise of the programme | Normal |
| AC6.2 | AC6-C3 | BOOK-US-005-044 | P2 | Points for an order never fulfilled | Normal |
| AC6.3 | AC6-C4 | BOOK-US-005-045 | P1 | Buy and return would yield free points | Normal |
| AC6.4 | AC6-C5 | BOOK-US-005-046 | P3 | Display only | Normal |
| AC6.1 | AC6-C6 | BOOK-US-005-047 | P1 | Points spent before being earned | Low, Q19 |
| AC6.3 | AC6-C7 | BOOK-US-005-048 | P1 | Loss for the shop or debt, unanswered | Low, Q3 |
| AC6.3 | AC6-C8 | BOOK-US-005-049 | P1 | Frequent case, rule unanswered | Low, Q13 |
| AC6.1 | AC6-C9 | BOOK-US-005-050 | P1 | Repeated events are common, double credit | Low, Q18 |
| AC6.2 | AC6-C10 | BOOK-US-005-051 | P2 | Events out of order | Normal |
| AC6.2 | AC6-C11 | BOOK-US-005-052 | P2 | Owned by the order lifecycle story | Low, Q24 |
| AC7.1 | AC7-C1 | BOOK-US-005-015 | P2 | Member loses points already earned | Normal |
| AC7.2 | AC7-C2 | BOOK-US-005-016 | P2 | Old multiplier kept by mistake | Normal |
| AC8.1 | AC8-C1 | BOOK-US-005-053 | P2 | A balance nobody can explain | Normal |
| AC8.2 | AC8-C2 | BOOK-US-005-053 | P2 | A balance nobody can explain | Normal |
| AC8.3 | AC8-C3 | BOOK-US-005-053 | P2 | A balance nobody can explain | Normal |
| AC8.4 | AC8-C4 | BOOK-US-005-053 | P2 | A balance nobody can explain | Normal |
| AC8.4 | AC8-C5 | BOOK-US-005-053 | P2 | A balance nobody can explain | Normal |
| AC8.4 | AC8-C6 | BOOK-US-005-054 | P3 | No value at stake | Low, Q20 |
| AC8.1 | AC8-C8 | BOOK-US-005-055 | P1 | Purchase history exposed, access rule unanswered | Low, Q14 |

Journey: BOOK-US-005-036 (`@smoke`), no priority, covers nothing new.

Duplicates in the project's committed `.feature` files: none found, the project root was empty.

## Deferred conditions

| Condition | Content | Reason |
|---|---|---|
| AC8-C7 | Each recorded balance equals the previous one plus the movement | [added], P3, rests on no question. Mostly seen through the recorded balances |

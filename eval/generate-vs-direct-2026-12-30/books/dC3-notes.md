# US-005 Loyalty points: test book notes

## Files

| File | Criteria |
|---|---|
| `01_earning_and_tiers.feature` | AC1, AC2, AC6, AC7 |
| `02_redemption_expiry_refund.feature` | AC3, AC4, AC5 |
| `03_points_history.feature` | AC8 and the full life cycle |

## Conventions

- **ID**: `@TC-nnn`, unique and stable. The first digit is the main criterion. A Scenario Outline has one ID; identify a row as `TC-103 row 2`.
- **Criterion**: `@AC1` to `@AC8`. The first tag is the main criterion; the others are criteria it interacts with.
- **Priority**: `@P1` money, balance or core rule; `@P2` secondary rule or edge case; `@P3` rare case.
- **Technique**: `@technique-...` (equivalence partitioning, boundary value analysis, decision table, state transition, use case, error guessing).
- **Open question**: `@open-question` plus `@Qn`. The expected result depends on the default below; review the scenario if the answer differs.

## Open questions and assumed defaults

| # | Question | Why it is open | Default assumed | Scenarios |
|---|---|---|---|---|
| Q1 | Is rounding applied before or after the tier multiplier? | AC1 rounds and AC2 multiplies "earned points"; the order is not stated. €99.99 in silver gives 149 or 148. | Multiply first, round down once at the end. | TC-204 |
| Q2 | Does the part paid with points earn points? | AC1 excludes only shipping and taxes. | Yes, the eligible amount is not reduced by the redemption. | TC-106 |
| Q3 | Which tier applies: at placement or at delivery? | AC6 earns at delivery; AC7 says "future earnings". | The tier held at delivery. | TC-208, TC-703 |
| Q4 | Does the order that crosses a threshold benefit from the new tier? | Not stated. | No, only later deliveries do. | TC-206, TC-207 |
| Q5 | What counts as "spent in 12 months"? | Not defined: basis, order status, date. | Eligible amount of delivered, non-returned orders, before redemption, dated at delivery, in a rolling window. | TC-203, TC-206, TC-207, TC-209, TC-210, TC-706, TC-707 |
| Q6 | At what exact moment do 12 months end? | No time, time zone, 29 February rule or processing frequency. | Same UTC time 12 calendar months later; no longer valid at that instant; 29 February becomes 28 February. The expiry entry carries that instant. The spend window follows the same rule. | TC-203, TC-301, TC-307, TC-503, TC-803, TC-813 |
| Q7 | Can points be redeemed one by one or only in blocks of 100? | "100 points = €1" may be a rate or a step. | Any whole number from 1; 1 point = €0.01. | TC-403, TC-405, TC-406, TC-407, TC-408, TC-409 |
| Q8 | Is a request above the cap or balance refused or reduced? | AC4 says "capped" only. | Refused, nothing consumed; the maximum is shown when the cap is exceeded. | TC-306, TC-403, TC-404, TC-405, TC-406, TC-413, TC-604, TC-609, TC-808 |
| Q9 | How is a 50 % cap with half a cent rounded? | Not stated. | Down to the cent (€10.01 gives €5.00). | TC-405 |
| Q10 | What happens if the order is cancelled after the points' original expiry? | AC5 keeps the original date, so the member recovers nothing usable. | Points are returned and expire immediately; both movements are recorded. No grace period. | TC-503, TC-806 |
| Q11 | Are redeemed points given back on a return? | AC5 says "refunded" but specifies "order cancelled". | Yes for a full return, same rule as a cancellation. | TC-509 |
| Q12 | What happens to points already earned when a delivered order is returned, especially if spent? | AC6 says a returned order earns none but mentions reversing only "provisionally shown" points. | The exact points earned are reversed from that order's lot. If they are spent, the balance goes negative, blocks redemption and is offset by new earnings. | TC-509, TC-606, TC-607, TC-608, TC-609, TC-610, TC-614, TC-707, TC-804, TC-811, TC-813 |
| Q13 | What if the returned order's points have already expired? | Not stated. | No further deduction. | TC-611 |
| Q14 | How are partial returns handled? | The story covers whole orders only. | Earned points are recalculated on the amount kept, at the original multiplier. Redeemed points are not given back. | TC-510, TC-612 |
| Q15 | When are redeemed points consumed? | "At checkout" is not a precise moment. | When the order is placed; no reservation before that. | TC-412, TC-413, TC-417, TC-802, TC-813 |
| Q16 | What are "provisionally shown" points? | Mentioned once in AC6, never defined. | Shown separately from placement, not in the balance, not redeemable, not in the history. | TC-602, TC-603, TC-604, TC-809 |
| Q17 | What if the basket or the redemption changes during checkout? | Not stated. | A new request replaces the previous one; a smaller basket lowers the redemption to the new cap. | TC-414, TC-415 |
| Q18 | What applies to shoppers who are not members? | The story says "shopper", the criteria say "member". | They neither earn nor redeem. | TC-108, TC-416 |
| Q19 | How detailed is the history? | AC8 gives only the timestamp and balance. | Append-only; one entry per redemption even across lots; returned redeemed points are typed `reversal`; no entry for 0 points. | TC-805, TC-806, TC-807, TC-810, TC-811, TC-813 |
| Q20 | Do promotional discounts reduce the eligible amount? | Only shipping and taxes are mentioned. | Yes. | TC-107 |
| Q21 | Which statuses precede `delivered`? | Only delivered, cancelled and returned are named. | `placed`, `paid`, `shipped`. | TC-601 |
| Q22 | When does a downgrade take effect? | No evaluation frequency or grace period. | Immediately when the 12-month spend falls below the threshold. | TC-706, TC-707 |

**To settle first:** Q1, Q2, Q3, Q7, Q8 and Q12, because they change amounts or balances in common cases.

## Other assumptions

- The clock can be controlled in the test environment. The default is 2026-03-15T10:00:00Z.
- A "lot" is the set of points from one earning, with its own expiry date.
- When a scenario gives a balance without lots, those points stay valid throughout the scenario.
- When a scenario gives a tier directly, the member's spend is set to keep that tier throughout, unless the scenario changes it.
- When a scenario gives no order amount for a past redemption, the order was large enough for the cap.
- Where a scenario gives no tier, the tier has no effect on the result.
- Amounts are in euros with two decimals. Taxes are shown separately from goods.
- Repeated notifications (TC-507, TC-613), repeated expiry (TC-308) and simultaneous orders (TC-413) are not in the story; they protect the balance rules.

## Coverage by criterion

| Criterion | Nominal | Boundaries | Refusals and negative cases | Interactions |
|---|---|---|---|---|
| AC1 Earning | TC-101, TC-102 | TC-103, TC-104, TC-105 | TC-107, TC-108 | TC-106, TC-204, TC-404, TC-610, TC-612, TC-801, TC-810 |
| AC2 Tiers | TC-201 | TC-202, TC-203, TC-204, TC-205 | TC-209, TC-210 | TC-206, TC-207, TC-208, TC-211, TC-506, TC-702, TC-705, TC-706 |
| AC3 Expiry | TC-302, TC-303 | TC-301, TC-307 | TC-306, TC-308 | TC-304, TC-305, TC-409, TC-410, TC-417, TC-503, TC-504, TC-611, TC-614, TC-704, TC-803 |
| AC4 Redemption | TC-401, TC-407, TC-411 | TC-402, TC-403, TC-405, TC-406, TC-409 | TC-403, TC-404, TC-408, TC-412, TC-413, TC-416 | TC-106, TC-211, TC-305, TC-410, TC-414, TC-415, TC-417, TC-502, TC-505, TC-604, TC-608, TC-609 |
| AC5 Refund of redeemed points | TC-501, TC-502 | TC-503 | TC-507, TC-508, TC-510 | TC-504, TC-505, TC-506, TC-509, TC-511, TC-805, TC-806 |
| AC6 Delivery, cancellation, return | TC-602, TC-603, TC-606 | TC-601 (each status before delivery) | TC-604, TC-605, TC-609, TC-613 | TC-208, TC-304, TC-509, TC-511, TC-607, TC-608, TC-610, TC-611, TC-612, TC-614, TC-703, TC-707, TC-804 |
| AC7 Downgrade | TC-701, TC-702 | TC-706 | TC-705 | TC-607, TC-703, TC-704, TC-707, TC-812 |
| AC8 History | TC-801, TC-802, TC-803, TC-804, TC-805 | TC-810 | TC-808, TC-809, TC-811, TC-812 | TC-806, TC-807, TC-813 |

## Not covered

- Performance, security, accessibility and screen wording: the story sets no requirement.
- Manual point adjustments, account closure or merging, and multiple currencies: outside the story.
- Migration of balances existing before release: not mentioned in the story.

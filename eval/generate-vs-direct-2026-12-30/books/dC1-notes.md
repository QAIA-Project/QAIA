# US-005 Loyalty points: test book notes

76 scenarios (42 P1, 31 P2, 3 P3) in 6 feature files. 47 of them rest on an assumption still to be confirmed.

| File | Scenarios | Subject |
|---|---|---|
| `01_earning.feature` | 7 | Eligible amount and rounding |
| `02_tiers.feature` | 15 | Multipliers, thresholds, downgrade |
| `03_expiry.feature` | 8 | 12-month expiry per earning |
| `04_redemption.feature` | 15 | Conversion, cap, oldest first |
| `05_order_lifecycle.feature` | 19 | Delivery, cancellation, return, refund of points |
| `06_ledger.feature` | 12 | Points history |

## Reading the tags

- `@LOY-…-nn`: stable unique ID. A Scenario Outline has one ID for all its rows.
- `@ACn`: acceptance criterion. The first one is the criterion under test; any others are criteria it interacts with.
- `@P1` core rule or money/balance impact, `@P2` secondary rule or edge case, `@P3` rare case.
- `@tech-…`: test design technique.
- `@assumption` with `@Qnn`: the expected result depends on the default chosen for that open question. If the answer differs, filter on `@Qnn` to find what to change.

## Open questions

| # | Question | Default assumed | Scenarios |
|---|---|---|---|
| Q01 | Is rounding applied before or after the tier multiplier? €99.99 in silver gives 149 (after) or 148 (before and after). | Once, after the multiplier | TIER-02 |
| Q02 | Do "from €500" and "from €2000" include the exact amount? | Yes | TIER-03 |
| Q03 | What counts as "spent": eligible amount or total paid? Which order statuses? | Eligible amount of delivered orders; cancelled and returned orders excluded | TIER-05, TIER-06 |
| Q04 | Does the order that crosses a threshold earn at the old or the new tier? | Old tier; the new one applies from the next order | TIER-07, TIER-08 |
| Q05 | Which tier applies if it changes between placement and delivery? | The tier held at delivery, when points are earned | TIER-09 |
| Q06 | When exactly do 12 months end (same instant, end of day, which time zone, 29 February)? | Same instant 12 months later, in UTC, no longer valid at that instant; 29 February becomes 28 February. Same rule for the tier window | TIER-04, EXP-01, EXP-05, LIFE-14, LEDG-03 |
| Q07 | Do the 12 months start at order placement or at delivery? | Delivery, since AC6 says points are earned then | EXP-04 |
| Q08 | Does paying with points lower the amount that earns points? AC1 excludes only shipping and taxes. | No | EARN-06 |
| Q09 | Is the eligible amount taken before or after promotional discounts? | After | EARN-05 |
| Q10 | Can points be redeemed one by one or only in blocks of 100? Is there a minimum? How is a cap that falls on half a cent rounded? | Any whole number from 1 point (€0.01); cap rounded down to a whole point | RED-02, RED-06, RED-07, RED-11 |
| Q11 | Is a request above the cap or the balance refused, or reduced to the maximum? What are the messages? | Refused, nothing redeemed; the message wording is a placeholder | EXP-07, RED-06, RED-10, RED-13, LEDG-09 |
| Q12 | What happens to refunded points whose original expiry date has passed? AC5 read literally makes them useless to the member. | Returned, then expired immediately; both movements recorded | LIFE-14, LIFE-15, LEDG-06 |
| Q13 | AC5 mentions only "order cancelled". Are redeemed points also given back when a delivered order is returned? | Yes, for a full return | LIFE-17 |
| Q14 | How is a partial return handled? | Earned points recalculated on the amount kept; redeemed points not given back | LIFE-07, LIFE-18 |
| Q15 | What if the points to reverse have already been spent? | The balance goes negative and redemption is blocked until it is positive again | LIFE-08, LIFE-09 |
| Q16 | What if the points to reverse have already expired? | Nothing more is deducted | LIFE-10 |
| Q17 | AC6 mentions points "provisionally shown" without defining them. Where are they shown, do they count in the balance, are they recorded? | Shown on the order, outside the balance, not redeemable, not recorded | RED-13, LIFE-02, LIFE-03, LIFE-04, LEDG-10 |
| Q18 | What does a history entry contain? | Type, order, signed points, timestamp, resulting balance. Returned redeemed points are typed `reversal`. One entry per redemption, one per expiring lot, none for 0 points | LEDG-01 to LEDG-06, LEDG-11, LEDG-12 |
| Q19 | When are redeemed points deducted: at order placement, payment or delivery? | At placement; later expiry of those points has no effect on the order | EXP-08, RED-14, LEDG-02 |
| Q20 | When is the tier re-evaluated: continuously, daily, or at an anniversary? | Continuously | TIER-04, TIER-11 |
| Q21 | What are the exact order statuses, and can a status be notified twice? | `placed`, `paid`, `shipped`, `delivered`, `cancelled`, `returned`; a repeated notification has no effect | LIFE-01, LIFE-06, LIFE-19 |

The story names only `delivered`, cancelled and returned. The other status names used in the scenarios are placeholders (Q21).

## Other assumptions

- All amounts are in euros. Other currencies are not covered.
- A "lot" is the set of points earned by one order. Lots are a test notion used to check age and expiry; they need to be observable by the tests.
- Tests need a controllable clock and a way to set order statuses, tiers and existing lots.
- Steps that put a member directly in a tier assume matching past spending, whose points are left out of the stated balance.
- Shoppers without a membership neither earn nor redeem, because every criterion speaks of members.

## Coverage by criterion

Scenarios are listed under every criterion they carry, so some appear more than once.

| Criterion | Nominal | Boundaries | Refusals and exclusions | Interactions |
|---|---|---|---|---|
| AC1 Earning, rounding down | EARN-01 | EARN-02, EARN-04, TIER-02, LEDG-11 | EARN-03, EARN-05, EARN-07 | EARN-06, TIER-01, RED-08, LIFE-07 |
| AC2 Tiers | TIER-01, TIER-08, TIER-10, TIER-13 | TIER-02, TIER-03, TIER-04, TIER-07 | TIER-05, TIER-06 | TIER-09, TIER-11, RED-03 |
| AC3 Expiry | EXP-02, EXP-03, LEDG-03 | EXP-01, EXP-05, LIFE-14 | EXP-07 | TIER-14, EXP-04, EXP-06, EXP-08, LIFE-10, LIFE-12, LIFE-15, LEDG-06, LEDG-12 |
| AC4 Redemption | RED-01, RED-04, LEDG-02 | RED-02, RED-05, RED-07, RED-09, RED-15 | RED-06, RED-10, RED-11, RED-12, RED-14, LEDG-09 | EARN-06, EXP-06, EXP-07, EXP-08, RED-03, RED-08, RED-13, LIFE-08, LIFE-09, LIFE-13, LIFE-15, LIFE-16 |
| AC5 Refund of redeemed points | LIFE-11, LEDG-05 | LIFE-14 | LIFE-18, LIFE-19 | LIFE-12, LIFE-13, LIFE-15, LIFE-16, LIFE-17, LEDG-06 |
| AC6 Earned on delivery only | LIFE-02, LIFE-03, LIFE-05, LEDG-01, LEDG-04 | none (status-based rule) | LIFE-01, LIFE-04, LIFE-06 | TIER-06, TIER-09, TIER-15, EXP-04, RED-13, LIFE-07, LIFE-08, LIFE-09, LIFE-10, LIFE-17, LEDG-10 |
| AC7 Downgrade | TIER-12, TIER-13 | TIER-11 | none (no refusal in this rule) | TIER-14, TIER-15 |
| AC8 History | LEDG-01, LEDG-02, LEDG-03, LEDG-04, LEDG-05, LEDG-07, LEDG-08 | LEDG-11 | LEDG-09, LEDG-10 | LEDG-06, LEDG-12 |

IDs in the tables are shortened: `EARN-01` stands for `@LOY-EARN-01`.

## Not covered

Performance, accessibility, access rights to the points history, and the wording of screens and emails: the story says nothing about them.

# US-005 Loyalty points: test book notes

84 scenarios (outlines count once) in 5 files: 44 P1, 36 P2, 4 P3.

| File | Scenarios | Content |
|---|---|---|
| `01_earning_and_tiers.feature` | 26 | AC1, AC2, AC7 |
| `02_redemption.feature` | 22 | AC4 |
| `03_expiry.feature` | 7 | AC3 |
| `04_order_lifecycle.feature` | 18 | AC5, AC6 |
| `05_history.feature` | 11 | AC8 |

**Tags:** `@LOY-<area>-<nnn>` unique ID; `@ACn` criterion (the first is the main one, the others are interactions); `@P1` to `@P3` priority (P1 = money or balance at stake or core rule, P2 = secondary rule or interaction, P3 = rare case); `@tech-*` design technique; `@Qn` = expected result depends on the open question below.

## Open questions

The defaults are assumptions, not decisions. If an answer differs, revise the scenarios listed.

| # | Question | Default assumed | Scenarios |
|---|---|---|---|
| Q1 | AC1/AC2: is rounding applied before or after the multiplier? (silver, 33.90 EUR: 50 or 49 points) | Multiply first, then round down once | TIER-002 |
| Q2 | AC2: what counts as "spent": which amount, which orders? | Eligible amount of delivered orders in the last 12 rolling months | TIER-003 to TIER-008 |
| Q3 | AC2: does the order that crosses a threshold earn at the old or the new tier? | Old tier; the upgrade follows immediately | TIER-009, TIER-010 |
| Q4 | AC2/AC7: which tier applies, at placement or at delivery? When is a downgrade effective? | Tier at delivery; downgrade as soon as the rolling spend falls below the threshold, no grace period | TIER-005, TIER-011 |
| Q5 | AC3: at what instant do points expire (exact time or end of day, time zone, 29 February)? Same for the tier window | Same time 12 calendar months later, UTC, already expired at that instant; 29 Feb becomes 28 Feb | TIER-005, EXP-001, EXP-005, HIST-003 |
| Q6 | AC1/AC4: is the eligible amount taken before or after the points discount and vouchers? | Points do not reduce it (literal reading of AC1); vouchers do | EARN-007, EARN-008, TIER-008 |
| Q7 | AC4: can any number of points be redeemed, or only multiples of 100? Is there a minimum? | Any whole number from 1; 1 point = 0.01 EUR | RED-003, RED-004 |
| Q8 | AC4: is a request over the cap or the balance refused, or reduced to the maximum? | Refused with a reason, nothing consumed or recorded; checked again at placement. Message wording is illustrative | RED-007, RED-008, RED-010 to RED-012, RED-014, HIST-009 |
| Q9 | AC4: how is a cap that is not a whole number of cents rounded? | Rounded down, so 50 % is never exceeded | RED-009, RED-010 |
| Q10 | AC5: what if the original expiry date has passed when the order is cancelled? | Points are returned and expire at once; both movements are recorded; no extension | REF-005, HIST-006 |
| Q11 | AC5 mentions only "order cancelled": are redeemed points also given back on a full return after delivery? | Yes, with their original expiry date | REF-007 |
| Q12 | AC6: what if the points to reverse were already spent? | Balance goes negative; redemption blocked until enough points are earned | LIFE-009, RED-017 |
| Q13 | AC4: when are redeemed points deducted? | When the order is placed | RED-002, RED-005, EXP-007, HIST-002 |
| Q14 | AC6/AC8: where are provisional points shown, and is their removal a recorded "reversal"? What entry type covers returned redeemed points? | Shown on the order, outside the balance, not redeemable; removal recorded with an unchanged balance; returned points use type `reversal` | RED-015, LIFE-002, LIFE-003, LIFE-005, HIST-005, HIST-007 |
| Q15 | AC5/AC6: how is a partial return handled? | Earned points recalculated on the amount kept; redeemed points not given back | LIFE-008, REF-008 |
| Q16 | AC3/AC6: are earned points that have already expired deducted when the order is returned? | No, they are not deducted twice | LIFE-010 |
| Q17 | What do non-members see and get, and can they claim points later? | No earning, no redemption option; retroactive claims not covered | EARN-009, RED-018 |
| Q18 | AC8: is there one entry per redemption or one per earning consumed? Is a 0-point earning recorded? | One entry per redemption; no entry for 0 points | HIST-008, HIST-010 |
| Q19 | What is expected for simultaneous redemptions and duplicate notifications? | Points are spent, credited or returned only once | RED-019, LIFE-006, REF-006 |
| Q20 | AC2/AC6: does a returned order lower the tier spend? | Yes, immediately | TIER-012 |

## Other assumptions

- Thresholds "from 500 EUR" and "from 2000 EUR" are inclusive.
- "Earned at" is the delivery time (AC6), so the 12 months start there.
- Reversals use the points actually credited on the order, whatever the current tier (AC7).
- "Oldest" means the original earning date, also for points given back by a cancellation.
- Order statuses `placed`, `paid`, `shipped`, `cancelled` and `returned` are assumed; only `delivered` is named as a status in the story.
- All amounts are in EUR. The test environment needs a controllable clock and a way to create orders and points with chosen dates.
- A stated tier or balance in a `Given` is a consistent starting state (past orders set up accordingly).

## Coverage by criterion

| AC | Nominal | Boundaries | Refusals and exclusions | Interactions |
|---|---|---|---|---|
| AC1 | EARN-001 | EARN-004, EARN-005 | EARN-002, EARN-003, EARN-008, EARN-009 | EARN-006, EARN-007, TIER-002, RED-008, LIFE-008, HIST-010 |
| AC2 | TIER-001 | TIER-002, TIER-003, TIER-005 | TIER-004, TIER-006, TIER-007 | TIER-008 to TIER-012, DOWN-002, DOWN-005 |
| AC3 | EXP-002 | EXP-001, EXP-005 | EXP-003, RED-016 | EXP-004, EXP-006, EXP-007, DOWN-003, RED-021, LIFE-010, REF-002, REF-004, REF-005, HIST-003, HIST-006, HIST-011 |
| AC4 | RED-001, RED-002, RED-020 | RED-003, RED-006, RED-009, RED-013, RED-020 | RED-004, RED-005, RED-007, RED-008, RED-010 to RED-012, RED-014 to RED-019 | RED-021, RED-022, EARN-007, TIER-008, EXP-006, EXP-007, LIFE-009, REF-003, HIST-002, HIST-008, HIST-009, HIST-011 |
| AC5 | REF-001, REF-002 | REF-005 | REF-006, REF-008 | REF-003, REF-004, REF-007, RED-022, HIST-005, HIST-006 |
| AC6 | LIFE-002, LIFE-003, LIFE-007 | none (status-based rule) | LIFE-001, LIFE-004, LIFE-005, LIFE-006 | LIFE-008 to LIFE-010, TIER-007, TIER-011, TIER-012, DOWN-004, RED-015, RED-017, EXP-004, REF-007, REF-008, HIST-001, HIST-004, HIST-007, HIST-011 |
| AC7 | DOWN-001, DOWN-002 | none (state-based rule) | DOWN-005 | DOWN-003, DOWN-004 |
| AC8 | HIST-001 to HIST-005 | HIST-010 | HIST-009 | HIST-006 to HIST-008, HIST-011 |

## Not covered

Performance, security, accessibility, data retention and history tampering, currencies other than EUR, membership sign-up and closure: the story says nothing about them.

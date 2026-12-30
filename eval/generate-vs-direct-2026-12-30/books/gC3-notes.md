---
stepsCompleted: []
lastStep: 02-understanding (pending-validation)
lastSaved: 2026-12-30
status: unconfirmed
---
# US-005 — understanding (unconfirmed)

Knowledge base absent: analysis rests on the source alone.

## Reformulation
Members of a loyalty programme collect points on the merchandise value of delivered orders, at a rate that depends on their tier. They spend these points at checkout as a discount limited to half of the eligible amount, oldest points first. Points live 12 months each, and a cancellation gives spent points back without extending their life. The purpose is to reward repeat purchase. The main risk is financial: points are a liability, so a wrong rate, cap, expiry or reversal gives money away or takes it from members, and the history (AC8) is the only evidence in a dispute.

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

No human was available: no question was answered. For `[open]` items, "proposed" is the guess the flagged scenarios use, not a decision.

### Pass 1 (highest impact)

| ID | AC | Question | Why it matters | Proposed | Status |
|---|---|---|---|---|---|
| Q1 | AC1, AC2 | Is rounding down applied once after the multiplier, or before it (and again after)? | €33.50 at silver gives 50 or 49 points | Once, after the multiplier | [open] money policy: rounding |
| Q2 | AC1, AC4 | When points (or a voucher) reduce the price, is the eligible amount for earning taken before or after that reduction? | €100 with €20 redeemed earns 100 or 80 | After the reduction | [open] money policy |
| Q3 | AC3, AC5 | If an order is cancelled after the original expiry date of its redeemed points, are they returned already expired, or given a grace period? | The member recovers or loses value | Returned, and expired at once | [open] money policy: grace |
| Q4 | AC4, AC6 | A delivered order is returned after its points were spent: may the balance go negative, or is the reversal limited to the remaining points? | Loophole: buy, earn, spend, return | Balance may go negative | [open] money policy |
| Q5 | AC2, AC6 | Which tier sets the multiplier: at order placement or at delivery? Do the order that crosses the threshold, and earlier orders, get the new rate? | Same order earns 100 or 150 | Tier held at delivery, before counting this order; earlier orders not recalculated | [open] money policy: rate |
| Q6 | AC2, AC7 | What counts as "spent in 12 months" (eligible amount or total paid, delivered orders only, returned orders removed), and when is the tier recomputed (each order, daily, yearly)? | Decides who is silver or gold | Eligible amount of delivered, non-returned orders in the rolling 12 months; recomputed continuously | [open] money policy |
| Q7 | AC4 | A request above the 50 % cap or above the balance: refused, or reduced to the maximum? | Two opposite expected results | Refused, nothing debited | [open] money, user-visible policy |
| Q8 | AC3 | At what instant do points expire: same time 12 months later, start or end of that day, in which time zone? What about points earned on 29 February? | Points usable or not on the last day | At the exact earning time 12 months later, UTC; 29 Feb expires on 28 Feb | [open] money policy |
| Q9 | AC5, AC6 | AC5 returns redeemed points for a *cancelled* order. Does a *returned* order also give them back? | The member gets the points back or loses them | Yes, same as cancellation | [open] money policy |
| Q10 | AC4 | May any number of points be redeemed (150 = €1.50), or only multiples of 100? How is the cap rounded when it is not a whole cent or point? | Valid and invalid inputs change | Any whole number of points; cap rounded down to the cent | [open] money policy: rounding |

### Pass 2

| ID | AC | Question | Why it matters | Proposed | Status |
|---|---|---|---|---|---|
| Q11 | AC5, AC6 | Partial return or partial cancellation: are earned and redeemed points adjusted pro rata? | Common case with no rule | Pro rata of the eligible amount, earned points recomputed on what is kept | [open] money policy |
| Q12 | AC1, AC4, AC8 | The story says "shopper", the ACs "member". Can a guest or non-member earn or redeem? Who may use or see an account's points? | Access boundary | Only the signed-in member, on their own account | [open] access boundary |
| Q13 | AC8 | What must a record hold beyond timestamp and balance (type, points, order, time zone)? Under which type is a return of redeemed points recorded? Is a 0-point earning recorded? | Dispute evidence | Type, points, UTC timestamp, balance; return recorded as "reversal"; 0-point earning not recorded | [open] compliance evidence |
| Q14 | AC4 | When are points debited: order confirmation or payment success? What happens on failed payment? | Points lost without an order | Debited at confirmation; failed payment leaves the balance unchanged | [open] money policy |
| Q15 | AC6 | "Provisionally shown" points: what is shown, and can they be spent? | No AC describes this display | Shown as pending, outside the balance, not spendable | [assumption] |
| Q16 | AC4, AC5 | Which points are "oldest": by earning date, including points returned after a cancellation? What if two groups share the same earning date? | Order of consumption | Original earning date; on a tie, either group | [assumption] |
| Q17 | AC4 | Two checkouts at the same time spend the same points: what happens? | Double spending | Only one succeeds, no point is spent twice | [assumption] mechanically forced |
| Q18 | AC2, AC6, AC7 | A return makes the member drop a tier. Is the reversal the number of points originally credited, and do other orders keep their points? | Recalculation or not | Reverse the points originally credited; other orders untouched | [assumption] follows AC7 |
| Q19 | AC6 | Can an order become `delivered` twice, or be `cancelled` after delivery? Terminal states are not given | Double earning | An order earns at most once | [out-of-slice] order lifecycle story (not named in the source) |

### Category sweep
- Undefined terms and units: Q2, Q6, Q15, Q16. Units: all amounts are in €; other currencies not applicable, none mentioned. "from €500" and "from €2000" are read literally as inclusive.
- Durations and clocks: Q6, Q8. The starting point of the 12 months is answered: points are earned at `delivered` (AC6).
- Contradictions between ACs: Q9 (AC5 and AC6 name different events), Q3. With knowledge rules: not applicable, no knowledge base.
- Missing behavior: errors Q7, Q14; concurrency Q17; permissions Q12; empty state: zero balance follows from Q7.
- Data rules: rounding Q1, Q10; limits Q7, Q10; format Q13; uniqueness Q19.

## Adversarial pass (by AC type)
- **State machine / lifecycle** (AC5, AC6, AC7): re-entrance of `delivered` Q19; re-redeeming returned points, original date kept (AC5) and order Q16; terminal states Q19; partial transitions Q11; tier up and down Q5, Q6.
- **Auth / tokens / permissions**: no AC of this type; the unstated access boundary is raised as Q12.
- **Sorting / pagination** (AC4 "oldest first"): tie-break Q16. Pagination: not applicable, no list display described.
- **Thresholds / quantities** (AC1, AC2, AC3, AC4): bounds Q7, Q8; rounding Q1, Q10; units covered; clocks Q6, Q8.

## Cross-AC interaction pass
| Pair | Interaction | Outcome |
|---|---|---|
| AC1 × AC2 | Fraction × multiplier | Q1 [open] |
| AC1 × AC4 | Earning on a discounted order | Q2 [open] |
| AC2 × AC6 | Tier when delivery comes later; returned spend | Q5, Q6 [open] |
| AC2 × AC7 | Downgrade then new order | covered by AC7 |
| AC3 × AC4 | Points expiring around checkout | Q8 [open]; expired points not spendable: covered |
| AC3 × AC5 | Cancellation after original expiry | Q3 [open] |
| AC3 × AC6 | The 12 months start at delivery, not at order | covered |
| AC4 × AC5 | Several groups consumed, each returned with its own date | covered; order Q16 [assumption] |
| AC4 × AC6 | Earned points spent, then order returned | Q4 [open]; pending points spent Q15 [assumption] |
| AC5 × AC6 | Same order redeemed and returned | Q9 [open] |
| AC6 × AC7 | Return causing a downgrade | Q18 [assumption] |
| AC8 × AC3, AC4, AC5, AC6 | One record per movement; type of a return | covered; Q13 [open] |

## Triple-AC contradiction pass
- No restricted-state + scoping + anti-disclosure triplet: no disclosure rule in this US.
- **AC4 × AC5 × AC6**: points earned on order A are spent on order B; A is returned, then B is cancelled. AC6 removes A's points, AC5 gives them back. Undecided whether they come back: attached to Q4 (proposed: with a negative balance allowed, both rules apply and the balance ends at 0).
- **AC2 × AC6 × AC7**: a return lowers the spend below a tier. Q18.

## Knowledge capture
No answers, so no entry to offer. Answers to Q1, Q2, Q6 and Q8 would be reusable rules.


---

---
stepsCompleted: []
lastStep: 07-testbook (pending-validation)
lastSaved: 2026-12-30
---
# US-005 — Loyalty points earning and redemption: synthesis

Date: 2026-12-30. Knowledge base absent: vocabulary was unified inside this book only.

**No human took part in this run.** Every validation is simulated and pending. Do not use this book for a release decision until the questions and the priorities below are reviewed.

## Figures

- 65 scenarios, which give 79 executable cases (8 are outlines). One is the end-to-end journey.
- Cases by priority, journey excluded: 44 P1, 34 P2. P3 not generated.
- Cases by level: 77 e2e, 2 api.
- Acceptance criteria covered: 8 of 8. Conditions covered: 64 of 68.
- Required refusals covered: 11 of 11.
- Negative ratio: 14 of 78 cases (18 %), for information. Refusals exist mainly in AC4 (redemption). The other criteria are calculations and state changes.
- Boundary values: 25 cases.
- Low-confidence scenarios: 35. Unanswered questions: 15 open (one belongs to another story) and 4 assumptions.

## Review order

Scenario numbers are the last three digits of the ID.

1. Low confidence, P1: 004, 007, 008, 009, 011, 012, 013, 017, 021, 025, 030, 031, 034, 036, 037, 038, 040, 041, 045, 046, 047, 054, 055, 056, 057, 058, 063, 065
2. Low confidence, P2: 005, 014, 018, 035, 042, 048, 053
3. Other P1: 015, 022, 026, 029, 033, 039, 044, 052, 061, 064
4. Other P2: 001, 002, 003, 006, 010, 016, 019, 020, 023, 024, 027, 028, 032, 043, 049, 050, 051, 059, 060, 062

## Questions to answer

"Applied" is the guess used in the scenarios. For open questions it is not a recommendation to accept without thought: they concern money, access or evidence.

| ID | AC | Question | Applied | Status | Scenarios |
|---|---|---|---|---|---|
| Q1 | AC1, AC2 | Is rounding down applied once after the multiplier, or before it (and again after)? | Once, after the multiplier | [open] money policy: rounding | 009 |
| Q2 | AC1, AC4 | When points (or a voucher) reduce the price, is the eligible amount for earning taken before or after that reduction? | After the reduction | [open] money policy | 004 |
| Q3 | AC3, AC5 | If an order is cancelled after the original expiry date of its redeemed points, are they returned already expired, or given a grace period? | Returned, and expired at once | [open] money policy: grace | 045 |
| Q4 | AC4, AC6 | A delivered order is returned after its points were spent: may the balance go negative, or is the reversal limited to the remaining points? | Balance may go negative | [open] money policy | 055, 056 |
| Q5 | AC2, AC6 | Which tier sets the multiplier: at order placement or at delivery? Do the order that crosses the threshold, and earlier orders, get the new rate? | Tier held at delivery, before counting this order; earlier orders not recalculated | [open] money policy: rate | 007, 011, 012, 014 |
| Q6 | AC2, AC7 | What counts as "spent in 12 months" (eligible amount or total paid, delivered orders only, returned orders removed), and when is the tier recomputed (each order, daily, yearly)? | Eligible amount of delivered, non-returned orders in the rolling 12 months; recomputed continuously | [open] money policy | 007, 008, 013 |
| Q7 | AC4 | A request above the 50 % cap or above the balance: refused, or reduced to the maximum? | Refused, nothing debited | [open] money, user-visible policy | 025, 030, 031, 040, 054 |
| Q8 | AC3 | At what instant do points expire: same time 12 months later, start or end of that day, in which time zone? What about points earned on 29 February? | At the exact earning time 12 months later, UTC; 29 Feb expires on 28 Feb | [open] money policy | 021 |
| Q9 | AC5, AC6 | AC5 returns redeemed points for a *cancelled* order. Does a *returned* order also give them back? | Yes, same as cancellation | [open] money policy | 046 |
| Q10 | AC4 | May any number of points be redeemed (150 = €1.50), or only multiples of 100? How is the cap rounded when it is not a whole cent or point? | Any whole number of points; cap rounded down to the cent | [open] money policy: rounding | 034, 035 |
| Q11 | AC5, AC6 | Partial return or partial cancellation: are earned and redeemed points adjusted pro rata? | Pro rata of the eligible amount, earned points recomputed on what is kept | [open] money policy | 047, 058 |
| Q12 | AC1, AC4, AC8 | The story says "shopper", the ACs "member". Can a guest or non-member earn or redeem? Who may use or see an account's points? | Only the signed-in member, on their own account | [open] access boundary | 005, 041, 042, 065 |
| Q13 | AC8 | What must a record hold beyond timestamp and balance (type, points, order, time zone)? Under which type is a return of redeemed points recorded? Is a 0-point earning recorded? | Type, points, UTC timestamp, balance; return recorded as "reversal"; 0-point earning not recorded | [open] compliance evidence | 063 |
| Q14 | AC4 | When are points debited: order confirmation or payment success? What happens on failed payment? | Debited at confirmation; failed payment leaves the balance unchanged | [open] money policy | 036 |
| Q15 | AC6 | "Provisionally shown" points: what is shown, and can they be spent? | Shown as pending, outside the balance, not spendable | [assumption] | 053, 054 |
| Q16 | AC4, AC5 | Which points are "oldest": by earning date, including points returned after a cancellation? What if two groups share the same earning date? | Original earning date; on a tie, either group | [assumption] | 048 |
| Q17 | AC4 | Two checkouts at the same time spend the same points: what happens? | Only one succeeds, no point is spent twice | [assumption] mechanically forced | 037, 038 |
| Q18 | AC2, AC6, AC7 | A return makes the member drop a tier. Is the reversal the number of points originally credited, and do other orders keep their points? | Reverse the points originally credited; other orders untouched | [assumption] follows AC7 | 017, 018 |
| Q19 | AC6 | Can an order become `delivered` twice, or be `cancelled` after delivery? Terminal states are not given | An order earns at most once | [out-of-slice] order lifecycle story (not named in the source) | 057 |

## Techniques

| Technique | AC | Scenarios | Justification |
|---|---|---|---|
| ep | AC1, AC2, AC4, AC6 | 9 | Amounts, buyers and quantities form classes treated alike |
| boundary | AC1, AC2, AC3, AC4, AC5 | 16 | Rounding, tier thresholds, 12-month limit, 50 % cap |
| decision-table | AC1, AC2, AC3, AC4, AC5, AC6, AC7, AC8 | 18 | The result depends on several conditions: tier, date, order state, owner |
| state-transition | AC5, AC6, AC7 | 9 | Points follow the state of the order and of the tier |
| error-guessing | AC3, AC4, AC6 | 6 | Payment failure, double confirmation, concurrency, early or late use |
| crud | AC8 | 5 | One record per movement (AC8) |
| metamorphic | AC8 | 1 | Each balance follows from the previous one, whatever the amounts |

## Decisions waiting for a human

Besides the 19 questions above:

- **SIM-1**: US-ID and captured source not confirmed.
- **SIM-2**: Extraction of 8 acceptance criteria not confirmed.
- **SIM-3**: 19 questions not answered, defaults applied.
- **SIM-4**: Technique map and conditions not approved.
- **SIM-5**: Standards ISO 8601 and HTTP not applied, for lack of an answer.
- **SIM-6**: Priorities proposed but not arbitrated.
- **SIM-7**: Scope P1 and P2 applied, 4 P3 conditions deferred.
- **SIM-8**: Duplicate scan result (none found) not confirmed.
- **SIM-9**: Synthesis and test book not reviewed.
- **SIM-10**: Export location and formats taken by default.

Priority rationale: one line per condition in `coverage-matrix.md`. All 68 assignments need arbitration, starting with the 37 rated P1.

## Not covered

- Deferred P3 conditions: AC3-C8 Points earned on 29 February; AC4-C9 Cap that is not a whole cent (€0.99 → €0.495); AC4-C18 Two groups with the same earning date, partly consumed; AC8-C8 Earning of 0 points: recorded or not.
- Standards ISO 8601 and HTTP status codes: not applied, no answer.
- Cancellation after delivery, and events on cancelled or returned orders: the order lifecycle is not in this story (Q19).
- Not described in the source, so not tested: API contract, screens, correction or deletion of a history record, other currencies.

## Out-of-slice dependencies

The source names no sibling story. Needed from elsewhere: order lifecycle (Q19), refund process (Q9, Q11), member enrolment (Q12).


---

---
stepsCompleted: []
lastStep: 07-testbook (pending-validation)
lastSaved: 2026-12-30
---
# US-005 — coverage matrix

Priorities are proposed, not arbitrated. Confidence is low when the expected result rests on an unanswered question.

| AC | Condition | Scenario | Priority | Rationale | Confidence | Reuse notes |
|---|---|---|---|---|---|---|
| AC1 | AC1-C1 Whole-euro eligible amount, standard member: €100 earns 100 | BOOK-US-005-001 | P2 | Used on every order, but a simple calculation | normal | no duplicates found |
| AC1 | AC1-C2 Rounding down at €0.99 (0), €1.00 (1), €99.99 (99) | BOOK-US-005-002 | P2 | Rounding errors are common, the loss per order is small | normal | no duplicates found |
| AC1 | AC1-C3 Shipping and taxes excluded from the earning base | BOOK-US-005-003 | P2 | A wrong base gives points away on every order; simple exclusion | normal | no duplicates found |
| AC1 | AC1-C4 Earning base when points pay part of the order | BOOK-US-005-004 | P1 | Rule undecided and applies to each redeemed order | low (Q2) | no duplicates found |
| AC1 | AC1-C5 A purchase without a member account earns no points | BOOK-US-005-005 | P2 | Access rule not stated; limited exposure | low (Q12) | no duplicates found |
| AC2 | AC2-C1 Multiplier per tier on €100: standard 100, silver 150, gold 200 | BOOK-US-005-006 | P2 | Wrong rate multiplies the liability; three fixed values | normal | no duplicates found |
| AC2 | AC2-C2 Tier thresholds: €499.99 / €500.00 / €1999.99 / €2000.00 | BOOK-US-005-007 | P1 | Boundary on the amount that sets the rate; the meaning of "spent" is undecided | low (Q5, Q6) | no duplicates found |
| AC2 | AC2-C3 Spend older than 12 months no longer counts for the tier | BOOK-US-005-008 | P1 | Rolling window is complex and the recompute time is undecided | low (Q6) | no duplicates found |
| AC2 | AC2-C4 Fraction and multiplier combined: rounding order changes the result | BOOK-US-005-009 | P1 | Rounding order undecided; one point at stake per order | low (Q1) | no duplicates found |
| AC2 | AC2-C5 Half point produced by the multiplier alone is rounded down (€33 silver = 49) | BOOK-US-005-010 | P2 | Classic rounding error, small loss | normal | no duplicates found |
| AC2 | AC2-C6 Order placed as standard, delivered once the member is silver | BOOK-US-005-011 | P1 | Rate undecided when tier changes between order and delivery | low (Q5) | no duplicates found |
| AC2 | AC2-C7 The order that crosses the threshold: old or new rate | BOOK-US-005-012 | P1 | Rate undecided on every tier change | low (Q5) | no duplicates found |
| AC2 | AC2-C8 A returned order no longer counts as spend | BOOK-US-005-013 | P1 | Loophole: buy, gain the tier, return | low (Q6) | no duplicates found |
| AC2 | AC2-C9 Upgrade does not recalculate points already earned | BOOK-US-005-014 | P2 | AC7 covers downgrades only | low (Q5) | no duplicates found |
| AC3 | AC3-C1 Points still usable two days before the 12 months end | BOOK-US-005-019 | P2 | Early expiry takes value from members | normal | no duplicates found |
| AC3 | AC3-C2 Points gone two days after the 12 months end | BOOK-US-005-020 | P2 | Late expiry keeps an undue liability | normal | no duplicates found |
| AC3 | AC3-C3 Exact expiry instant: one second before, at the instant | BOOK-US-005-021 | P1 | Instant and time zone undecided; affects one day | low (Q8) | no duplicates found |
| AC3 | AC3-C4 Two earnings expire separately, the later one is untouched | BOOK-US-005-022 | P1 | Per-account expiry is the classic wrong implementation | normal | no duplicates found |
| AC3 | AC3-C5 New earning does not extend older points | BOOK-US-005-023 | P2 | Same risk, seen from a new activity | normal | no duplicates found |
| AC3 | AC3-C6 The 12 months start at delivery, not at order placement | BOOK-US-005-024 | P2 | Wrong start date shortens the life of points | normal | no duplicates found |
| AC3 | AC3-C7 Redeeming expired points is refused [req-neg] | BOOK-US-005-025 | P1 | Expired value must not be spendable | low (Q7) | no duplicates found |
| AC3 | AC3-C8 Points earned on 29 February | none: deferred, P3, not requested | P3 | One date every four years | low (Q8) | no duplicates found |
| AC4 | AC4-C1 Conversion: 500 points = €5 | BOOK-US-005-027 | P2 | Wrong rate means direct financial loss | normal | no duplicates found |
| AC4 | AC4-C2 Redemption exactly at the 50 % cap is accepted | BOOK-US-005-028 | P2 | Blocks legitimate use if wrong | normal | no duplicates found |
| AC4 | AC4-C3 A request above the cap never discounts more than 50 % | BOOK-US-005-029 | P1 | Direct financial loss | normal | no duplicates found |
| AC4 | AC4-C4 A request above the cap is refused [req-neg] | BOOK-US-005-030 | P1 | Refuse or reduce is undecided | low (Q7) | no duplicates found |
| AC4 | AC4-C5 A request above the balance is refused [req-neg] | BOOK-US-005-031 | P1 | Refuse or reduce is undecided; points without backing | low (Q7) | no duplicates found |
| AC4 | AC4-C6 Cap computed without shipping and taxes | BOOK-US-005-032 | P2 | A wrong base raises the discount on every order | normal | no duplicates found |
| AC4 | AC4-C7 Oldest points are consumed first | BOOK-US-005-033 | P1 | Wrong order makes members lose points to expiry | normal | no duplicates found |
| AC4 | AC4-C8 A number of points that is not a multiple of 100 | BOOK-US-005-034 | P1 | Granularity undecided | low (Q10) | no duplicates found |
| AC4 | AC4-C9 Cap that is not a whole cent (€0.99 → €0.495) | none: deferred, P3, not requested | P3 | Less than one cent at stake | low (Q10) | no duplicates found |
| AC4 | AC4-C10 Zero, negative or non-numeric number of points is refused [req-neg] | BOOK-US-005-035 | P2 | A negative redemption could create points | low (Q10) | no duplicates found |
| AC4 | AC4-C11 Payment fails after points were applied [req-neg] | BOOK-US-005-036 | P1 | Member loses points without an order | low (Q14) | no duplicates found |
| AC4 | AC4-C12 Checkout confirmed twice quickly debits once | BOOK-US-005-037 | P1 | Double debit | low (Q17) | no duplicates found |
| AC4 | AC4-C13 Two sessions spend the same points at the same time [req-neg] | BOOK-US-005-038 | P1 | Concurrency; double spending | low (Q17) | no duplicates found |
| AC4 | AC4-C14 Basket reduced after points were applied: cap still respected | BOOK-US-005-039 | P1 | Mid-flow change is a known way around a cap | normal | no duplicates found |
| AC4 | AC4-C15 A direct request above the cap is refused by the server [req-neg] | BOOK-US-005-040 | P1 | Interface limits alone can be bypassed | low (Q7) | no duplicates found |
| AC4 | AC4-C16 Redeeming another member's points is refused [req-neg] | BOOK-US-005-041 | P1 | Theft of value between accounts | low (Q12) | no duplicates found |
| AC4 | AC4-C17 A guest cannot redeem points [req-neg] | BOOK-US-005-042 | P2 | Access rule not stated | low (Q12) | no duplicates found |
| AC4 | AC4-C18 Two groups with the same earning date, partly consumed | none: deferred, P3, not requested | P3 | Total and expiry are the same either way | low (Q16) | no duplicates found |
| AC5 | AC5-C1 Cancelled order: points returned with their original expiry date | BOOK-US-005-043 | P2 | Member value; a new date would extend the liability | normal | no duplicates found |
| AC5 | AC5-C2 Points from two groups: each part gets its own date back | BOOK-US-005-044 | P1 | Needs a link from each redemption to its groups | normal | no duplicates found |
| AC5 | AC5-C3 Cancellation after the original expiry date | BOOK-US-005-045 | P1 | Grace period undecided | low (Q3) | no duplicates found |
| AC5 | AC5-C4 Returned (not cancelled) order: redeemed points given back | BOOK-US-005-046 | P1 | AC5 and AC6 name different events | low (Q9) | no duplicates found |
| AC5 | AC5-C5 Partial cancellation: share of redeemed points given back | BOOK-US-005-047 | P1 | Frequent case with no rule | low (Q11) | no duplicates found |
| AC5 | AC5-C6 Returned points are consumed first again, by original date | BOOK-US-005-048 | P2 | Wrong place in the order leads to early loss | low (Q16) | no duplicates found |
| AC6 | AC6-C1 Order not delivered yet: balance unchanged | BOOK-US-005-049 | P2 | Points spendable before the sale is final | normal | no duplicates found |
| AC6 | AC6-C2 Order cancelled before delivery earns nothing | BOOK-US-005-050 | P2 | Points without revenue | normal | no duplicates found |
| AC6 | AC6-C3 Order cancelled before delivery: provisional points no longer shown | BOOK-US-005-051 | P2 | Misleading display, no direct loss | normal | no duplicates found |
| AC6 | AC6-C4 Order returned after delivery: earned points removed | BOOK-US-005-052 | P1 | Points without revenue | normal | no duplicates found |
| AC6 | AC6-C5 Provisional points shown as pending, outside the balance | BOOK-US-005-053 | P2 | Display not described in the source | low (Q15) | no duplicates found |
| AC6 | AC6-C6 Redeeming provisional points is refused [req-neg] | BOOK-US-005-054 | P1 | Spending value not yet earned | low (Q7, Q15) | no duplicates found |
| AC6 | AC6-C7 Return after the earned points were spent | BOOK-US-005-055 | P1 | Known loophole, rule undecided | low (Q4) | no duplicates found |
| AC6 | AC6-C8 Points of A spent on B, A returned, then B cancelled | BOOK-US-005-056 | P1 | Three rules meet with no stated winner | low (Q4) | no duplicates found |
| AC6 | AC6-C9 Delivery signalled twice earns once | BOOK-US-005-057 | P1 | Duplicate events double the points | low (Q19) | no duplicates found |
| AC6 | AC6-C10 Partial return: earned points reduced | BOOK-US-005-058 | P1 | Frequent case with no rule | low (Q11) | no duplicates found |
| AC7 | AC7-C1 Downgrade keeps the points already earned | BOOK-US-005-015 | P1 | Retroactive loss for the member | normal | no duplicates found |
| AC7 | AC7-C2 After a downgrade, new orders earn at the new rate | BOOK-US-005-016 | P2 | Old rate would keep overpaying | normal | no duplicates found |
| AC7 | AC7-C3 Return after a downgrade removes the points originally credited | BOOK-US-005-017 | P1 | Recalculating at the new rate leaves undue points | low (Q18) | no duplicates found |
| AC7 | AC7-C4 Downgrade caused by a return: other orders keep their points | BOOK-US-005-018 | P2 | Depends on how AC7 applies to this cause | low (Q18) | no duplicates found |
| AC8 | AC8-C1 Earning recorded with timestamp and resulting balance | BOOK-US-005-059 | P2 | Evidence in a dispute | normal | no duplicates found |
| AC8 | AC8-C2 Redemption recorded with timestamp and resulting balance | BOOK-US-005-060 | P2 | Evidence in a dispute | normal | no duplicates found |
| AC8 | AC8-C3 Expiry recorded with timestamp and resulting balance | BOOK-US-005-061 | P1 | Automatic movement, often forgotten in the history | normal | no duplicates found |
| AC8 | AC8-C4 Reversal recorded with timestamp and resulting balance | BOOK-US-005-062 | P2 | Evidence in a dispute | normal | no duplicates found |
| AC8 | AC8-C5 Return of redeemed points recorded, and its type | BOOK-US-005-063 | P1 | Type not stated | low (Q13) | no duplicates found |
| AC8 | AC8-C6 Each balance equals the previous one plus the movement | BOOK-US-005-064 | P1 | Detects any missing or wrong record | normal | no duplicates found |
| AC8 | AC8-C7 Another member's history is not accessible [req-neg] | BOOK-US-005-065 | P1 | Private purchase data | low (Q12) | no duplicates found |
| AC8 | AC8-C8 Earning of 0 points: recorded or not | none: deferred, P3, not requested | P3 | No effect on the balance | low (Q13) | no duplicates found |
| AC1, AC4, AC5 | Journey: AC1-C1, AC4-C1, AC5-C1 | BOOK-US-005-026 | P1 | End-to-end check of earning, redemption and return | normal | no duplicates found |

Duplicate scan: the project held no `.feature` file before this run.

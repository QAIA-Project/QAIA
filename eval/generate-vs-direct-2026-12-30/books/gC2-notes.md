---
stepsCompleted: []
lastStep: 02-understanding
lastSaved: 2026-12-30
status: unconfirmed
---
# US-005 — understanding (`unconfirmed`)

Knowledge base absent: analysis rests on the source alone.

## Reformulation

Members of a shop collect points when their orders are delivered, at a rate that depends on their tier, and spend them at checkout as a discount limited to half of the eligible amount. Each batch of points ("lot") lives 12 months from its own earning date, and the oldest lot is spent first. Cancelling an order gives redeemed points back with their original expiry. Everything is journaled with the resulting balance. The main risk is monetary: points are worth money, so a wrong rounding, cap, expiry or reversal either costs the shop or takes value away from a member, and the journal is what settles the dispute.

## Questions for the product owner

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

No human answered (simulated gate). For `[open]` items the proposal is only what the `@low-confidence` scenario asserts until someone decides.

### Pass 1 — highest impact

| ID | AC | Question | Why it matters | Proposed answer | Status |
|---|---|---|---|---|---|
| Q1 | AC1, AC2 | Is the amount multiplied by the tier rate before rounding down, or rounded down first and again after? | €33.50 at silver gives 50 points or 49 | Multiply, then round down once | [open] |
| Q2 | AC1, AC4 | Is the eligible amount used for earning taken before or after the points discount (and other discounts)? | €100 order with €20 of points earns 100 or 80 | After the points discount | [open] |
| Q3 | AC2 | What counts as "spent in 12 months": eligible amounts or totals paid, delivered orders only, rolling window or calendar year? | Decides who is silver or gold | Eligible amount of delivered orders, rolling 12 months | [open] |
| Q4 | AC2, AC7 | Which tier applies to an order: the one at placement or at delivery? Does the order that crosses the threshold already benefit? | Changes the multiplier on the order | Tier held just before delivery; the crossing order does not benefit | [open] |
| Q5 | AC6 | A delivered order is returned after its points were spent: does the balance go negative, stop at zero, or is the refund reduced? | Direct loss or an impossible balance | Full reversal, balance may go negative | [open] |
| Q6 | AC5, AC6 | AC5 restores redeemed points for a *cancelled* order. What about a *returned* order, or a partial return? | Member loses or keeps the value of the points | Full return restores them like a cancellation; a partial return reverses the earning of the returned items only | [open] |
| Q7 | AC3, AC5, AC8 | Redeemed points are refunded after their original expiry date: lost, or usable for a grace period? | AC5 applied literally returns points that are already dead | Returned then expired at once, both journaled | [open] |
| Q8 | AC4 | Can any whole number of points be redeemed (150 = €1.50) or only multiples of 100? How is a cap that falls on a fraction of a cent rounded? Are zero, negative or decimal quantities refused? | Accepts or refuses most real redemptions | Any whole number from 1; anything else refused; cap rounded down to the point | [open] |
| Q9 | AC4 | A request above the 50 % cap: refused, or reduced to the cap? | Two opposite expected results | Refused, no points consumed | [open] |
| Q10 | AC3 | On the 12-month date itself, are the points still usable? In which timezone, from which event (delivery?), and what about 29 February? | One-day error on every lot | Earned at delivery; usable up to the day before the anniversary, expired from its start, shop timezone; 29 February expires 1 March | [open] |

### Pass 2 — remaining points

| ID | AC | Question | Why it matters | Proposed answer | Status |
|---|---|---|---|---|---|
| Q11 | AC1, AC4 | Can a guest or non-member earn or redeem? The story says "shopper", the ACs "member". Can someone redeem another member's points? | Unstated access boundary | No to all three | [open] |
| Q12 | AC4 | When are points actually consumed: when applied in the basket or when the order is confirmed? Same points in two simultaneous checkouts, or one checkout submitted twice? | Points locked by an abandoned basket, or spent twice | Consumed at confirmation; the second checkout is refused; a double submission counts once | [assumption] |
| Q13 | AC4 | Two lots earned on the same date: which is consumed first? | "Oldest" does not decide | Smallest order reference first; same expiry, so no loss for the member | [assumption] |
| Q14 | AC8 | One journal entry per operation or per lot touched? Is a refund of points a "reversal"? | Expected journal content | One entry per operation; the refund is a reversal | [assumption] |
| Q15 | AC6 | Are provisional points shown before delivery, and where? | AC6 implies it without requiring it | Shown as pending, separate from the balance | [assumption] |

Counts: 11 open, 4 assumptions, 0 answered.

### Read literally from the source, no question raised
- "from €500" and "from €2000" are inclusive bounds (AC2).
- "capped at 50 %" allows exactly 50 % (AC4).
- Points not yet delivered are not earned, so not redeemable (AC6).
- Redeeming more than the balance is refused: mechanically forced, points that do not exist cannot be consumed.

### Category sweep
- Undefined terms and units: Q2, Q3, Q11
- Durations and reference clock: Q3, Q10
- Contradictions: Q7 (AC3/AC5); AC5 versus AC6 on returns, Q6; knowledge base absent
- Missing behaviour (errors, empty states, concurrency, permissions): Q5, Q9, Q11, Q12
- Data rules (format, rounding, limits, uniqueness): Q1, Q8, Q13, Q14. The timestamp format is unspecified: no scenario asserts one.

## Adversarial pass (by AC type)

- **State machine (AC5, AC6, order and lot lifecycles)** — re-entrance: a refunded lot can be redeemed again then refunded again, original expiry must hold through the chain (AC5, literal). Terminal states: an expired lot cannot be revived, Q7. Forbidden: earning twice on a repeated `delivered` event; "1 point per €1" leaves one earning per order.
- **Auth / permissions (AC1, AC4)** — guest access, Q11. Tokens: not applicable, none in this US.
- **Sorting (AC4)** — tie-break on equal earning dates, Q13. Pagination: not applicable, no list described.
- **Thresholds / quantities (AC1, AC2, AC3, AC4)** — bounds of tiers and cap read literally; rounding Q1, Q8; clock Q3, Q10.
- **Journal (AC8)** — granularity Q14.

## Cross-AC interaction pass

| Pair | Interaction | Outcome |
|---|---|---|
| AC1 × AC2 | multiplier and rounding | Q1 [open] |
| AC1 × AC4 | earning on an order paid partly in points | Q2 [open] |
| AC2 × AC6 | a returned order lowers the 12-month spend | Q3 [open] |
| AC2 × AC7 | tier change between placement and delivery | Q4 [open] |
| AC3 × AC4 | oldest-first with an expired lot: skip it | covered |
| AC3 × AC5 | refund after original expiry | Q7 [open] |
| AC3 × AC7 | downgrade does not alter the expiry of earned lots | covered (AC3, AC7 literal) |
| AC4 × AC5 | redemption over several lots, then cancel: each keeps its own expiry | covered |
| AC4 × AC6 | reversal of points already spent | Q5 [open] |
| AC5 × AC6 | returned order paid with points | Q6 [open] |
| AC8 × AC3–AC6 | each event leaves an entry and the right balance | covered, granularity Q14 [assumption] |

## Triple-AC contradiction pass

- **AC3 × AC5 × AC8** — a refund restores a lot whose expiry has passed, that lot must be expired, and both must be journaled with a balance. Undecided: Q7.
- **AC4 × AC6 × AC8** — points spent, then the order that earned them is returned: the journal needs a resulting balance that no AC defines. Undecided: Q5.
- **Protected state × scoping × anti-disclosure** — not applicable, no disclosure rule in this US.

## Knowledge capture
No answer was given, so no reusable rule to offer.


---

---
stepsCompleted: []
lastStep: 05-testbook
lastSaved: 2026-12-30
status: pending-validation
---
# US-005 — Loyalty points earning & redemption: synthesis

- **Date**: 2026-12-30
- **Scenarios**: 56 scenarios, 78 executable cases (each `Examples` row counts as one)
- **Cases by priority**: 54 P1, 23 P2, 0 P3, plus the `@smoke` journey
- **Level**: all `@e2e`, the source describes no API
- **Required-negative coverage**: 8 of 8
- **Negative ratio**: 10 of 77 cases (13%), a signal, not a threshold
- **Boundary coverage**: 12 scenarios, 23 cases
- **Low confidence**: 26 scenarios (28 cases)
- **Questions**: 11 open, 4 assumptions, 0 answered
- **Knowledge base absent**: vocabulary was unified within the book only

**Why the negative ratio is low.** AC1, AC2, AC5, AC7 and AC8 describe calculations, restorations and records: they have nothing to refuse. Refusals are in AC4 (cap, balance, quantity, access, concurrency), AC3 (expired points) and AC6 (points not yet earned).

## To decide first

**No human validated any step of this run.** The priorities are not fit for a production go/no-go.

### Questions

Every "proposed answer" below is what the low-confidence scenarios currently assert.

| ID | AC | Question | Why it matters | Proposed answer | Status |
|---|---|---|---|---|---|
| Q1 | AC1, AC2 | Is the amount multiplied by the tier rate before rounding down, or rounded down first and again after? | €33.50 at silver gives 50 points or 49 | Multiply, then round down once | [open] |
| Q2 | AC1, AC4 | Is the eligible amount used for earning taken before or after the points discount (and other discounts)? | €100 order with €20 of points earns 100 or 80 | After the points discount | [open] |
| Q3 | AC2 | What counts as "spent in 12 months": eligible amounts or totals paid, delivered orders only, rolling window or calendar year? | Decides who is silver or gold | Eligible amount of delivered orders, rolling 12 months | [open] |
| Q4 | AC2, AC7 | Which tier applies to an order: the one at placement or at delivery? Does the order that crosses the threshold already benefit? | Changes the multiplier on the order | Tier held just before delivery; the crossing order does not benefit | [open] |
| Q5 | AC6 | A delivered order is returned after its points were spent: does the balance go negative, stop at zero, or is the refund reduced? | Direct loss or an impossible balance | Full reversal, balance may go negative | [open] |
| Q6 | AC5, AC6 | AC5 restores redeemed points for a *cancelled* order. What about a *returned* order, or a partial return? | Member loses or keeps the value of the points | Full return restores them like a cancellation; a partial return reverses the earning of the returned items only | [open] |
| Q7 | AC3, AC5, AC8 | Redeemed points are refunded after their original expiry date: lost, or usable for a grace period? | AC5 applied literally returns points that are already dead | Returned then expired at once, both journaled | [open] |
| Q8 | AC4 | Can any whole number of points be redeemed (150 = €1.50) or only multiples of 100? How is a cap that falls on a fraction of a cent rounded? Are zero, negative or decimal quantities refused? | Accepts or refuses most real redemptions | Any whole number from 1; anything else refused; cap rounded down to the point | [open] |
| Q9 | AC4 | A request above the 50 % cap: refused, or reduced to the cap? | Two opposite expected results | Refused, no points consumed | [open] |
| Q10 | AC3 | On the 12-month date itself, are the points still usable? In which timezone, from which event (delivery?), and what about 29 February? | One-day error on every lot | Earned at delivery; usable up to the day before the anniversary, expired from its start, shop timezone; 29 February expires 1 March | [open] |
| Q11 | AC1, AC4 | Can a guest or non-member earn or redeem? The story says "shopper", the ACs "member". Can someone redeem another member's points? | Unstated access boundary | No to all three | [open] |
| Q12 | AC4 | When are points actually consumed: when applied in the basket or when the order is confirmed? Same points in two simultaneous checkouts, or one checkout submitted twice? | Points locked by an abandoned basket, or spent twice | Consumed at confirmation; the second checkout is refused; a double submission counts once | [assumption] |
| Q13 | AC4 | Two lots earned on the same date: which is consumed first? | "Oldest" does not decide | Smallest order reference first; same expiry, so no loss for the member | [assumption] |
| Q14 | AC8 | One journal entry per operation or per lot touched? Is a refund of points a "reversal"? | Expected journal content | One entry per operation; the refund is a reversal | [assumption] |
| Q15 | AC6 | Are provisional points shown before delivery, and where? | AC6 implies it without requiring it | Shown as pending, separate from the balance | [assumption] |

### Gates passed without a human (simulated)

| ID | Pending | Checkpoint |
|---|---|---|
| SIM-1 | US-ID `US-005` taken from the source title | 00-source.md |
| SIM-2 | Document and version not confirmed | 00-source.md |
| SIM-3 | Extraction not confirmed | 01-extraction.md |
| SIM-4 | 15 questions put, none answered; proposals applied | 02-understanding.md |
| SIM-5 | AC → technique map and test levels not approved | 03-design.md |
| SIM-6 | ISO 8601 oracle proposed, not applied | 03-design.md |
| SIM-7 | Risk scores proposed but not arbitrated | 04-priorities.md |
| SIM-8 | Scope P1 + P2 applied by default; AC4-C7 and AC7-C4 (P3) deferred | 04-priorities.md |
| SIM-9 | Duplicate scan result (none found) not confirmed | journey.md |
| SIM-10 | Synthesis not reviewed | journey.md |

### Priorities to arbitrate

All of them. The 34 P1 conditions come first, then the two deferred P3 conditions: AC4-C7 (redeeming the whole balance) and AC7-C4 (expiry unchanged by a downgrade). One rationale per condition is in [coverage-matrix.md](coverage-matrix.md).

## Review order

### 1. Low confidence

- `BOOK-US-005-003` An order partly paid with points earns on the amount left after the points discount (Q2)
- `BOOK-US-005-011` The multiplier is applied before rounding down (Q1)
- `BOOK-US-005-015` The order that crosses a threshold earns at the previous tier (Q4)
- `BOOK-US-005-020` Points are expired on the 12-month date itself (Q10)
- `BOOK-US-005-027` A redemption above 50 % of the eligible amount is refused (Q9)
- `BOOK-US-005-034` An invalid quantity of points is refused (Q8)
- `BOOK-US-005-036` A member cannot redeem another member's points (Q11)
- `BOOK-US-005-038` The same points cannot be spent in two simultaneous checkouts (Q12)
- `BOOK-US-005-039` A confirmation submitted twice consumes the points once (Q12)
- `BOOK-US-005-045` Points refunded after their original expiry date are not usable (Q7)
- `BOOK-US-005-047` A returned order restores the redeemed points (Q6)
- `BOOK-US-005-051` A return after the points were spent makes the balance negative (Q5)
- `BOOK-US-005-052` A partial return removes the points of the returned items only (Q6)
- `BOOK-US-005-004` A guest order earns no points (Q11)
- `BOOK-US-005-013` Spend from the previous calendar year counts while it is under 12 months old (Q3)
- `BOOK-US-005-014` Shipping does not count towards the tier (Q3)
- `BOOK-US-005-018` An order placed before a downgrade and delivered after it earns at the new tier (Q4)
- `BOOK-US-005-023` Points earned on 29 February are still usable on 28 February of the next year (Q10)
- `BOOK-US-005-032` A quantity that is not a multiple of 100 can be redeemed (Q8)
- `BOOK-US-005-033` A cap falling on a fraction of a cent is rounded down (Q8)
- `BOOK-US-005-035` A guest cannot redeem points (Q11)
- `BOOK-US-005-037` An abandoned checkout consumes no points (Q12)
- `BOOK-US-005-040` Points earned the same day are consumed in order-reference order (Q13)
- `BOOK-US-005-049` Pending points disappear when the order is cancelled (Q15)
- `BOOK-US-005-054` A refund of redeemed points is recorded as a reversal (Q14)
- `BOOK-US-005-055` A redemption over two earnings is recorded as one entry (Q14)

### 2. P1

- `BOOK-US-005-001` Points are rounded down to the whole euro
- `BOOK-US-005-002` Shipping and taxes earn no points
- `BOOK-US-005-005` Delivery credits the points of the order
- `BOOK-US-005-006` An order that is not delivered yet credits no points
- `BOOK-US-005-007` A delivery reported twice credits the points once
- `BOOK-US-005-008` The tier multiplier applies to the earned points
- `BOOK-US-005-009` The tier follows the amount spent in 12 months
- `BOOK-US-005-019` Points are usable until 12 months after they are earned
- `BOOK-US-005-021` Each earning expires on its own date
- `BOOK-US-005-024` Expired points cannot be redeemed
- `BOOK-US-005-026` A redemption up to 50 % of the eligible amount is accepted
- `BOOK-US-005-028` Shipping and taxes do not raise the redemption cap
- `BOOK-US-005-029` The oldest points are consumed first
- `BOOK-US-005-031` A redemption above the balance is refused
- `BOOK-US-005-041` Points of an undelivered order cannot be redeemed
- `BOOK-US-005-042` A member earns points on one order and spends them on the next
- `BOOK-US-005-043` A cancelled order returns the redeemed points with their original expiry date
- `BOOK-US-005-044` Points redeemed from two earnings each recover their own expiry date
- `BOOK-US-005-050` A returned order loses the points it earned
- `BOOK-US-005-053` Every points operation is recorded with its timestamp and resulting balance
- `BOOK-US-005-056` The last recorded balance matches the account balance

### 3. P2

- `BOOK-US-005-010` A half point produced by the multiplier is rounded down
- `BOOK-US-005-012` Spend older than 12 months does not count towards the tier
- `BOOK-US-005-016` A downgrade keeps the points earned at the higher multiplier
- `BOOK-US-005-017` An order placed after a downgrade earns at the new tier
- `BOOK-US-005-022` The 12 months run from delivery, not from the order date
- `BOOK-US-005-025` 100 points are worth €1
- `BOOK-US-005-030` Expired points are skipped when the oldest points are consumed
- `BOOK-US-005-046` A second redemption and cancellation does not move the expiry date
- `BOOK-US-005-048` An order cancelled before delivery earns no points

## By technique

| Technique | ACs | Scenarios | Cases | Justification |
|---|---|---|---|---|
| boundary | AC1, AC2, AC3, AC4 | 12 | 23 | Rounding, tier thresholds, cap, balance and expiry are limits |
| ep | AC1, AC2, AC3, AC4, AC6, AC8 | 16 | 23 | Excluded amounts, user kinds, lots and operation types form classes |
| decision-table | AC1, AC2 | 2 | 4 | Tier × multiplier; points discount × earning base |
| state-transition | AC2, AC3, AC4, AC5, AC6, AC7 | 19 | 19 | Orders, lots and tiers change state |
| error-guessing | AC4, AC6, AC8 | 5 | 5 | Duplicate events, concurrency, misuse, balance drift |
| domain-testing | AC4 | 1 | 3 | The cap depends jointly on goods, shipping and taxes |
| scenario-based | AC1, AC4 | 1 | 1 | One journey, `@smoke` |

No standard was used as an oracle: ISO 8601 was proposed for the expiry dates and not applied, since nobody confirmed it.

## Out-of-slice dependencies

The book is complete for this story only. These points belong to other stories, none of which is named in the source:

- Order lifecycle: statuses other than `delivered`, cancellation after delivery, delivery after cancellation
- Enrolment: who is a member, and since when
- Pricing: other discounts and vouchers in the eligible amount (Q2)

## Known gaps

- How a member reads the points history (screen, sorting, filters) is not described: AC8 is tested on content only.
- Configurable rates, caps or thresholds are not mentioned; the values of the ACs are taken as fixed.
- Enforcing the cap and the balance on direct requests cannot be designed without an API specification.
- The timezone and time of day of the expiry (Q10) have no scenario of their own.
- Q7 also proposes to record both the refund and the expiry; only the balance is tested.

## Coverage

See [coverage-matrix.md](coverage-matrix.md).


---

---
stepsCompleted: []
lastStep: 05-testbook
lastSaved: 2026-12-30
status: pending-validation
---
# US-005 — coverage matrix

8 of 8 ACs covered. 56 of 58 conditions covered, 2 deferred (P3). Required-negative: 8 of 8. Priorities are proposed but not arbitrated.

| AC | Condition | Behaviour | Scenario | Priority | Rationale | Confidence | Required-negative | Reuse notes |
|---|---|---|---|---|---|---|---|---|
| AC1 | AC1-C1 | Whole and fractional eligible amounts: 0.99 / 1.00 / 33.00 / 33.01 / 33.99 | BOOK-US-005-001 | P1 | Applies to every order; rounding error accumulates | normal | — | no duplicates found |
| AC1 | AC1-C2 | Shipping, and taxes, do not earn points | BOOK-US-005-002 | P1 | Wrong base overpays points on every order | normal | — | no duplicates found |
| AC1 | AC1-C3 | Earning on an order partly paid with points | BOOK-US-005-003 | P1 | Points earned on points; rule undecided | low (Q2) | — | no duplicates found |
| AC1 | AC1-C4 | A guest order earns nothing | BOOK-US-005-004 | P2 | Unentitled credit, few cases expected; rule undecided | low (Q11) | — | no duplicates found |
| AC2 | AC2-C1 | Multiplier per tier on the same order: ×1, ×1.5, ×2 | BOOK-US-005-008 | P1 | Wrong multiplier affects every silver or gold order | normal | — | no duplicates found |
| AC2 | AC2-C2 | Tier by 12-month spend: 499.99 / 500.00 / 500.01 / 1999.99 / 2000.00 / 2000.01 | BOOK-US-005-009 | P1 | Threshold error puts members in the wrong tier | normal | — | no duplicates found |
| AC2 | AC2-C3 | A half point produced by the multiplier is rounded down (€33.00 silver) | BOOK-US-005-010 | P2 | One point per order at most, new calculation | normal | — | no duplicates found |
| AC2 | AC2-C4 | Order of multiplication and rounding (€33.50 silver) | BOOK-US-005-011 | P1 | Two plausible formulas give different points | low (Q1) | — | no duplicates found |
| AC2 | AC2-C5 | Spend older than 12 months is ignored | BOOK-US-005-012 | P2 | Tier kept without entitlement | normal | — | no duplicates found |
| AC2 | AC2-C6 | Rolling window: spend from the previous calendar year, under 12 months old, counts | BOOK-US-005-013 | P2 | Tier lost at new year; rule undecided | low (Q3) | — | no duplicates found |
| AC2 | AC2-C7 | Shipping does not count as spend | BOOK-US-005-014 | P2 | Tier reached early; rule undecided | low (Q3) | — | no duplicates found |
| AC2 | AC2-C8 | The order that crosses the threshold uses the previous tier | BOOK-US-005-015 | P1 | Order of tier update and credit is easy to get wrong; rule undecided | low (Q4) | — | no duplicates found |
| AC3 | AC3-C1 | Day before the 12-month date: usable; day after: expired | BOOK-US-005-019 | P1 | Member loses points early or shop honours dead ones | normal | — | no duplicates found |
| AC3 | AC3-C2 | On the 12-month date itself | BOOK-US-005-020 | P1 | One-day error on every lot; rule undecided | low (Q10) | — | no duplicates found |
| AC3 | AC3-C3 | Two lots expire independently, a new earning does not extend the old one | BOOK-US-005-021 | P1 | Account-wide expiry would wipe valid points | normal | — | no duplicates found |
| AC3 | AC3-C4 | The 12 months run from delivery, not from the order date | BOOK-US-005-022 | P2 | Points lost by the delivery delay | normal | — | no duplicates found |
| AC3 | AC3-C5 | Lot earned on 29 February | BOOK-US-005-023 | P2 | Rare date, one day at stake; rule undecided | low (Q10) | — | no duplicates found |
| AC3 | AC3-C6 | Redeeming expired points is refused | BOOK-US-005-024 | P1 | Dead points turned into money | normal | yes | no duplicates found |
| AC4 | AC4-C1 | 100 points = €1 | BOOK-US-005-025 | P2 | Core conversion, simple arithmetic | normal | — | no duplicates found |
| AC4 | AC4-C2 | Cap at 50 %: just below and exactly at the cap are accepted | BOOK-US-005-026 | P1 | Legitimate redemption blocked at the limit | normal | — | no duplicates found |
| AC4 | AC4-C3 | A request one point above the cap is refused | BOOK-US-005-027 | P1 | Discount beyond the limit is a direct loss; behaviour undecided | low (Q9) | yes | no duplicates found |
| AC4 | AC4-C4 | The cap ignores shipping and taxes | BOOK-US-005-028 | P1 | Cap on the wrong base over-discounts | normal | — | no duplicates found |
| AC4 | AC4-C5 | Oldest lot consumed first, across two lots | BOOK-US-005-029 | P1 | Wrong lot consumed makes members lose points | normal | — | no duplicates found |
| AC4 | AC4-C6 | An expired lot is skipped by the oldest-first rule | BOOK-US-005-030 | P2 | Interaction between expiry and consumption | normal | — | no duplicates found |
| AC4 | AC4-C7 | Whole balance accepted | — | P3 | Simple limit, close to AC4-C8 | deferred, P3, not requested | — | no duplicates found |
| AC4 | AC4-C8 | One point more than the balance is refused | BOOK-US-005-031 | P1 | Discount given for points that do not exist | normal | yes | no duplicates found |
| AC4 | AC4-C9 | A quantity that is not a multiple of 100 | BOOK-US-005-032 | P2 | Many real balances are not multiples of 100; rule undecided | low (Q8) | — | no duplicates found |
| AC4 | AC4-C10 | Cap falling on a fraction of a cent (€25.55) | BOOK-US-005-033 | P2 | One cent at stake; rounding undecided | low (Q8) | — | no duplicates found |
| AC4 | AC4-C11 | Zero, negative and decimal quantities are refused | BOOK-US-005-034 | P1 | A negative quantity could create points | low (Q8) | yes | no duplicates found |
| AC4 | AC4-C12 | A guest cannot redeem | BOOK-US-005-035 | P2 | Access boundary not stated | low (Q11) | yes | no duplicates found |
| AC4 | AC4-C13 | Another member's points cannot be redeemed | BOOK-US-005-036 | P1 | Theft of value from another member | low (Q11) | yes | no duplicates found |
| AC4 | AC4-C14 | An abandoned checkout consumes nothing | BOOK-US-005-037 | P2 | Points locked without a purchase | low (Q12) | — | no duplicates found |
| AC4 | AC4-C15 | Two simultaneous checkouts cannot spend the same points | BOOK-US-005-038 | P1 | Concurrency: same points spent twice | low (Q12) | yes | no duplicates found |
| AC4 | AC4-C16 | A double submission consumes the points once | BOOK-US-005-039 | P1 | Member charged twice in points | low (Q12) | — | no duplicates found |
| AC4 | AC4-C17 | Two lots earned the same day | BOOK-US-005-040 | P2 | No value at stake, order undecided | low (Q13) | — | no duplicates found |
| AC5 | AC5-C1 | Cancellation returns the points with their original expiry | BOOK-US-005-043 | P1 | Member loses points, or gains lifetime | normal | — | no duplicates found |
| AC5 | AC5-C2 | Points from two lots each recover their own expiry | BOOK-US-005-044 | P1 | Per-lot memory through a refund is easy to lose | normal | — | no duplicates found |
| AC5 | AC5-C3 | Refund after the original expiry | BOOK-US-005-045 | P1 | Literal rule returns dead points; undecided | low (Q7) | — | no duplicates found |
| AC5 | AC5-C4 | Redeem, cancel, redeem, cancel: the expiry never moves | BOOK-US-005-046 | P2 | Repeated cycle could extend points for ever | normal | — | no duplicates found |
| AC5 | AC5-C5 | A returned order restores the redeemed points | BOOK-US-005-047 | P1 | Value lost or kept on a return; rule undecided | low (Q6) | — | no duplicates found |
| AC6 | AC6-C1 | Delivery credits the points | BOOK-US-005-005 | P1 | Core promise of the programme | normal | — | no duplicates found |
| AC6 | AC6-C2 | An undelivered order credits nothing | BOOK-US-005-006 | P1 | Points granted before entitlement | normal | — | no duplicates found |
| AC6 | AC6-C3 | An order cancelled before delivery earns nothing | BOOK-US-005-048 | P2 | Nothing was credited yet, simple case | normal | — | no duplicates found |
| AC6 | AC6-C4 | Provisional points disappear on cancellation | BOOK-US-005-049 | P2 | Misleading display and complaints | low (Q15) | — | no duplicates found |
| AC6 | AC6-C5 | A returned order loses the points it earned | BOOK-US-005-050 | P1 | Free points through buy and return | normal | — | no duplicates found |
| AC6 | AC6-C6 | Return after the points were spent | BOOK-US-005-051 | P1 | Buy, spend, return: direct loss; rule undecided | low (Q5) | — | no duplicates found |
| AC6 | AC6-C7 | Points of an undelivered order cannot be redeemed | BOOK-US-005-041 | P1 | Points spent before they exist | normal | yes | no duplicates found |
| AC6 | AC6-C8 | A delivery reported twice earns once | BOOK-US-005-007 | P1 | Duplicate events are a common fault, double credit | normal | — | no duplicates found |
| AC6 | AC6-C9 | A partial return | BOOK-US-005-052 | P1 | Common case in retail, not addressed by the source | low (Q6) | — | no duplicates found |
| AC7 | AC7-C1 | A downgrade leaves the balance unchanged | BOOK-US-005-016 | P2 | Members lose what they earned | normal | — | no duplicates found |
| AC7 | AC7-C2 | The next order uses the new tier | BOOK-US-005-017 | P2 | Overpaid points after a downgrade | normal | — | no duplicates found |
| AC7 | AC7-C3 | Order placed before the downgrade, delivered after | BOOK-US-005-018 | P2 | Limited to orders in transit; rule undecided | low (Q4) | — | no duplicates found |
| AC7 | AC7-C4 | A downgrade does not change the expiry of earned points | — | P3 | Separate data, unlikely side effect | deferred, P3, not requested | — | no duplicates found |
| AC8 | AC8-C1 | Earning, redemption, expiry and reversal each leave an entry with timestamp and balance | BOOK-US-005-053 | P1 | The history is the evidence in a dispute | normal | — | no duplicates found |
| AC8 | AC8-C2 | A refund of redeemed points is journaled as a reversal | BOOK-US-005-054 | P2 | Unexplained credit in the history | low (Q14) | — | no duplicates found |
| AC8 | AC8-C3 | One entry for a redemption over two lots | BOOK-US-005-055 | P2 | Readability only; granularity undecided | low (Q14) | — | no duplicates found |
| AC8 | AC8-C4 | The balance of the last entry equals the account balance after several operations | BOOK-US-005-056 | P1 | Balance and history drifting apart cannot be explained | normal | — | no duplicates found |
| AC1, AC4 | ALL-C1 | Journey: earn on one order, spend on the next | BOOK-US-005-042 | P1 | If the journey breaks, the programme is unusable | normal | — | no duplicates found |

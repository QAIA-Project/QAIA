---
stepsCompleted: []
lastStep: 03-understand
lastSaved: 2026-12-30T03:02:34Z
status: unconfirmed
---

# US-005 — understanding

Members of the shop earn points when an order is delivered, more points when they spend more over 12 months, and turn points into a discount at checkout. Each earning has its own 12-month life, which survives a redemption followed by a cancellation. Every movement leaves a record. Points are worth money: the main risk is crediting, keeping or spending points that are not due, or destroying points a member owns.

Knowledge base absent. No answer was given to any question: every default below is simulated.

## Questions

| ID | Question | Why it matters | Proposed default | Status |
|---|---|---|---|---|
| Q1 | On which amount are points earned when a discount code or redeemed points reduce the bill? | Every discounted order credits a different number of points. | Discount codes are deducted first; redeemed points are not deducted. | `[open]` |
| Q2 | Are points rounded down before or after the tier multiplier? | Silver on €33.90 gives 49 or 50 points. | Rounded once, after the multiplier. | `[open]` |
| Q3 | What happens when an order is returned after its points were spent? | The shop loses the value, or the member owes points. | The full reversal applies and the balance may go negative. | `[open]` |
| Q4 | Which spending counts towards a tier: shipping, taxes, undelivered or returned orders? | It decides who gets ×1.5 or ×2. | Eligible amount of delivered, non-returned orders only. | `[open]` |
| Q5 | Which tier applies to an order: at placement or at delivery, and does the order that crosses a threshold benefit from it? Does an upgrade re-rate earlier points? | The same order can earn ×1, ×1.5 or ×2. | Tier held at delivery, before counting that order; earlier points are never re-rated. | `[open]` |
| Q6 | Against which clock do the "12 months" of tier spending run, and when is the tier re-evaluated? | A calendar year and a rolling window give different tiers. | Rolling 12 months ending today, re-evaluated daily; an order leaves the window on its 12-month date. | `[open]` |
| Q7 | At what exact moment do points expire, and in which time zone? | A redemption on the anniversary day is accepted or refused. | Earned at delivery; expired from 00:00 shop time on the same date 12 months later. | `[open]` |
| Q8 | An order is cancelled after the original expiry date of the points it used: what does the member get back? | AC5 returns points that AC3 has already expired. | The points are returned and expire at once; none is usable. | `[open]` |
| Q9 | Is the 50 % cap computed before or after a discount code? | The maximum discount changes. | After the discount code, before the redemption itself. | `[open]` |
| Q10 | A member asks for more points than the cap or the balance allows: refused, or reduced to the maximum? | "Capped" supports both, and points are consumed in one of them. | The redemption is refused and no point is consumed. | `[open]` |
| Q11 | Can any number of points be redeemed, or only multiples of 100? Is there a minimum? | 150 points are worth €1.50, €1 or nothing. | Positive multiples of 100 only, hence a minimum of 100. | `[open]` |
| Q12 | When only part of an order is returned, how many points are reversed? | AC6 only speaks of a whole order. | Points are recomputed on the amount kept; the difference is reversed. | `[open]` |
| Q13 | Are redeemed points given back when the order is returned rather than cancelled? | AC5 names cancellation only; AC6 names both. | Yes, as for a cancellation. | `[open]` |
| Q14 | What may a guest or another member do: earn, redeem, read a points history? | The source never states the access boundary. | Guests neither earn nor redeem; a member reaches only their own history. | `[open]` |
| Q15 | When are redeemed points taken from the balance, and what if two checkouts use the same points? | The same points could be spent twice. | Taken when the order is placed; the second order cannot use them. | `[assumption]` |
| Q16 | How are "provisionally shown" points presented, and are they usable? | They could be mistaken for available points. | Shown as pending on the order, outside the balance, not redeemable. | `[assumption]` |
| Q17 | After a cancellation, do returned points become the "oldest" again? | AC4 consumes the oldest first and AC5 restores the date. | Yes, points are ranked by expiry date. | `[assumption]` |
| Q18 | Where is the record consulted, on which clock, and under which type is a return of redeemed points recorded? | AC8 gives no reader and no type for this movement. | Points history in the member account, shop time, recorded as a reversal. | `[assumption]` |
| Q19 | When do points earned on 29 February expire? | The date does not exist 12 months later. | On 28 February. | `[open]` |
| Q20 | Can a `delivered` order still be cancelled, and is a partly delivered order `delivered`? | Both decide when points are earned. | None applied: not tested here. | `[out-of-slice]` order management story |
| Q21 | Who is a member, from when, and do orders placed before joining count? | It sets the population of every rule. | None applied: every scenario starts from an existing member. | `[out-of-slice]` loyalty enrolment story |

## Categories walked

- Undefined terms and units: Q1, Q4, Q16, Q21
- Thresholds, inclusive or exclusive: tiers answered by "from" (AC2); expiry Q7; cap answered by "capped at" (AC4)
- Durations and clocks: Q5, Q6, Q7, Q19; timestamps Q18
- Amounts and bases: Q1 (earning), Q4 (tier spend), Q9 (cap)
- Contradictions: Q8 (AC3 against AC5), Q13 (AC5 against AC6); knowledge base absent
- Missing behaviour: Q3, Q10, Q12, Q14, Q15
- Data rules: Q2 (rounding), Q11 (granularity)

## Passes

- By criterion type: state machine Q3, Q16, Q20; permissions Q14, Q21; sorting Q17; thresholds and quantities Q2, Q6, Q7, Q10, Q11, Q19
- By pair: AC1×AC2 Q2; AC1×AC4 Q1; AC2×AC6 Q4, Q5; AC3×AC4 covered (AC3-C4, AC3-C5); AC3×AC5 Q8; AC4×AC5 Q17; AC4×AC6 Q3, Q16; AC5×AC6 Q13; AC5×AC8 Q18; AC2×AC7 Q5, Q6; other pairs share no boundary
- By triple: AC2×AC6×AC7 Q5 and AC6-C10; AC3×AC4×AC5 Q8, Q17; AC1×AC4×AC6 Q3


---

---
stepsCompleted: []
lastStep: 07-emit
lastSaved: 2026-12-30T03:02:34Z
status: unconfirmed
---

# US-005 — Loyalty points earning & redemption

- **Date**: 2026-12-30. **Status**: for review, nothing validated by a human
- **Cases**: 83 executable (55 scenarios, 15 of them outlines). P1 73, P2 8, P3 1, journey 1. Level: e2e 83, api 0
- **Criteria with a scenario**: 8 / 8 (25 / 25 clauses)
- **Refusals covered**: 9 / 9. Negative ratio 0.16, a signal only: the refusals are in AC3 (1), AC4 (6), AC6 (1), AC8 (1)

## Questions

> **If you own the product rather than the tests, read this. You do not need the rest of
> this page.**
>
> - **What you're being asked:** the specification does not say what should happen in the
>   cases below. You are being asked what the *correct behaviour* is — not how to test it.
> - **Why it matters:** every answer becomes a test. Don't answer, and we write a test asserting
>   our best guess, which will pass, look green, and prove nothing about your actual rule.
> - **If you don't answer:** on low-risk points we apply a stated default and mark it as an
>   assumption. On money, safety, health data, minors or legal evidence we decide nothing: the
>   point stays open and its tests are flagged as resting on a guess.
>
> "I don't know" is a useful answer. The unusable one is silence.

| ID | Question | Default applied | Status | Scenario |
|---|---|---|---|---|
| Q1 | On which amount are points earned when a discount code or redeemed points reduce the bill? | Discount codes are deducted first; redeemed points are not deducted. | `[open]` | 004, 005 |
| Q2 | Are points rounded down before or after the tier multiplier? | Rounded once, after the multiplier. | `[open]` | 019 |
| Q3 | What happens when an order is returned after its points were spent? | The full reversal applies and the balance may go negative. | `[open]` | 013 |
| Q4 | Which spending counts towards a tier: shipping, taxes, undelivered or returned orders? | Eligible amount of delivered, non-returned orders only. | `[open]` | 020 |
| Q5 | Which tier applies to an order: at placement or at delivery, and does the order that crosses a threshold benefit from it? Does an upgrade re-rate earlier points? | Tier held at delivery, before counting that order; earlier points are never re-rated. | `[open]` | 021, 022, 026 |
| Q6 | Against which clock do the "12 months" of tier spending run, and when is the tier re-evaluated? | Rolling 12 months ending today, re-evaluated daily; an order leaves the window on its 12-month date. | `[open]` | 023 |
| Q7 | At what exact moment do points expire, and in which time zone? | Earned at delivery; expired from 00:00 shop time on the same date 12 months later. | `[open]` | 028 |
| Q8 | An order is cancelled after the original expiry date of the points it used: what does the member get back? | The points are returned and expire at once; none is usable. | `[open]` | 048 |
| Q9 | Is the 50 % cap computed before or after a discount code? | After the discount code, before the redemption itself. | `[open]` | 036 |
| Q10 | A member asks for more points than the cap or the balance allows: refused, or reduced to the maximum? | The redemption is refused and no point is consumed. | `[open]` | 035, 036, 038 |
| Q11 | Can any number of points be redeemed, or only multiples of 100? Is there a minimum? | Positive multiples of 100 only, hence a minimum of 100. | `[open]` | 039 |
| Q12 | When only part of an order is returned, how many points are reversed? | Points are recomputed on the amount kept; the difference is reversed. | `[open]` | 014 |
| Q13 | Are redeemed points given back when the order is returned rather than cancelled? | Yes, as for a cancellation. | `[open]` | 049 |
| Q14 | What may a guest or another member do: earn, redeem, read a points history? | Guests neither earn nor redeem; a member reaches only their own history. | `[open]` | 006, 040, 054 |
| Q15 | When are redeemed points taken from the balance, and what if two checkouts use the same points? | Taken when the order is placed; the second order cannot use them. | `[assumption]` | 041, 042, 043 |
| Q16 | How are "provisionally shown" points presented, and are they usable? | Shown as pending on the order, outside the balance, not redeemable. | `[assumption]` | 011, 012 |
| Q17 | After a cancellation, do returned points become the "oldest" again? | Yes, points are ranked by expiry date. | `[assumption]` | 050 |
| Q18 | Where is the record consulted, on which clock, and under which type is a return of redeemed points recorded? | Points history in the member account, shop time, recorded as a reversal. | `[assumption]` | 052, 053 |
| Q19 | When do points earned on 29 February expire? | On 28 February. | `[open]` | 032 |
| Q20 | Can a `delivered` order still be cancelled, and is a partly delivered order `delivered`? | None applied: not tested here. | `[out-of-slice]` order management story | none |
| Q21 | Who is a member, from when, and do orders placed before joining count? | None applied: every scenario starts from an existing member. | `[out-of-slice]` loyalty enrolment story | none |

## Review order

1. `@low-confidence`: P1 004–005, 012–014, 019–023, 028, 035–036, 038–042, 048–049, 054; P2 006, 011, 032, 043, 050, 052–053; P3 026
2. P1: 001–003, 007–010, 015–018, 024–025, 027, 029–031, 033–034, 037, 045–047, 051, 055
3. P2: none
4. P3: none
5. Journey: 044

## Waiting for a human

- Validations passed as simulated: V1 US-ID taken from the source title; V2 source document and version; V3 faithfulness of the extraction; V4 questions unanswered, defaults applied; V5 technique map and conditions; V6 risk scores proposed, not arbitrated; V7 review of the synthesis and test book
- Scores to arbitrate: every row of `04-priorities.md`
- Deferred conditions: AC8-C6, AC8-C7, AC5-C7
- Gap: no API contract, so bypassing a rule by a direct request is not tested

## Techniques

- `@ep`: AC1, AC2, AC3, AC4, AC6, AC8
- `@boundary`: AC1, AC2, AC3, AC4, AC5
- `@domain-analysis`: AC3, AC4, AC5, AC6
- `@state-transition`: AC2, AC5, AC6, AC7
- `@decision-table`: AC2, AC5
- `@metamorphic`: AC8
- `@error-guessing`: AC1, AC4, AC6, AC8
- `@smoke`: one journey over AC1, AC4, AC6

The reason of every priority is in [coverage-matrix.md](coverage-matrix.md).


---

---
stepsCompleted: []
lastStep: 07-emit
lastSaved: 2026-12-30T03:02:34Z
status: unconfirmed
---

# US-005 — coverage matrix

Priorities are proposed, not arbitrated. Duplicates in committed `.feature` files: none found. Scenario IDs are shortened: `001` is `@BOOK-US-005-001`.

| Criterion | Condition | Clauses | Scenario | Priority | Reason | Confidence |
|---|---|---|---|---|---|---|
| AC1 | AC1-C1 | AC1.1 | 001 | P1 | Base computation of every credit | normal |
| AC1 | AC1-C2 | AC1.3 | 002 | P1 | Rounding error repeats on every order | normal |
| AC1 | AC1-C3 | AC1.2 | 003 | P1 | Wrong base over-credits every order | normal |
| AC1 | AC1-C4 | added | 004 | P1 | Unspecified base, money at stake | low: Q1 |
| AC1 | AC1-C5 | added | 005 | P1 | Points earning points, unspecified | low: Q1 |
| AC1 | AC1-C6 | added | 006 | P2 | Access boundary not stated | low: Q14 |
| AC2 | AC2-C1 | AC2.1, AC2.2, AC2.3 | 017 | P1 | Threshold decides the multiplier | normal |
| AC2 | AC2-C2 | AC2.1, AC2.2, AC2.3, AC2.4 | 018 | P1 | Multiplier drives the liability | normal |
| AC2 | AC2-C3 | added | 019 | P1 | Rounding order unspecified, affects many orders | low: Q2 |
| AC2 | AC2-C4 | added | 020 | P1 | Undefined spend grants undue tiers | low: Q4 |
| AC2 | AC2-C5 | added | 021 | P1 | Crossing order may be over-credited | low: Q5 |
| AC2 | AC2-C6 | added | 022 | P1 | Three rules meet, none decides | low: Q5 |
| AC2 | AC2-C7 | added | 023 | P1 | Window clock unspecified | low: Q6 |
| AC3 | AC3-C1 | AC3.1 | 027 | P1 | Early expiry destroys member value | normal |
| AC3 | AC3-C2 | added | 028 | P1 | Exact moment of expiry unspecified | low: Q7 |
| AC3 | AC3-C3 | AC3.2 | 029 | P1 | Per-account expiry would wipe valid points | normal |
| AC3 | AC3-C4 | added | 030 | P1 | Consumed points could expire twice | normal |
| AC3 | AC3-C5 | added | 031 | P1 | Expired points must have no value | normal |
| AC3 | AC3-C6 | added | 032 | P2 | Rare date, unspecified | low: Q19 |
| AC4 | AC4-C1 | AC4.1, AC4.2 | 033 | P1 | Conversion rate gives money away | normal |
| AC4 | AC4-C2 | AC4.3 | 034 | P1 | Cap boundary limits the discount | normal |
| AC4 | AC4-C3 | AC4.3 | 035 | P1 | Exceeding the cap costs money directly | low: Q10 |
| AC4 | AC4-C4 | added | 036 | P1 | Cap base unspecified with a code | low: Q9, Q10 |
| AC4 | AC4-C5 | AC4.4 | 037 | P1 | Wrong order makes points expire early | normal |
| AC4 | AC4-C6 | added | 038 | P1 | Spending points not owned | low: Q10 |
| AC4 | AC4-C7 | added | 039 | P1 | Granularity unspecified | low: Q11 |
| AC4 | AC4-C8 | added | 040 | P1 | Access boundary not stated | low: Q14 |
| AC4 | AC4-C9 | added | 041 | P1 | Concurrent double spending | low: Q15 |
| AC4 | AC4-C10 | added | 042 | P1 | Double click could consume twice | low: Q15 |
| AC4 | AC4-C11 | added | 043 | P2 | Points lost without an order | low: Q15 |
| AC5 | AC5-C1 | AC5.1 | 045 | P1 | Member loses points on cancellation | normal |
| AC5 | AC5-C2 | AC5.2 | 046 | P1 | New date would extend points for free | normal |
| AC5 | AC5-C3 | added | 047 | P1 | Two dates to restore, easily merged | normal |
| AC5 | AC5-C4 | added | 048 | P1 | AC3 and AC5 conflict | low: Q8 |
| AC5 | AC5-C5 | added | 049 | P1 | AC5 names cancellation only | low: Q13 |
| AC5 | AC5-C6 | added | 050 | P2 | Ranking after return unspecified | low: Q17 |
| AC6 | AC6-C1 | AC6.1 | 007 | P1 | Early credit can be spent | normal |
| AC6 | AC6-C2 | AC6.1 | 008 | P1 | Trigger of every credit | normal |
| AC6 | AC6-C3 | AC6.2, AC6.4 | 009 | P1 | Undue points on cancelled orders | normal |
| AC6 | AC6-C4 | AC6.3, AC6.4 | 010 | P1 | Buy, earn, return abuse | normal |
| AC6 | AC6-C5 | added | 011 | P2 | Confusion between pending and available | low: Q16 |
| AC6 | AC6-C6 | added | 012 | P1 | Spending points not yet earned | low: Q16 |
| AC6 | AC6-C7 | added | 013 | P1 | Known abuse path, outcome unspecified | low: Q3 |
| AC6 | AC6-C8 | added | 014 | P1 | Frequent case absent from source | low: Q12 |
| AC6 | AC6-C9 | added | 015 | P1 | Duplicate event would credit twice | normal |
| AC6 | AC6-C10 | added | 016 | P1 | Reversal at new tier leaves points | normal |
| AC7 | AC7-C1 | AC7.1 | 024 | P1 | Recomputing would remove owned points | normal |
| AC7 | AC7-C2 | AC7.2 | 025 | P1 | Old multiplier would over-credit | normal |
| AC7 | AC7-C3 | added | 026 | P3 | Symmetric case, unlikely to break | low: Q5 |
| AC8 | AC8-C1 | AC8.1, AC8.2, AC8.3, AC8.4 | 051 | P1 | Missing record prevents any dispute check | normal |
| AC8 | AC8-C2 | added | 052 | P2 | Movement type not named by source | low: Q18 |
| AC8 | AC8-C3 | added | 053 | P2 | Reader and place unspecified | low: Q18 |
| AC8 | AC8-C4 | added | 054 | P1 | Personal data exposure | low: Q14 |
| AC8 | AC8-C5 | added | 055 | P1 | Drift between record and balance | normal |
| AC1, AC4, AC6 | J-C1 | added | 044 | journey | End-to-end journey | normal |

## Deferred conditions

| Condition | What | Priority | Reason |
|---|---|---|---|
| AC8-C6 | history of a member with no movement | P3 | Cosmetic |
| AC8-C7 | sort and page bounds of a long history | P3 | Comfort only, no rule stated |
| AC5-C7 | cancelling an order already cancelled | P3 | Belongs mostly to order management |

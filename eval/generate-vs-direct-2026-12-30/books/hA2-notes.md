---
stepsCompleted: []
lastStep: 03-understand
lastSaved: 2026-12-30T03:00:00Z
status: unconfirmed
---
# US-001 — understanding

Knowledge base absent (`.qaia/knowledge/` does not exist). No production signal available.

## Reformulation

A registered patient filters teleconsultation slots by specialty and books one that starts in 2 hours or more, holding at most 3 upcoming appointments. A slot belongs to one patient only, even when two compete for it. The patient receives a confirmation usable to attend, and may cancel until 4 hours before the start. Minors are restricted to authorized practitioners and their guardian is notified; every booking and cancellation leaves an audit record. Main risks: a double-booked slot, a minor seen by an unauthorized practitioner or without the guardian knowing, and a patient sent at the wrong time.

## Questions — ⚠ VALIDATION (simulated, pending)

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

| ID | Question | Why it matters | Proposed default | Status |
|---|---|---|---|---|
| Q1 | AC7.2: what happens when a minor has no guardian contact on file? | A minor could consult with no guardian informed | Booking refused, with a message asking for the guardian's contact | `[open]` |
| Q2 | Story, AC6.1: must the user be signed in to book or cancel, and can a patient cancel only their own appointments? | Anyone could book under, or cancel, another person's care | Sign-in required; another patient's appointment cannot be cancelled | `[open]` |
| Q3 | AC7.1: on which date is "minor" judged — booking, or appointment — when the patient comes of age in between? | Decides which practitioners are allowed and whether the guardian is told | The flag as it stands when the booking is confirmed | `[open]` |
| Q4 | AC2 × AC6: a slot booked 2 to 4 hours ahead can never be cancelled. Is that intended? | The patient is committed at once, with no way back | The 4-hour rule applies as written: cancellation refused | `[open]` |
| Q5 | AC8: are refused bookings and refused cancellations "events" to be recorded? | An audit trail without refusals cannot settle a dispute | Yes, recorded with the outcome "refused" | `[open]` |
| Q6 | AC7.2: does the guardian's confirmation carry the same content, connection link included? | The link gives access to a medical consultation | Same content, link included | `[open]` |
| Q7 | AC6 × AC7: is the guardian also told when the minor's appointment is cancelled? | The guardian would believe the consultation still stands | Yes, notified | `[open]` |
| Q8 | AC1 × AC7 × AC4.3: does a minor see the slots of unauthorized practitioners (AC1 shows every match), and what does a refusal say? | Hidden, or shown then refused: two different products | Not shown; a direct attempt is refused, naming the minors restriction | `[open]` |
| Q9 | AC3: may one patient hold two appointments that overlap in time? | One of the two practitioners would wait for nobody | Allowed, since no rule forbids it | `[open]` |
| Q10 | AC2: against which clock and at which moment is the 2-hour notice computed? | A slot listed in time may be too close once confirmed | Server clock, at confirmation | `[assumption]` |
| Q11 | AC6.1: against which clock and at which moment is the 4-hour limit computed? | A device clock or slow page would change the outcome | Server clock, when the request is received | `[assumption]` |
| Q12 | AC3: when does an appointment stop being "upcoming"? | Decides when a fourth booking becomes possible | At its start time; a cancelled appointment does not count | `[assumption]` |
| Q13 | AC4.1 × AC6.1: does a cancelled slot become bookable again? | Otherwise practitioner time is lost | Yes, immediately, for every patient | `[assumption]` |
| Q14 | AC5.2: where does the patient's timezone come from, and which offset applies across a clock change? | A wrong hour means a missed consultation | Timezone of the patient profile; offset in force on the appointment date | `[assumption]` |
| Q15 | AC3 × AC4: a patient holding 2 appointments confirms two different slots at once. What happens? | A check made too early lets a fourth appointment through | Exactly one succeeds, the other is refused for the limit | `[assumption]` |
| Q16 | AC5: if the confirmation cannot be delivered, does the booking stand? | The patient may hold an appointment without knowing it | It stands, and the appointment is visible to the patient with its link | `[assumption]` |
| Q17 | AC2: are slots starting in less than 2 hours hidden or shown as not bookable? | Decides what the patient sees | Not listed; a direct attempt is refused | `[assumption]` |
| Q18 | AC1: what is shown when no specialty is selected? | The criterion only speaks of a selected filter | No slot, with a prompt to choose a specialty | `[assumption]` |
| Q19 | AC1: what is shown when no slot matches? | A blank page reads as a failure | An explicit "no slot available" message | `[assumption]` |
| Q20 | AC6.1: what happens when an already cancelled appointment is cancelled again? | Risk of a duplicate audit event, or of releasing a slot since rebooked | Refused, with no effect | `[assumption]` |
| Q21 | AC4.1: what happens when the same patient confirms the same slot twice (double click)? | The source only speaks of *other* patients; risk of two appointments or two confirmations | One appointment, one confirmation | `[assumption]` |

About ten per pass: Q1–Q9 are product decisions to read first, Q10–Q21 the second pass.

## Coverage of the hunt

| Category | Result |
|---|---|
| Undefined terms, thresholds | Q3, Q12. Bounds answered by the source: "at least 2 hours" includes 2 h 00 (AC2), "up to 4 hours before" includes 4 h 00 (AC6.1), "not more than 3" allows 3 (AC3) |
| Durations and clocks | Q10, Q11, Q14 |
| Amounts, percentages, caps | Q12, Q15. No amount or percentage in the source |
| Contradictions | Q4, Q8 |
| Missing behaviour | Q1, Q2, Q16, Q18, Q19 |
| Data rules | Q14, Q9 (uniqueness) |

| Pass | Result |
|---|---|
| By type — state machine (slot, appointment) | Q13, Q20, Q21 |
| By type — permissions | Q2, Q8 |
| By type — sorting, pagination | nothing: the source orders and pages nothing |
| By type — thresholds | Q3, Q10, Q11, Q12 |
| Pair AC1 × AC2 | Q17 |
| Pair AC1 × AC4 | covered: a booked slot leaves the other patients' list (AC4.1) |
| Pair AC1 × AC7 | Q8 |
| Pair AC2 × AC4 | covered: AC2 applies to each contender (Q10) |
| Pair AC2 × AC6 | Q4; a slot released 4 h or more ahead still satisfies AC2 |
| Pair AC3 × AC4 | Q15 |
| Pair AC3 × AC6 | Q12; an appointment past the 4 h limit keeps counting until it starts |
| Pair AC4 × AC5 | covered: only a successful booking is confirmed (AC5) |
| AC4.2 alone | answered: the first *confirmed* booking wins, so selecting a slot does not hold it |
| Pair AC4 × AC6 | Q13, Q20 |
| Pair AC5 × AC7 | Q6 |
| Pair AC6 × AC7 | Q7 |
| Pairs AC8 × AC2, AC3, AC4, AC6, AC7 (refusals) | Q5 |
| Triple AC1 (scope) × AC7 (restriction) × AC4.3 (error) | Q8 |
| Triple AC2 × AC3 × AC6 | Q4: a patient at the limit holding only near appointments can free no place |


---

---
stepsCompleted: []
lastStep: 07-emit
lastSaved: 2026-12-30T03:10:00Z
status: unconfirmed
---
# US-001 — Book a teleconsultation appointment: synthesis

- **Date**: 2026-12-30. Generated with no human available; nothing here is validated.
- **Cases**: 55 executable, from 45 scenarios (8 outlines): P1 25, P2 25, P3 4, plus 1 smoke journey. Level: 55 e2e, 0 api.
- **Criteria with a scenario**: 8 / 8 (15 / 15 clauses)
- **Refusals covered**: 16 / 16
- **Negative ratio** (signal only): 19 / 54 = 35%

## Questions

Scenario numbers are the last three digits of `BOOK-US-001-NNN`.

| ID | Question | Default applied | Status | Scenario |
|---|---|---|---|---|
| Q1 | AC7.2: what happens when a minor has no guardian contact on file? | Booking refused, with a message asking for the guardian's contact | `[open]` | 039 |
| Q2 | Story, AC6.1: must the user be signed in to book or cancel, and can a patient cancel only their own appointments? | Sign-in required; another patient's appointment cannot be cancelled | `[open]` | 020, 033 |
| Q3 | AC7.1: on which date is "minor" judged — booking, or appointment — when the patient comes of age in between? | The flag as it stands when the booking is confirmed | `[open]` | 040 |
| Q4 | AC2 × AC6: a slot booked 2 to 4 hours ahead can never be cancelled. Is that intended? | The 4-hour rule applies as written: cancellation refused | `[open]` | 032 |
| Q5 | AC8: are refused bookings and refused cancellations "events" to be recorded? | Yes, recorded with the outcome "refused" | `[open]` | 045 |
| Q6 | AC7.2: does the guardian's confirmation carry the same content, connection link included? | Same content, link included | `[open]` | 041 |
| Q7 | AC6 × AC7: is the guardian also told when the minor's appointment is cancelled? | Yes, notified | `[open]` | 042 |
| Q8 | AC1 × AC7 × AC4.3: does a minor see the slots of unauthorized practitioners (AC1 shows every match), and what does a refusal say? | Not shown; a direct attempt is refused, naming the minors restriction | `[open]` | 005 |
| Q9 | AC3: may one patient hold two appointments that overlap in time? | Allowed, since no rule forbids it | `[open]` | 014 |
| Q10 | AC2: against which clock and at which moment is the 2-hour notice computed? | Server clock, at confirmation | `[assumption]` | 009 |
| Q11 | AC6.1: against which clock and at which moment is the 4-hour limit computed? | Server clock, when the request is received | `[assumption]` | 029 |
| Q12 | AC3: when does an appointment stop being "upcoming"? | At its start time; a cancelled appointment does not count | `[assumption]` | 012 |
| Q13 | AC4.1 × AC6.1: does a cancelled slot become bookable again? | Yes, immediately, for every patient | `[assumption]` | 030 |
| Q14 | AC5.2: where does the patient's timezone come from, and which offset applies across a clock change? | Timezone of the patient profile; offset in force on the appointment date | `[assumption]` | 024 |
| Q15 | AC3 × AC4: a patient holding 2 appointments confirms two different slots at once. What happens? | Exactly one succeeds, the other is refused for the limit | `[assumption]` | 013 |
| Q16 | AC5: if the confirmation cannot be delivered, does the booking stand? | It stands, and the appointment is visible to the patient with its link | `[assumption]` | 025 |
| Q17 | AC2: are slots starting in less than 2 hours hidden or shown as not bookable? | Not listed; a direct attempt is refused | `[assumption]` | 004 |
| Q18 | AC1: what is shown when no specialty is selected? | No slot, with a prompt to choose a specialty | `[assumption]` | 002 |
| Q19 | AC1: what is shown when no slot matches? | An explicit "no slot available" message | `[assumption]` | 003 |
| Q20 | AC6.1: what happens when an already cancelled appointment is cancelled again? | Refused, with no effect | `[assumption]` | 031 |
| Q21 | AC4.1: what happens when the same patient confirms the same slot twice (double click)? | One appointment, one confirmation | `[assumption]` | 018 |

No question was classified `[out-of-slice]`.

## Review order

1. `@low-confidence`: 002–005, 009, 012–014, 018, 020, 024–025, 029–033, 039–042, 045
2. P1: 006, 015–017, 022, 035–036, 043–044
3. P2: 001, 007–008, 010–011, 019, 023, 026–028, 034, 037–038
4. P3: 021

## Waiting for a human

- **Simulated validations (6)**: GATE-1 — US-ID and source document accepted by default; GATE-2 — extraction not confirmed; GATE-3 — defaults applied to every question; GATE-4 — technique map not confirmed; GATE-6 — priorities proposed, not arbitrated; GATE-7 — synthesis and test book not reviewed.
- **Open product decisions (9)**: Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9. **Assumptions to accept (12)**: Q10, Q11, Q12, Q13, Q14, Q15, Q16, Q17, Q18, Q19, Q20, Q21.
- **Scores to arbitrate**: all; first the P1 rows.
- **Deferred conditions**: AC1-C2, AC5-C7.
- **Gap**: no API contract supplied, so rules bypassed by a direct request are not covered.

## Techniques

- `@ep`: AC1, AC5, AC7, AC8
- `@error-guessing`: AC1, AC3, AC4, AC5, AC6, AC7, AC8
- `@boundary`: AC2, AC3, AC5, AC6, AC7
- `@state-transition`: AC3, AC4, AC6, AC7
- `@domain-analysis`: AC6
- `@decision-table`: AC7
- `@smoke`: AC1, AC4, AC5

Reason of every priority: [coverage-matrix.md](coverage-matrix.md).


---

---
stepsCompleted: []
lastStep: 07-emit
lastSaved: 2026-12-30T03:10:00Z
status: unconfirmed
---
# US-001 — coverage matrix

Duplicates: none found, no `.feature` file was committed in the project. Priorities are proposed, not arbitrated.

| Criterion | Condition | Scenario | Priority | Reason | Confidence |
|---|---|---|---|---|---|
| AC1 | AC1-C1 | BOOK-US-001-001 | P2 | Wrong list leads to the wrong practitioner | source |
| AC1 | AC1-C3 | BOOK-US-001-002 | P3 | Guidance only, nothing booked | low: Q18 |
| AC1 | AC1-C4 | BOOK-US-001-003 | P3 | Cosmetic, patient can search again | low: Q19 |
| AC2 | AC2-C1 | BOOK-US-001-007 | P2 | Off-by-one would refuse a legitimate slot | source |
| AC2 | AC2-C2 | BOOK-US-001-008 | P2 | Practitioner booked without the required notice | source |
| AC2 | AC2-C3 | BOOK-US-001-009 | P1 | Time-of-check gap, likely on slow confirmations | low: Q10 |
| AC2 | AC2-C4 | BOOK-US-001-004 | P3 | Display comfort, booking is refused anyway | low: Q17 |
| AC3 | AC3-C1 | BOOK-US-001-010 | P2 | Off-by-one would deny a third appointment | source |
| AC3 | AC3-C2 | BOOK-US-001-011 | P2 | Limit bypass deprives other patients of slots | source |
| AC3 | AC3-C3 | BOOK-US-001-012 | P2 | Patient blocked by appointments no longer due | low: Q12 |
| AC3 | AC3-C4 | BOOK-US-001-013 | P1 | Concurrent check may let a fourth through | low: Q15 |
| AC3 | AC3-C5 | BOOK-US-001-014 | P1 | Open rule, one practitioner may wait alone | low: Q9 |
| AC4.1 | AC4-C1 | BOOK-US-001-015 | P1 | Double booking means a missed consultation | source |
| AC4.2 | AC4-C2 | BOOK-US-001-016 | P1 | Concurrent access, double-booked consultation | source |
| AC4.3 | AC4-C3 | BOOK-US-001-017 | P1 | Concurrent case, patient would believe they booked | source |
| AC4.1 | AC4-C4 | BOOK-US-001-018 | P2 | Double click is common, duplicates confuse | low: Q21 |
| AC4.2 | AC4-C5 | BOOK-US-001-019 | P2 | Abandoned selections would freeze the schedule | derived |
| AC4.1 | AC4-C6 | BOOK-US-001-020 | P1 | Open access rule on health appointments | low: Q2 |
| AC5.1 | AC5-C1 | BOOK-US-001-021 | P3 | Plain field, visible elsewhere to the patient | source |
| AC5.2 | AC5-C2 | BOOK-US-001-022 | P1 | Wrong hour means a missed consultation | source |
| AC5.3 | AC5-C3 | BOOK-US-001-023 | P2 | Without the link, no consultation | source |
| AC5.2 | AC5-C4 | BOOK-US-001-024 | P1 | One-hour error twice a year | low: Q14 |
| AC5.1 | AC5-C5 | BOOK-US-001-025 | P2 | Delivery failures happen, patient left unaware | low: Q16 |
| AC5.1 | AC5-C6 | BOOK-US-001-026 | P2 | Patient would wait for a nonexistent consultation | derived |
| AC6.1 | AC6-C1 | BOOK-US-001-027 | P2 | Off-by-one would trap the patient | source |
| AC6.2 | AC6-C2 | BOOK-US-001-028 | P2 | Late cancellation wastes practitioner time | source |
| AC6.2 | AC6-C3 | BOOK-US-001-029 | P2 | Clock ambiguity leads to disputes | low: Q11 |
| AC6.1 | AC6-C4 | BOOK-US-001-030 | P2 | Lost practitioner time if never released | low: Q13 |
| AC6.1 | AC6-C5 | BOOK-US-001-031 | P2 | Could release a slot since rebooked | low: Q20 |
| AC6.2 | AC6-C6 | BOOK-US-001-032 | P1 | Open conflict between two written rules | low: Q4 |
| AC6.1 | AC6-C7 | BOOK-US-001-033 | P1 | Open access rule, patient loses their care | low: Q2 |
| AC7.1 | AC7-C1 | BOOK-US-001-034 | P2 | Minors would lose access to care | source |
| AC7.1 | AC7-C2 | BOOK-US-001-035 | P1 | Protection of minors | source |
| AC7.2 | AC7-C3 | BOOK-US-001-036 | P1 | Guardian unaware of a minor's consultation | source |
| AC7.1 | AC7-C4 | BOOK-US-001-037 | P2 | Restriction leaking onto adults blocks bookings | derived |
| AC7.2 | AC7-C5 | BOOK-US-001-038 | P2 | Health information disclosed to a third party | derived |
| AC7.2 | AC7-C6 | BOOK-US-001-039 | P1 | Open rule on minors, guardian never informed | low: Q1 |
| AC7.1 | AC7-C7 | BOOK-US-001-040 | P1 | Open rule on minors, date-dependent | low: Q3 |
| AC7.2 | AC7-C8 | BOOK-US-001-041 | P1 | Open rule on access to a consultation | low: Q6 |
| AC7.2 | AC7-C9 | BOOK-US-001-042 | P1 | Open rule on minors, guardian misinformed | low: Q7 |
| AC7.1 | AC7-C10 | BOOK-US-001-005 | P1 | Open conflict between display and restriction | low: Q8 |
| AC8.1 | AC8-C1 | BOOK-US-001-043 | P1 | Legal evidence of the booking | source |
| AC8.2 | AC8-C2 | BOOK-US-001-044 | P1 | Legal evidence of the cancellation | source |
| AC8.1, AC8.2 | AC8-C3 | BOOK-US-001-045 | P1 | Open rule on evidence in a dispute | low: Q5 |
| AC1, AC4.1, AC5.1 | AC1-C1, AC4-C1, AC5-C1 | BOOK-US-001-006 | P1 | Smoke journey, outside the priority counts | source |

## Deferred conditions

| Condition | Content | Priority | Reason |
|---|---|---|---|
| AC1-C2 | Changing the specialty replaces the list | P3 | Simple refresh, quickly noticed |
| AC5-C7 | Name with accents, apostrophe or markup shown as data | P3 | Display defect only |

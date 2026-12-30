---
stepsCompleted: []
lastStep: 03-understand
lastSaved: 2026-12-30T02:59:37Z
status: unconfirmed
---

# US-001: understanding

Knowledge base absent: no project rule could answer a question. No production signal available.

A registered patient picks a specialty, sees matching teleconsultation slots and books one without traveling. Bookings are limited by lead time, by a cap on upcoming appointments and, for minors, by practitioner authorization. A booking takes the slot from everyone else and produces a confirmation; cancellation is possible until shortly before the start. Every booking and cancellation leaves an audit entry. The main risks are two patients holding one slot, a minor seen by an unauthorized practitioner or without the guardian knowing, and an audit trail that cannot serve as evidence.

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

## Questions

Q1 to Q10 are the first pass, Q11 to Q25 the second. None was answered: no human was available.

| ID | On | Question | Why it matters | Default applied | Status |
|---|---|---|---|---|---|
| Q1 | AC7.2 | Can a minor book when no legal guardian contact is on file? | The guardian could never be informed. | Booking refused, slot stays free | [open] |
| Q2 | AC1 × AC7.1 | Does a minor see slots of practitioners not authorized for minors? | AC1 filters on specialty only; AC7 restricts booking, not viewing. | Not listed to the minor | [open] |
| Q3 | AC7.1 | Is a patient a minor as of the booking or as of the appointment, if they come of age in between? | Decides both the authorization rule and the guardian copy. | The flag at the time of booking decides | [open] |
| Q4 | AC6.1 × AC7.2 | Can a minor cancel alone, and is the guardian told? | The guardian would believe a cancelled consultation still stands. | The minor can cancel; the guardian is not notified | [open] |
| Q5 | AC8 | Are refused booking and cancellation attempts recorded too? | A dispute over a refusal would have no evidence. | Not recorded; only completed events are | [open] |
| Q6 | Story | What can someone who is not signed in do: view slots, book, neither? | The access boundary is not stated. | Neither; sign-in is requested | [open] |
| Q7 | AC6.1 | What happens when a patient targets another patient's appointment for cancellation? | The access boundary is not stated. | Refused, appointment unchanged | [open] |
| Q8 | AC8 | On which clock and timezone is "when" recorded? | Evidence must be comparable across patients in different zones. | Server time, in UTC | [open] |
| Q9 | AC5 × AC7.2 | If the guardian's copy cannot be delivered, does the booking stand? | The minor would hold an appointment the guardian does not know about. | The booking stands | [open] |
| Q10 | AC3 | Can a patient hold two appointments that overlap in time? | No criterion forbids it, yet both cannot be attended. | Accepted | [open] |
| Q11 | AC2 | Against which clock, and at which moment, are the 2 hours computed? | A slot shown at 2 h 05 may be confirmed at 1 h 59. | Server clock, at confirmation | [assumption] |
| Q12 | AC6 | Is a cancellation exactly 4 hours before the start accepted, and against which clock? | "Up to" can be read either way. | Accepted at exactly 4 h, server clock at confirmation of the cancellation | [assumption] |
| Q13 | AC3 | Until when is an appointment "upcoming"? | Decides when a place under the cap is freed. | Until its start time, or until cancelled | [assumption] |
| Q14 | AC4.1 × AC6.1 | Does a cancelled slot become bookable again? | Lost capacity otherwise. | Yes, immediately, for every patient | [assumption] |
| Q15 | AC4.2 | Is a slot held while a patient is on the confirmation step? | "First confirmed" may differ from "first to select". | No hold; the first confirmation wins | [assumption] |
| Q16 | AC5.2 | Where does the patient's timezone come from: profile or device? | A traveling patient would read a different time. | Patient profile | [assumption] |
| Q17 | AC1 × AC2 | Are matching slots that start in less than 2 hours hidden, or shown as not bookable? | AC2 restricts booking, not viewing. | Hidden | [assumption] |
| Q18 | AC1 | What is shown before a specialty is selected? | AC1 supposes a selected filter. | No slot, and a prompt to choose a specialty | [assumption] |
| Q19 | AC1 | What is shown when no slot matches? | Empty state not described. | An empty list with a message saying so | [assumption] |
| Q20 | AC3 × AC4.2 | A patient holding 2 appointments confirms two different slots at once: how many succeed? | Two checks passing together would break the cap. | Exactly one | [assumption] |
| Q21 | AC4.3 × AC7.1 × AC1 | A minor attempts a slot that is both taken and held by an unauthorized practitioner: which reason is given? | Each reason reveals something different, and one invites a useless retry. | The authorization reason | [open] |
| Q22 | AC6 | What happens when an already cancelled appointment is cancelled again? | It could write a second audit event. | Refused; no second event | [assumption] |
| Q23 | AC1 | Is a practitioner with several specialties listed under each? | "Whose specialty" supposes only one. | Yes | [assumption] |
| Q24 | AC4.2 | A patient submits the same confirmation twice: one appointment or two? | AC4 only describes two different patients. | One appointment, one confirmation | [assumption] |
| Q25 | AC5 | By which channel does the confirmation arrive (screen, email, SMS)? | Decides where the content is checked. | Not asserted: content is checked in the message received, whatever the channel | [assumption] |

## Hunt log

By category:

- Undefined terms, thresholds: Q12, Q13, Q23. "At least 2 hours" includes 2 h exactly and "more than 3" allows 3: answered by AC2 and AC3.
- Durations and clocks: Q8, Q11, Q12, Q16
- Amounts, percentages, caps: Q13, Q20. No money in the story.
- Contradictions: Q2, Q17, Q21
- Missing behaviour: Q1, Q4, Q5, Q6, Q7, Q9, Q10, Q15, Q18, Q19, Q22, Q24, Q25
- Data rules: Q8, Q16

By criterion type:

- State machine (slot, appointment): Q14, Q15, Q22, Q24
- Permissions: Q2, Q3, Q6, Q7
- Sorting, pagination: Q19. No order or paging is promised, so none is asserted.
- Thresholds: Q11, Q12, Q13

By pair (pairs that share a slot, a patient, an appointment or a time window):

- AC1×AC2: Q17. AC1×AC4: covered (a taken slot is no longer offered). AC1×AC7: Q2.
- AC2×AC4: covered (both checked at confirmation, Q11 and Q15). AC2×AC6: covered (an appointment booked 2 h to 4 h ahead can never be cancelled, which follows from both rules). AC2×AC7: nothing, independent refusals.
- AC3×AC4: Q20. AC3×AC6: Q13. AC3×AC7: nothing, the cap is the same for minors.
- AC4×AC5: covered (the losing patient has no successful booking, so no confirmation). AC4×AC6: Q14.
- AC5×AC7: Q9. AC6×AC7: Q4. AC7×AC8: nothing beyond Q8, since "who" is the patient who acts.
- AC2, AC3, AC4, AC6 and AC7 × AC8: Q5.

By triple:

- AC1×AC4×AC7: Q21
- AC3×AC4×AC6: covered by Q13 and Q14 (a cancellation frees both the place and the slot).


---

---
stepsCompleted: []
lastStep: 07-emit
lastSaved: 2026-12-30T03:02:41Z
status: unconfirmed
---

# US-001: Book a teleconsultation appointment, synthesis

- **Date**: 2026-12-30. **Status**: for review, nothing validated by a human.
- **Size**: 49 scenarios, 57 executable cases. P1: 22, P2: 26, P3: 8, plus 1 smoke journey. End-to-end: 23, API: 34.
- **Clauses with a scenario**: 15 / 15 (8 criteria of 8)
- **Refusals covered**: 18 / 18
- **Negative ratio**: 20 / 56 cases (36%), a signal only
- **API scenarios**: the story comes with no API contract. They say accepted or rejected; method, path and status code are still to be bound.

## Questions

The specification does not say what should happen in these cases. Each default below is a guess until the product owner answers.

| ID | On | Question | Default applied | Status | Scenario |
|---|---|---|---|---|---|
| Q1 | AC7.2 | Can a minor book when no legal guardian contact is on file? | Booking refused, slot stays free | [open] | 040 |
| Q2 | AC1 × AC7.1 | Does a minor see slots of practitioners not authorized for minors? | Not listed to the minor | [open] | 006 |
| Q3 | AC7.1 | Is a patient a minor as of the booking or as of the appointment, if they come of age in between? | The flag at the time of booking decides | [open] | 041 |
| Q4 | AC6.1 × AC7.2 | Can a minor cancel alone, and is the guardian told? | The minor can cancel; the guardian is not notified | [open] | 043-044 |
| Q5 | AC8 | Are refused booking and cancellation attempts recorded too? | Not recorded; only completed events are | [open] | 048 |
| Q6 | Story | What can someone who is not signed in do: view slots, book, neither? | Neither; sign-in is requested | [open] | 007, 023, 035 |
| Q7 | AC6.1 | What happens when a patient targets another patient's appointment for cancellation? | Refused, appointment unchanged | [open] | 034 |
| Q8 | AC8 | On which clock and timezone is "when" recorded? | Server time, in UTC | [open] | 049 |
| Q9 | AC5 × AC7.2 | If the guardian's copy cannot be delivered, does the booking stand? | The booking stands | [open] | 042 |
| Q10 | AC3 | Can a patient hold two appointments that overlap in time? | Accepted | [open] | 016 |
| Q11 | AC2 | Against which clock, and at which moment, are the 2 hours computed? | Server clock, at confirmation | [assumption] | 011 |
| Q12 | AC6 | Is a cancellation exactly 4 hours before the start accepted, and against which clock? | Accepted at exactly 4 h, server clock at confirmation of the cancellation | [assumption] | 029 |
| Q13 | AC3 | Until when is an appointment "upcoming"? | Until its start time, or until cancelled | [assumption] | 014 |
| Q14 | AC4.1 × AC6.1 | Does a cancelled slot become bookable again? | Yes, immediately, for every patient | [assumption] | 032 |
| Q15 | AC4.2 | Is a slot held while a patient is on the confirmation step? | No hold; the first confirmation wins | [assumption] | 021 |
| Q16 | AC5.2 | Where does the patient's timezone come from: profile or device? | Patient profile | [assumption] | 027 |
| Q17 | AC1 × AC2 | Are matching slots that start in less than 2 hours hidden, or shown as not bookable? | Hidden | [assumption] | 005 |
| Q18 | AC1 | What is shown before a specialty is selected? | No slot, and a prompt to choose a specialty | [assumption] | 003 |
| Q19 | AC1 | What is shown when no slot matches? | An empty list with a message saying so | [assumption] | 002 |
| Q20 | AC3 × AC4.2 | A patient holding 2 appointments confirms two different slots at once: how many succeed? | Exactly one | [assumption] | 015 |
| Q21 | AC4.3 × AC7.1 × AC1 | A minor attempts a slot that is both taken and held by an unauthorized practitioner: which reason is given? | The authorization reason | [open] | 045 |
| Q22 | AC6 | What happens when an already cancelled appointment is cancelled again? | Refused; no second event | [assumption] | 033 |
| Q23 | AC1 | Is a practitioner with several specialties listed under each? | Yes | [assumption] | 004 |
| Q24 | AC4.2 | A patient submits the same confirmation twice: one appointment or two? | One appointment, one confirmation | [assumption] | 022 |
| Q25 | AC5 | By which channel does the confirmation arrive (screen, email, SMS)? | Not asserted: content is checked in the message received, whatever the channel | [assumption] | 024-026, 038 |

No question was attributed to a sibling story.

## Review order

Numbers are the last part of `BOOK-US-001-NNN`.

1. Low confidence: 002-007, 011, 014-016, 021-027, 029, 032-035, 038, 040-045, 048-049
2. P1, the rest: 018-019, 036, 046-047
3. P2, the rest: 001, 008-010, 012-013, 017, 020, 030, 037, 039
4. P3, the rest: 028, 031

## Waiting for a human

Every validation below was simulated and is still pending.

- V1: US-ID US-001 taken from the title (`00-source.md`)
- V2: right source document and version (`00-source.md`)
- V3: extraction of 15 clauses (`01-extraction.md`)
- V4: questions Q1-Q25 left unanswered, defaults applied (`02-understanding.md`)
- V5: technique map and conditions (`03-design.md`)
- V6: priorities proposed, not arbitrated (`04-priorities.md`)
- V7: test book synthesis (`journey.md`)
- Scores to arbitrate: all of them, starting with the P1 rows of `04-priorities.md`
- Deferred conditions: AC1-C2, AC7-C3
- Gaps raised without a scenario: rescheduling, withdrawal of a slot by the practitioner, who may read the audit trail

## Techniques

- Equivalence partitioning: AC1, AC5, AC6, AC8
- Boundary value analysis: AC1, AC2, AC3, AC6, AC7
- State transition: AC3, AC4, AC6
- Decision table: AC1, AC5, AC7
- Error guessing: AC1, AC3, AC4, AC6, AC7, AC8
- CRUD: AC8
- Scenario-based: Story

Reason for every priority: [coverage-matrix.md](coverage-matrix.md)


---

---
stepsCompleted: []
lastStep: 07-emit
lastSaved: 2026-12-30T03:02:41Z
status: unconfirmed
---

# US-001: coverage matrix

Priorities are proposed, not arbitrated. Confidence is low when the scenario rests on the question named.
Duplicates in existing `.feature` files: none found (the project root held none).

| Criterion | Condition | Scenario | Priority | Reason | Confidence |
|---|---|---|---|---|---|
| AC1 | AC1-C1 | BOOK-US-001-001 | P2 | Main entry point, simple filter | normal |
| AC1 | AC1-C3 | BOOK-US-001-002 | P3 | Display only | low, Q19 |
| AC1 | AC1-C4 | BOOK-US-001-003 | P3 | Display only | low, Q18 |
| AC1 | AC1-C5 | BOOK-US-001-004 | P3 | Lost visibility, rare data case | low, Q23 |
| AC1 | AC1-C6 | BOOK-US-001-005 | P3 | Booking is refused anyway | low, Q17 |
| AC1 | AC1-C7 | BOOK-US-001-006 | P2 | Misleading list, booking rule still protects | low, Q2 |
| AC1 | AC1-C8 | BOOK-US-001-007 | P2 | Unstated access boundary on practitioner schedules | low, Q6 |
| AC2 | AC2-C1 | BOOK-US-001-009 | P2 | Boundary commonly coded wrong | normal |
| AC2 | AC2-C2 | BOOK-US-001-010 | P2 | Boundary commonly coded wrong | normal |
| AC2 | AC2-C3 | BOOK-US-001-011 | P1 | Check at display only is a common defect | low, Q11 |
| AC3 | AC3-C1 | BOOK-US-001-012 | P2 | Boundary commonly coded wrong | normal |
| AC3 | AC3-C2 | BOOK-US-001-013 | P2 | Boundary commonly coded wrong | normal |
| AC3 | AC3-C3 | BOOK-US-001-014 | P2 | Patient wrongly blocked | low, Q13 |
| AC3 | AC3-C4 | BOOK-US-001-014 | P2 | Patient wrongly blocked | low, Q13 |
| AC3 | AC3-C5 | BOOK-US-001-015 | P1 | Concurrent checks can break the cap | low, Q20 |
| AC3 | AC3-C6 | BOOK-US-001-016 | P2 | Open rule, slot possibly wasted | low, Q10 |
| AC4.1 | AC4-C1 | BOOK-US-001-017 | P2 | Stale availability misleads patients | normal |
| AC4.2 | AC4-C2 | BOOK-US-001-018 | P1 | Double booking under concurrency | normal |
| AC4.3 | AC4-C3 | BOOK-US-001-019 | P1 | Patient may believe they are booked | normal |
| AC4.2 | AC4-C4 | BOOK-US-001-020 | P2 | False confirmation of a lost slot | normal |
| AC4.2 | AC4-C5 | BOOK-US-001-021 | P2 | Hold behaviour not described | low, Q15 |
| AC4.2 | AC4-C6 | BOOK-US-001-022 | P1 | Double click is frequent | low, Q24 |
| AC4.1 | AC4-C7 | BOOK-US-001-023 | P1 | Unauthenticated write on health appointments | low, Q6 |
| AC5.1 | AC5-C1 | BOOK-US-001-024 | P3 | Simple content | low, Q25 |
| AC5.2 | AC5-C2 | BOOK-US-001-025 | P1 | Wrong time means a missed consultation | low, Q25 |
| AC5.3 | AC5-C3 | BOOK-US-001-026 | P2 | No link means no consultation | low, Q25 |
| AC5.2 | AC5-C4 | BOOK-US-001-027 | P2 | Traveling patient reads another time | low, Q16 |
| AC6.1 | AC6-C1 | BOOK-US-001-028 | P3 | Plain case | normal |
| AC6.1 | AC6-C2 | BOOK-US-001-029 | P2 | Bound open to two readings | low, Q12 |
| AC6.2 | AC6-C3 | BOOK-US-001-030 | P2 | Boundary commonly coded wrong | normal |
| AC6.2 | AC6-C4 | BOOK-US-001-031 | P3 | Message only | normal |
| AC6.1 | AC6-C5 | BOOK-US-001-032 | P2 | Lost practitioner capacity | low, Q14 |
| AC6.1 | AC6-C6 | BOOK-US-001-033 | P2 | Duplicate audit evidence | low, Q22 |
| AC6.1 | AC6-C7 | BOOK-US-001-034 | P1 | Access to someone else's care | low, Q7 |
| AC6.1 | AC6-C8 | BOOK-US-001-035 | P1 | Unauthenticated write on health appointments | low, Q6 |
| AC7.1 | AC7-C1 | BOOK-US-001-036 | P1 | Protection of minors | normal |
| AC7.1 | AC7-C2 | BOOK-US-001-037 | P2 | Minor denied care | normal |
| AC7.2 | AC7-C4 | BOOK-US-001-038 | P1 | Guardian not informed | low, Q25 |
| AC7.2 | AC7-C5 | BOOK-US-001-039 | P2 | Health data sent to a third party | normal |
| AC7.2 | AC7-C6 | BOOK-US-001-040 | P1 | Open rule on minors | low, Q1 |
| AC7.1 | AC7-C7 | BOOK-US-001-041 | P1 | Open rule on minors, rare case | low, Q3 |
| AC7.2 | AC7-C8 | BOOK-US-001-042 | P1 | Open rule on minors | low, Q9 |
| AC7.1 | AC7-C9 | BOOK-US-001-043 | P2 | Open rule on minors | low, Q4 |
| AC7.2 | AC7-C10 | BOOK-US-001-044 | P1 | Guardian believes the appointment stands | low, Q4 |
| AC7.1 | AC7-C11 | BOOK-US-001-045 | P2 | Wording of a refusal, open | low, Q21 |
| AC8.1 | AC8-C1 | BOOK-US-001-046 | P1 | Legal evidence | normal |
| AC8.2 | AC8-C2 | BOOK-US-001-047 | P1 | Legal evidence | normal |
| AC8.1, AC8.2 | AC8-C3 | BOOK-US-001-048 | P1 | Open rule on legal evidence | low, Q5 |
| AC8.1 | AC8-C4 | BOOK-US-001-049 | P1 | Evidence must be comparable | low, Q8 |
| Story | US-C1 | BOOK-US-001-008 | P2 | Whole value of the story | normal |

## Deferred conditions

| Criterion | Condition | What | Priority | Reason |
|---|---|---|---|---|
| AC1 | AC1-C2 | Changing the specialty replaces the list | P3 | Same filter, already covered once |
| AC7.1 | AC7-C3 | Adult with an unauthorized practitioner: booked | P3 | Adult rule unaffected, simple |

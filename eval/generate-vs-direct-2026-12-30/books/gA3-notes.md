---
stepsCompleted: []
stepsPendingValidation: [00-ingest, 01-review, 02-understanding]
lastStep: 02-understanding
lastSaved: 2026-12-30
status: proposed, no question answered by a human
---
# 02 — Understanding

Knowledge base absent: the analysis rests on the source alone.

## Reformulation

A registered patient picks a specialty, sees only the matching practitioners' slots and books one remotely. The system protects the agenda (2-hour notice, 3 upcoming appointments at most, one patient per slot) and lets the patient cancel until 4 hours before the start. Minors are restricted to authorized practitioners and their legal guardian is informed. Every booking and cancellation leaves an audit record. The main risks are a double-booked slot, a minor booked with an unauthorized practitioner, and a patient who misses the consultation because the time or link is wrong.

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

All outcomes below are `simulated`: no human answered.

### First pass

| ID | AC | Question | Why it matters | Proposed default | Status |
|---|---|---|---|---|---|
| Q1 | AC7 | Does a minor see the slots of practitioners not authorized for minors and get refused, or are those slots hidden? | Decides where the refusal is observed | Slots visible, refused at booking with a message | [open] (minors) |
| Q2 | AC7 | What happens when a minor has no usable legal guardian contact? | A minor could be booked with nobody informed | Booking refused | [open] (minors) |
| Q3 | AC7, AC5 | Does the guardian's copy hold the same content, connection link included? | Gives the guardian access to a health consultation, or withholds it | Same content as the patient's | [open] (minors, health data) |
| Q4 | AC8 | Are refused bookings and refused cancellations "events" to record? | Decides whether the audit trail is complete as evidence | Refused attempts are recorded too | [open] (legal evidence) |
| Q5 | story, AC6 | Which access control applies: visitor not signed in, or patient cancelling someone else's appointment? | Exposes health appointments | Both denied | [open] (access boundary, health data) |
| Q6 | AC2, AC6 | Which clock measures the 2-hour and 4-hour limits, and at which moment (display or confirmation)? | A slot displayed at 2 h 01 may be confirmed at 1 h 59 | Server clock, when the request is confirmed | [assumption] |
| Q7 | AC6 | Is a cancellation exactly 4 hours before the start accepted? | "up to" can be read both ways | Accepted | [assumption] |
| Q8 | AC4 | Is a slot held while a patient is completing the booking, or taken only at confirmation? | Decides who is "first" | No hold; first confirmation wins | [assumption] |
| Q9 | AC6, AC4 | Does a cancelled slot become bookable again by other patients? | Lost capacity, or a slot reopened by mistake | Yes, at once | [assumption] |
| Q10 | AC3 | What is an "upcoming" appointment: does one in progress count? | Decides whether a 4th booking is accepted | Upcoming = start time not reached; cancelled ones do not count | [assumption] |

### Second pass

| ID | AC | Question | Why it matters | Proposed default | Status |
|---|---|---|---|---|---|
| Q11 | AC3 | May a patient hold two appointments that overlap in time? | Nothing in the story forbids it | Refused | [open] (product policy) |
| Q12 | AC7 | Is minority assessed at booking or at the appointment date (patient turning 18 in between)? | Decides which practitioners are allowed | The flag at booking time | [open] (minors) |
| Q13 | AC6, AC7 | Is anyone notified of a cancellation: patient, practitioner, guardian? | A guardian may believe the appointment still stands | Patient, and guardian for a minor | [open] (minors) |
| Q14 | AC5 | Through which channel is the confirmation sent, and does the booking stand if sending fails? | A failure could leave a booking without a link | Booking stands; the confirmation remains available to the patient | [open] (user-visible policy) |
| Q15 | AC5 | Where does the patient's timezone come from? | A wrong source gives a wrong time | The patient's profile | [assumption] |
| Q16 | AC1 | What is displayed with no specialty selected, with no matching slot, and for a practitioner with several specialties? | Three display cases without a rule | No slots until a specialty is selected; a "no slot" message; matched on any of the specialties | [assumption] |
| Q17 | AC6 | What happens when cancelling an appointment already cancelled? (After the start, refusal is stated by AC6) | Repeated event, possible duplicate audit record | Refused with a message, nothing changes | [assumption] |
| Q18 | AC2, AC3, AC4, AC7 | When several refusal reasons apply at once, which one is displayed? | Tests must not assert an order nobody decided | Refused; the order is not asserted | [assumption] |
| Q19 | AC1 to AC7 | On which screen sizes must booking work? | A phone is a likely device for a teleconsultation | Usable at 375 px wide | [assumption] |

### Categories swept

| Category | Result |
|---|---|
| Undefined terms, thresholds | Q7, Q10. "At least 2 hours" is inclusive and "more than 3" allows exactly 3: answered by the source |
| Clock / referential | Q6, Q12, Q15 |
| Contradictions between ACs | None literal; interactions below |
| Missing behavior | Q1, Q2, Q5, Q8, Q11, Q13, Q14, Q16, Q17, Q19 |
| Data rules (format, rounding, limits, uniqueness) | Q3, Q15. Exact format of dates, messages and link not specified: not asserted. Rounding: not applicable, limits are durations |

## Adversarial pass (by AC type)

| Type | ACs | Findings |
|---|---|---|
| State machine / lifecycle | AC4, AC6 | Slot: available → booked → available (Q9). Appointment: upcoming → cancelled; re-cancellation (Q17), cancellation after start (refused, AC6). No "supersedes" rule |
| Auth / tokens / permissions | story, AC6, AC7 | Not signed in, someone else's appointment (Q5); minority change (Q12). No token rule in the story |
| Sorting / pagination | AC1 | No sorting or pagination in the story; filter removing every result (Q16) |
| Thresholds / quantities | AC2, AC3, AC6 | 2 h inclusive (source); 4 h (Q7); 3 maximum (source); clock (Q6); "upcoming" (Q10) |

## Cross-AC interactions

| Pair | Interaction | Status |
|---|---|---|
| AC2 × AC6 | A cancellation is only possible at 4 h or more, so the released slot is always beyond the 2-hour limit at that moment | covered, with Q9 |
| AC2 × AC6 | An appointment booked between 2 h and 4 h before its start can never be cancelled | literal consequence of the source: covered |
| AC3 × AC6 | Cancelling frees a place in the quota of 3 | [assumption] Q10 |
| AC3 × AC4 | Two simultaneous bookings by a patient already holding 2 must not produce 4 | literal consequence of AC3: covered |
| AC3 × AC4 | The patient who loses the slot does not consume quota | literal consequence: no appointment is held |
| AC1 × AC4 | A booked slot disappears from the other patients' list | covered |
| AC1 × AC7 | Filter plus authorization for minors | [open] Q1 |
| AC4 × AC5 | The patient who loses the slot receives no confirmation | literal consequence of "on successful booking": covered |
| AC4 × AC8 | The losing attempt in the audit trail | [open] Q4 |
| AC5 × AC7 | Guardian's copy | [open] Q3 |
| AC6 × AC7 | Guardian informed of the cancellation | [open] Q13 |
| AC6 × AC8 | Refused cancellation in the audit trail | [open] Q4 |

## Triple-AC contradiction pass

- **AC2 × AC3 × AC4** — a patient holding 3 appointments attempts a slot under 2 hours that was just taken: three valid refusals, one message. Raised as Q18.
- **AC1 × AC4 × AC7** — a minor filters on a specialty, the slot belongs to an unauthorized practitioner and is taken: does the message reveal the slot's existence, or is it hidden? Raised through Q1 and Q18.
- **AC6 × AC7 × AC8** — a minor's appointment cancelled: the audit records it, but the "who" (minor or guardian) and the information sent to the guardian are undecided. Raised through Q13; whether a guardian may act for the minor is not described by the story and is not tested.

## Knowledge capture

No answer was given, so there is no rule to propose for the knowledge base.


---

---
stepsCompleted: []
stepsPendingValidation: [00-ingest, 01-review, 02-understanding, 03-design, 04-prioritize, 05-generate, 06-report, 07-export]
lastStep: 05-generate
lastSaved: 2026-12-30
---
# Test book synthesis — US-001 Book a teleconsultation appointment

**Date:** 2026-12-30 · **Status:** in review, not validated. No human took part in this run.

- **52 scenarios**, 61 executable cases once the example rows are counted.
- **By priority**, end-to-end journey excluded: P1 27 scenarios (29 cases), P2 21 scenarios (28 cases), P3 3 scenarios (3 cases).
- **Level:** all `@e2e`. The story describes no API.
- **Acceptance criteria covered:** 8 of 8.
- **Required refusals covered:** 18 of 19. The missing one, AC6-C9, is P3 and deferred.
- **Negative ratio:** 0.33 (20 of 60 cases, from 18 `@negative` scenarios). It is a signal, not a threshold: AC1, AC5 and AC8 have no refusal stated in the story; the refusals sit in AC2, AC3, AC4, AC6 and AC7.
- **Low confidence:** 26 scenarios assert a proposed default, not a rule of the story.
- **Questions waiting:** 9 open, 10 working assumptions.
- **Knowledge base absent:** vocabulary was unified within the book only.

## Questions to answer

Each answer confirms or changes the scenarios listed. "Open" means no default is safe; the test still uses the proposed one so that it exists.

| ID | AC | Question | Default used in the tests | Status | Scenarios |
|---|---|---|---|---|---|
| Q1 | AC7 | Does a minor see the slots of practitioners not authorized for minors and get refused, or are those slots hidden? | Slots visible, refused at booking with a message | open | 042 |
| Q2 | AC7 | What happens when a minor has no usable legal guardian contact? | Booking refused | open | 046 |
| Q3 | AC7, AC5 | Does the guardian's copy hold the same content, connection link included? | Same content as the patient's | open | 045 |
| Q4 | AC8 | Are refused bookings and refused cancellations "events" to record? | Refused attempts are recorded too | open | 051, 052 |
| Q5 | story, AC6 | Which access control applies: visitor not signed in, or patient cancelling someone else's appointment? | Both denied | open | 022, 038 |
| Q6 | AC2, AC6 | Which clock measures the 2-hour and 4-hour limits, and at which moment (display or confirmation)? | Server clock, when the request is confirmed | assumption | 009, 035 |
| Q7 | AC6 | Is a cancellation exactly 4 hours before the start accepted? | Accepted | assumption | 032 |
| Q8 | AC4 | Is a slot held while a patient is completing the booking, or taken only at confirmation? | No hold; first confirmation wins | assumption | 019 |
| Q9 | AC6, AC4 | Does a cancelled slot become bookable again by other patients? | Yes, at once | assumption | 036 |
| Q10 | AC3 | What is an "upcoming" appointment: does one in progress count? | Upcoming = start time not reached; cancelled ones do not count | assumption | 012, 013 |
| Q11 | AC3 | May a patient hold two appointments that overlap in time? | Refused | open | 015 |
| Q12 | AC7 | Is minority assessed at booking or at the appointment date (patient turning 18 in between)? | The flag at booking time | open | 047 |
| Q13 | AC6, AC7 | Is anyone notified of a cancellation: patient, practitioner, guardian? | Patient, and guardian for a minor | open | 039, 048 |
| Q14 | AC5 | Through which channel is the confirmation sent, and does the booking stand if sending fails? | Booking stands; the confirmation remains available to the patient | open | 029 |
| Q15 | AC5 | Where does the patient's timezone come from? | The patient's profile | assumption | 030 |
| Q16 | AC1 | What is displayed with no specialty selected, with no matching slot, and for a practitioner with several specialties? | No slots until a specialty is selected; a "no slot" message; matched on any of the specialties | assumption | 003, 004, 005 |
| Q17 | AC6 | What happens when cancelling an appointment already cancelled? (After the start, refusal is stated by AC6) | Refused with a message, nothing changes | assumption | 037 |
| Q18 | AC2, AC3, AC4, AC7 | When several refusal reasons apply at once, which one is displayed? | Refused; the order is not asserted | assumption | 023 |
| Q19 | AC1 to AC7 | On which screen sizes must booking work? | Usable at 375 px wide | assumption | 006 |

## Decisions waiting for a human

| ID | What was applied without an answer | Where |
|---|---|---|
| GATE-01 | US-ID and captured version not confirmed; US-001 taken from the title | `state/US-001/journey.md` |
| GATE-02 | Extraction of the 8 acceptance criteria not compared with the source by a human | `state/US-001/01-extraction.md` |
| GATE-03 | 19 questions asked to nobody; proposed defaults used in the tests | `state/US-001/02-understanding.md` |
| GATE-04 | Technique map not approved | `state/US-001/03-design.md` |
| GATE-05 | Use of ISO 8601 as an oracle not answered; standard not applied | `state/US-001/03-design.md` |
| GATE-06 | Priorities proposed but not arbitrated | `state/US-001/04-priorities.md` |
| GATE-07 | Scope: P1, P2, and P3 only where a question rests on it; AC5-C5 and AC6-C9 deferred | `testbooks/US-001/coverage-matrix.md` |
| GATE-08 | Duplicate scan found nothing to reuse; result not reviewed | `testbooks/US-001/coverage-matrix.md` |
| GATE-09 | Synthesis not reviewed | `testbooks/US-001/synthesis.md` |
| GATE-10 | Export location and deliverables left at their defaults | `state/US-001/journey.md` |

All priorities need arbitration. Start with the P1 rows of the coverage matrix.

## Review order

1. Low confidence, P1: 009, 015, 022, 029, 030, 035, 038, 039, 045, 046, 047, 048, 051, 052
2. Low confidence, P2: 005, 006, 012, 013, 019, 032, 036, 037, 042
3. Low confidence, P3: 003, 004, 023
4. Other P1: 014, 016, 017, 018, 024, 025, 027, 028, 034, 041, 043, 044, 049, 050
5. Other P2: 001, 002, 007, 008, 010, 011, 020, 021, 026, 031, 033, 040

Numbers are the last three digits of the scenario ID, for example 001 for `@BOOK-US-001-001`.

## By technique

| Technique | ACs | Scenarios | Why |
|---|---|---|---|
| Equivalence partitioning | AC1, AC5, AC7, AC8 | 12 | Values treated alike: specialty, timezone, confirmation content, event type |
| Boundary value analysis | AC2, AC3, AC6, AC7 | 12 | Limits of 2 hours, 4 hours, 3 appointments, and age |
| Decision table | AC4, AC7 | 6 | Minor flag × practitioner authorization; several refusals at once |
| State transition | AC4, AC6 | 7 | Slot available / booked, appointment upcoming / cancelled |
| Error guessing / checklist | AC1, AC3, AC4, AC5, AC6, AC7 | 14 | Simultaneous actions, repeated actions, direct access, failures, missing rules |
| Scenario-based (journey) | AC1, AC4 | 1 | Main goal of the story, once |

Boundary cases: 16 of 60. No published standard was used as an oracle.

## What the book does not cover

- **Deferred (P3, not requested):** AC5-C5, special characters in the practitioner's name; AC6-C9, cancelling an appointment booked less than 4 hours before its start.
- **Gaps in the story:** rescheduling, cancellation by the practitioner, a slot withdrawn during booking, sorting and pagination of slots, access to the audit trail and its retention, direct API calls, layout details other than a 375 px width.
- **Defined elsewhere:** patient registration, minor flag and guardian contact, practitioner specialties and authorizations, slot publication, connection link service. The story names no sibling story.
- **Consequence to know:** an appointment booked between 2 and 4 hours before its start can never be cancelled (AC2 with AC6).

## Coverage and rationale

See [coverage-matrix.md](coverage-matrix.md): one row per condition, with the scenario, the priority and its rationale.


---

---
stepsCompleted: []
stepsPendingValidation: [00-ingest, 01-review, 02-understanding, 03-design, 04-prioritize, 05-generate, 06-report, 07-export]
lastStep: 05-generate
lastSaved: 2026-12-30
---
# Coverage matrix — US-001

Priorities are proposed but not arbitrated. A dash in "Question" means the source states the rule.

| AC | Condition | Behavior | Refusal required | Scenario | Priority | Rationale | Confidence | Question | Reuse notes |
|---|---|---|---|---|---|---|---|---|---|
| AC1 | AC1-C1 | The list holds exactly the slots of the selected specialty | no | BOOK-US-001-001 | P2 | Wrong list sends the patient to the wrong specialty; simple filter | normal | - | no duplicates found |
| AC1 | AC1-C2 | Changing the specialty replaces the list | no | BOOK-US-001-002 | P2 | An outdated list misleads the patient; refresh logic | normal | - | no duplicates found |
| AC1 | AC1-C3 | No matching slot: "no slot" message | no | BOOK-US-001-003 | P3 | Display only; no rule in the source | low | Q16 | no duplicates found |
| AC1 | AC1-C4 | No specialty selected: no slots | no | BOOK-US-001-004 | P3 | Display only; no rule in the source | low | Q16 | no duplicates found |
| AC1 | AC1-C5 | Practitioner with two specialties found under each | no | BOOK-US-001-005 | P2 | Bookable slots would be missed; case not described | low | Q16 | no duplicates found |
| AC1 | AC1-C6 | Booking usable at 375 px wide | no | BOOK-US-001-006 | P2 | Phone users could not book; screen sizes not described | low | Q19 | no duplicates found |
| AC2 | AC2-C1 | Start in 2 h 00 and 2 h 01: accepted | no | BOOK-US-001-007 | P2 | Valid slots lost if the limit is exclusive | normal | - | no duplicates found |
| AC2 | AC2-C2 | Start in 1 h 59, or already started: refused | yes | BOOK-US-001-008 | P2 | Practitioner without notice; classic boundary error | normal | - | no duplicates found |
| AC2 | AC2-C3 | Displayed in time, confirmed under 2 h: refused | yes | BOOK-US-001-009 | P1 | Same harm; time passing on an open page is often forgotten | low | Q6 | no duplicates found |
| AC3 | AC3-C1 | 0 or 2 held: booking accepted | no | BOOK-US-001-010 | P2 | Legitimate booking blocked by an off-by-one error | normal | - | no duplicates found |
| AC3 | AC3-C2 | 3 held: booking refused | yes | BOOK-US-001-011 | P2 | Slots monopolized; classic boundary error | normal | - | no duplicates found |
| AC3 | AC3-C3 | 3 held, one cancelled: booking accepted | no | BOOK-US-001-012 | P2 | Patient blocked after cancelling; counter to be released | low | Q10 | no duplicates found |
| AC3 | AC3-C4 | 2 upcoming and 1 in progress: booking accepted | no | BOOK-US-001-013 | P2 | Patient blocked wrongly; "upcoming" not defined | low | Q10 | no duplicates found |
| AC3 | AC3-C5 | 2 held, two simultaneous bookings: 3 held at the end | yes | BOOK-US-001-014 | P1 | Limit bypassed; concurrent logic | normal | - | no duplicates found |
| AC3 | AC3-C6 | Overlapping appointment: refused | yes | BOOK-US-001-015 | P1 | Patient misses one of two consultations; no rule in the source | low | Q11 | no duplicates found |
| AC4 | AC4-C1 | A booked slot leaves the other patients' list | no | BOOK-US-001-016 | P1 | Double booking of a consultation; immediate update required | normal | - | no duplicates found |
| AC4 | AC4-C2 | Slot taken since it was displayed: refused, patient informed | yes | BOOK-US-001-017 | P1 | Patient believes they have an appointment | normal | - | no duplicates found |
| AC4 | AC4-C3 | Simultaneous confirmations: a single appointment exists | yes | BOOK-US-001-018 | P1 | Double booking of a consultation; concurrent logic | normal | - | no duplicates found |
| AC4 | AC4-C4 | The patient who loses the slot receives no confirmation | no | BOOK-US-001-025 | P1 | A wrong confirmation makes the patient wait for nothing | normal | - | no duplicates found |
| AC4 | AC4-C5 | Booking started but not confirmed: slot still available to others | no | BOOK-US-001-019 | P2 | Slots blocked without a booking; no hold rule in the source | low | Q8 | no duplicates found |
| AC4 | AC4-C6 | Double click on confirm: a single appointment | no | BOOK-US-001-020 | P2 | Duplicate appointment uses up the limit | normal | - | no duplicates found |
| AC4 | AC4-C7 | Browser back and re-confirm: a single appointment | no | BOOK-US-001-021 | P2 | Duplicate appointment uses up the limit | normal | - | no duplicates found |
| AC4 | AC4-C8 | Visitor not signed in opens a booking page directly: refused | yes | BOOK-US-001-022 | P1 | Health appointment open to anyone; access rule missing | low | Q5 | no duplicates found |
| AC4 | AC4-C9 | Several refusal reasons at once: refused | yes | BOOK-US-001-023 | P3 | Only the displayed reason varies | low | Q18 | no duplicates found |
| AC5 | AC5-C1 | Confirmation contains the practitioner's name | no | BOOK-US-001-026 | P2 | Patient cannot identify the practitioner | normal | - | no duplicates found |
| AC5 | AC5-C2 | Confirmation contains date/time in the patient's timezone | no | BOOK-US-001-027 | P1 | Wrong time means a missed consultation; daylight-saving time | normal | - | no duplicates found |
| AC5 | AC5-C3 | Confirmation contains a connection link | no | BOOK-US-001-028 | P1 | No link means no consultation | normal | - | no duplicates found |
| AC5 | AC5-C4 | Sending fails: booking stands, confirmation remains available | no | BOOK-US-001-029 | P1 | Patient without a link or an appointment; failure case not described | low | Q14 | no duplicates found |
| AC5 | AC5-C5 | Practitioner's name with accents and apostrophe shown unaltered | no | none: deferred, P3, not requested | P3 | Display only | normal | - | no duplicates found |
| AC5 | AC5-C6 | Device and profile timezones differ: profile used | no | BOOK-US-001-030 | P1 | Wrong time means a missed consultation; timezone source missing | low | Q15 | no duplicates found |
| AC6 | AC6-C1 | 4 h 01 before the start: accepted | no | BOOK-US-001-031 | P2 | Patient kept in an appointment they may cancel | normal | - | no duplicates found |
| AC6 | AC6-C2 | Exactly 4 h 00 before the start: accepted | no | BOOK-US-001-032 | P2 | Ambiguous boundary | low | Q7 | no duplicates found |
| AC6 | AC6-C3 | 3 h 59 before the start, or after it: refused with a message | yes | BOOK-US-001-033 | P2 | Slot lost at short notice; classic boundary error | normal | - | no duplicates found |
| AC6 | AC6-C4 | A refused cancellation leaves the appointment in place | no | BOOK-US-001-034 | P1 | Appointment lost although the patient was told it stands | normal | - | no duplicates found |
| AC6 | AC6-C5 | Page opened in time, confirmed under 4 h: refused | yes | BOOK-US-001-035 | P1 | Limit bypassed; time passing on an open page is often forgotten | low | Q6 | no duplicates found |
| AC6 | AC6-C6 | The cancelled slot is bookable by another patient | no | BOOK-US-001-036 | P2 | Slot lost for other patients; rule missing | low | Q9 | no duplicates found |
| AC6 | AC6-C7 | Appointment already cancelled: refused | yes | BOOK-US-001-037 | P2 | Inconsistent state; repeated event | low | Q17 | no duplicates found |
| AC6 | AC6-C8 | Another patient's appointment opened by its direct address: cancellation refused | yes | BOOK-US-001-038 | P1 | A third party cancels a consultation; access rule missing | low | Q5 | no duplicates found |
| AC6 | AC6-C9 | Appointment booked 3 h before its start: cancellation refused | yes | none: deferred, P3, not requested; the same refusal is covered by AC6-C3 | P3 | Same rule as AC6-C3, other data | normal | - | no duplicates found |
| AC6 | AC6-C10 | The patient is notified of the cancellation | no | BOOK-US-001-039 | P1 | Patient unsure of the result; rule missing | low | Q13 | no duplicates found |
| AC7 | AC7-C1 | R1, R3, R4: booking accepted | no | BOOK-US-001-040 | P2 | Legitimate booking blocked | normal | - | no duplicates found |
| AC7 | AC7-C2 | R2: no appointment is created | yes | BOOK-US-001-041 | P1 | Minor seen by an unauthorized practitioner | normal | - | no duplicates found |
| AC7 | AC7-C3 | R2: slot visible, refusal explained | yes | BOOK-US-001-042 | P2 | Only the explanation is at stake; rule missing | low | Q1 | no duplicates found |
| AC7 | AC7-C4 | R2 from the slot's direct address: refused | yes | BOOK-US-001-043 | P1 | Minor seen by an unauthorized practitioner, outside the normal path | normal | - | no duplicates found |
| AC7 | AC7-C5 | R1: confirmation also sent to the guardian | no | BOOK-US-001-044 | P1 | Guardian not informed | normal | - | no duplicates found |
| AC7 | AC7-C6 | Guardian's copy holds name, time and link | no | BOOK-US-001-045 | P1 | Health data and access of a minor; rule missing | low | Q3 | no duplicates found |
| AC7 | AC7-C7 | No guardian contact: booking refused | yes | BOOK-US-001-046 | P1 | Minor booked with nobody informed; rule missing | low | Q2 | no duplicates found |
| AC7 | AC7-C8 | Minor at booking, adult at the appointment date: still restricted | yes | BOOK-US-001-047 | P1 | Restriction bypassed or wrongly applied; rule missing | low | Q12 | no duplicates found |
| AC7 | AC7-C9 | The guardian is notified of a minor's cancellation | no | BOOK-US-001-048 | P1 | Guardian believes the appointment stands; rule missing | low | Q13 | no duplicates found |
| AC8 | AC8-C1 | A booking is recorded with who, what, when | no | BOOK-US-001-049 | P1 | Evidence missing | normal | - | no duplicates found |
| AC8 | AC8-C2 | A cancellation is recorded with who, what, when | no | BOOK-US-001-050 | P1 | Evidence missing | normal | - | no duplicates found |
| AC8 | AC8-C3 | Refused booking recorded | no | BOOK-US-001-051 | P1 | Evidence possibly incomplete; rule missing | low | Q4 | no duplicates found |
| AC8 | AC8-C4 | Refused cancellation recorded | no | BOOK-US-001-052 | P1 | Evidence possibly incomplete; rule missing | low | Q4 | no duplicates found |
| US | US-C1 | Journey: choose, book, find the appointment | no | BOOK-US-001-024 | P1 | Main purpose of the story | normal | - | no duplicates found |

`US` is the end-to-end journey, tagged AC1 and AC4. Duplicate scan: no `.feature` file existed in the project before this generation.

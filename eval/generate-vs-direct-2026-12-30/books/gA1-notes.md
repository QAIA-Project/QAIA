---
stepsCompleted: []
lastStep: 02-understanding
lastSaved: 2026-12-30
status: pending-validation
---
# 02 — Understanding: US-001

Knowledge base absent: the analysis rests on the source alone.

## Reformulation

A registered patient picks a specialty, sees the slots of matching practitioners and books one, so that they can consult without traveling. Booking is limited by lead time (2 hours), by a cap (3 upcoming appointments), by exclusivity (one patient per slot) and, for minors, by practitioner authorization. A successful booking sends a confirmation, copied to the legal guardian for a minor. The patient can cancel until 4 hours before the start. The main risks are a minor booked with an unauthorized practitioner, one slot given to two patients, and a wrong time or link that makes the patient miss the consultation.

## Q&A log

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

No question was answered: no user was available. An `[assumption]` below is a default applied by the skill, not one accepted by a human. For an `[open]` question, the last column is only the guess a test may be written on.

### First pass

| ID | AC | Question | Why it matters | Status | Proposed default / guess |
|---|---|---|---|---|---|
| Q1 | AC7 | A minor has no legal guardian contact on file. Is the booking refused, or accepted without the guardian copy? | Decides whether a minor can consult without the guardian being told | `[open]` (minors) | Refused |
| Q2 | AC1, AC7 | Does a minor see the slots of practitioners not authorized for minors, or are they hidden? AC1 filters on specialty only; AC7 limits booking only. | Changes both the list and the way the refusal is reached | `[open]` (minors) | Hidden, and refused if attempted anyway |
| Q3 | AC5, AC7 | Is the guardian's confirmation identical to the patient's, connection link included? | The link may give access to a medical consultation | `[open]` (minors, health data) | Identical |
| Q4 | AC6, AC7 | Is the guardian told when a minor's appointment is cancelled? | The guardian otherwise relies on an outdated confirmation | `[open]` (minors) | Yes |
| Q5 | AC8 | Are refused booking and cancellation attempts recorded, or only the successful ones? | Decides what the audit trail can prove | `[open]` (legal evidence) | Recorded, with the refusal |
| Q6 | AC6 | Who may cancel an appointment: only the patient who holds it, or also a guardian or another person? | Access boundary not stated | `[open]` (access) | Another patient is refused |
| Q7 | AC2, AC6, AC7 | Against which clock, and at which moment, are the 2-hour limit, the 4-hour limit and the practitioner's authorization checked? | A slot shown in time can be confirmed too late, or after an authorization is withdrawn | `[assumption]` | Server clock, when the request is confirmed, not when the slot is displayed; compared to the second |
| Q8 | AC6 | Is a cancellation exactly 4 hours before the start accepted? | "Up to" can be read both ways | `[assumption]` | Accepted |
| Q9 | AC3 | Which appointments count as "upcoming"? | Decides when a patient at the cap can book again | `[assumption]` | Those not cancelled whose start is still in the future |
| Q10 | AC2, AC3, AC7 | How is a refused booking reported? Only AC4 and AC6 mention informing the patient. | A silent refusal looks like a success to the patient | `[assumption]` | The patient is told the reason and no appointment is created |

### Second pass (beyond the 10-question budget; to be offered to the user)

| ID | AC | Question | Why it matters | Status | Proposed default / guess |
|---|---|---|---|---|---|
| Q11 | AC2, AC4, AC6 | Does a cancelled slot become bookable again? | Otherwise each cancellation loses a slot | `[assumption]` | Yes, for any patient, as long as AC2 is met |
| Q12 | AC5, AC8 | Where does the patient's timezone come from, and in which format are dates shown and logged? | A wrong time means a missed consultation | `[assumption]` | Timezone of the patient's profile, offset in force on the appointment date; no format is asserted |
| Q13 | AC3 | Can a patient hold two appointments that overlap in time? | The source limits the number only | `[open]` | Refused |
| Q14 | AC2, AC3, AC4, AC7 | When several refusal reasons apply at once, which one is given? | Tests with a single reason would hide the undefined case | `[assumption]` | Refused, with at least one applicable reason |
| Q15 | AC7 | Is minor status judged at booking time or at the date of the appointment? | A patient can come of age in between | `[open]` (minors) | At booking time |
| Q16 | AC1 | What is shown when no slot matches, and how does a practitioner with several specialties appear? | Empty state and multi-value filter not described | `[assumption]` | An empty list with a message; the practitioner appears under each of their specialties |
| Q17 | AC1 | What is shown before a specialty is selected, and is the selection kept when the patient returns to the list? | The filter is assumed to be set | `[assumption]` | No slot until a specialty is selected; the selection is kept |
| Q18 | AC5 | If the confirmation cannot be delivered, does the booking stand? Through which channel is it sent? | Decides whether a sending failure cancels the booking | `[assumption]` | The booking stands; no channel is asserted |
| Q19 | Story | Can a person who is not a registered patient see or book slots? | Access boundary not stated beyond "registered patient" | `[open]` (access) | Booking refused |
| Q20 | AC4 | The same patient confirms the same slot twice. What happens? | AC4 speaks of "other patients" only | `[assumption]` | One appointment only |
| Q21 | AC1 | Must booking work on a narrow screen? | No device is mentioned | `[assumption]` | Yes, tested at an assumed width of 375 px |

## Category sweep

| Category | Result |
|---|---|
| Undefined terms, units, thresholds | Q8, Q9. AC2 "at least 2 hours" is literally inclusive: answered by the source. AC3 "more than 3" is literally 3 allowed, 4 refused: answered. AC4 "immediately" is read literally: any request after the confirmation no longer offers the slot. |
| Clock / referential | Q7 (computation), Q12 (display), Q15 (minor status) |
| Contradictions between ACs | Q2 (AC1 and AC7). No knowledge base to compare with. |
| Missing behavior | Errors Q1, Q10, Q14, Q18; empty states Q16, Q17; concurrency Q20; permissions Q6, Q19 |
| Data rules | Formats Q12; uniqueness Q13, Q20; limits Q9. Rounding: not applicable here, no computed amount. |

## Adversarial pass (by AC type)

| Type | ACs | Findings |
|---|---|---|
| State machine / lifecycle | AC4, AC6 | Slot: free → booked → free again after cancellation (Q11), so a slot can be booked more than once over time. Appointment: upcoming → cancelled, or upcoming → started. Cancelled is taken as terminal: cancelling again falls outside "an upcoming appointment" (Q9). Cancelling after the start is a "later cancellation": refused by AC6. |
| Auth / tokens / permissions | AC6, AC7, AC8, Story | Q2, Q6, Q19. Minor flag changing between booking and appointment: Q15. Who may read the audit trail is not in the source; it is outside this story's promises and no test asserts it. |
| Sorting / pagination | AC1 | No order or paging is promised; none is asserted. Filter removing every result: Q16. |
| Thresholds / quantities | AC2, AC3, AC6 | Inclusive bounds: AC2 and AC3 answered, AC6 Q8. Clock: Q7. |

## Cross-AC interaction pass

| Pair | Interaction | Outcome |
|---|---|---|
| AC1 × AC4 | A booked slot leaves the filtered list | Covered by AC4 |
| AC1 × AC7 | Minor's view of the list | `[open]` Q2 |
| AC1 × AC2 | Is a slot under 2 hours shown but not bookable? | AC2 limits booking only; display is not asserted. Refusal at confirmation: `[assumption]` Q7, Q10 |
| AC2 × AC4 | Slot shown in time, confirmed under 2 hours | `[assumption]` Q7 |
| AC2 × AC6 | Slot freed by a cancellation, then under 2 hours | `[assumption]` Q11 |
| AC3 × AC4 | Losing a contested slot must not use up the cap | Covered: only a confirmed booking is an appointment |
| AC3 × AC3 | Two simultaneous bookings by a patient holding 2 | Covered by AC3: never more than 3 |
| AC3 × AC6 | Cancelling frees a place under the cap | `[assumption]` Q9 |
| AC4 × AC6 | Freed slot available to others | `[assumption]` Q11 |
| AC5 × AC7 | Content of the guardian copy | `[open]` Q3 |
| AC6 × AC7 | Guardian told of a cancellation | `[open]` Q4 |
| AC2/AC3/AC4/AC6/AC7 × AC8 | Refusals in the audit trail | `[open]` Q5 |
| AC2 × AC6 | A slot booked between 2 and 4 hours before the start can never be cancelled | Consequence of both rules as written; covered by AC6 (refused) |

## Triple-AC contradiction pass

| Triplet | Intersection | Outcome |
|---|---|---|
| AC7 (restricted) × AC1 (filter) × AC5/AC4 (what the patient is told) | A minor filters a specialty where every practitioner is unauthorized for minors: empty list, or slots that are refused once attempted? | `[open]` Q2, with the empty state of Q16 |
| AC3 (cap) × AC4 (exclusivity) × AC7 (minors) | A slot is taken, the patient is at the cap, and the practitioner is unauthorized: which reason is given? | `[assumption]` Q14 |
| AC6 (cancel) × AC4 (release) × AC2 (lead time) | A slot cancelled at 4 hours is free, then falls under 2 hours | `[assumption]` Q11: AC2 still applies |

No anti-disclosure rule is stated in this US, so the restricted / scoped / undisclosed pattern does not apply in its strict form.

## Knowledge capture

Nothing to offer: no answer was given.

## Validation record

⚠ VALIDATION — 21 questions: **not answered** (non-interactive run). Recorded as `simulated`. 12 defaults applied as `[assumption]`, 9 questions left `[open]`.


---

---
stepsCompleted: []
lastStep: 07-emission
lastSaved: 2026-12-30
status: pending-validation
---
# Synthesis — US-001, Book a teleconsultation appointment

- **Date**: 2026-12-30
- **Status**: awaiting human review. No validation point was answered in this run.
- **Scenarios**: 59 (5 of them outlines), giving 65 executable cases
- **By priority** (cases, journey excluded): P1 32, P2 32, P3 0; plus 1 `@smoke` journey, rated P1
- **By level**: 65 `e2e`, 0 `api`
- **Negative-path coverage**: 27 / 27 required-negative conditions covered
- **Negative ratio** (bias signal, not a gate): 27 / 64 = 0.42
- **Boundary conditions covered**: 10 / 10
- **AC coverage**: 8 / 8
- **Low confidence**: 28 scenarios
- **Open questions**: 9; assumptions: 12
- **Knowledge base absent**: vocabulary was unified within the book only.
- **Background**: none; no precondition holds for every scenario of a file.

## Questions to answer

An unanswered question leaves its scenarios testing a guess. "Open" means that no default is safe.

| ID | AC | Question | Status | What the scenarios assume | Scenarios |
|---|---|---|---|---|---|
| Q1 | AC7 | A minor has no legal guardian contact on file. Is the booking refused, or accepted without the guardian copy? | open (minors) | Refused | 049 |
| Q2 | AC1, AC7 | Does a minor see the slots of practitioners not authorized for minors, or are they hidden? AC1 filters on specialty only; AC7 limits booking only. | open (minors) | Hidden, and refused if attempted anyway | 050 |
| Q3 | AC5, AC7 | Is the guardian's confirmation identical to the patient's, connection link included? | open (minors, health data) | Identical | 051 |
| Q4 | AC6, AC7 | Is the guardian told when a minor's appointment is cancelled? | open (minors) | Yes | 052 |
| Q5 | AC8 | Are refused booking and cancellation attempts recorded, or only the successful ones? | open (legal evidence) | Recorded, with the refusal | 058, 059 |
| Q6 | AC6 | Who may cancel an appointment: only the patient who holds it, or also a guardian or another person? | open (access) | Another patient is refused | 039 |
| Q7 | AC2, AC6, AC7 | Against which clock, and at which moment, are the 2-hour limit, the 4-hour limit and the practitioner's authorization checked? | assumption | Server clock, when the request is confirmed, not when the slot is displayed; compared to the second | 009, 010, 042, 055 |
| Q8 | AC6 | Is a cancellation exactly 4 hours before the start accepted? | assumption | Accepted | 033 |
| Q9 | AC3 | Which appointments count as "upcoming"? | assumption | Those not cancelled whose start is still in the future | 014, 015, 040 |
| Q10 | AC2, AC3, AC7 | How is a refused booking reported? Only AC4 and AC6 mention informing the patient. | assumption | The patient is told the reason and no appointment is created | 011, 017, 054 |
| Q11 | AC2, AC4, AC6 | Does a cancelled slot become bookable again? | assumption | Yes, for any patient, as long as AC2 is met | 037, 038 |
| Q12 | AC5, AC8 | Where does the patient's timezone come from, and in which format are dates shown and logged? | assumption | Timezone of the patient's profile, offset in force on the appointment date; no format is asserted | 029 |
| Q13 | AC3 | Can a patient hold two appointments that overlap in time? | open | Refused | 018 |
| Q14 | AC2, AC3, AC4, AC7 | When several refusal reasons apply at once, which one is given? | assumption | Refused, with at least one applicable reason | 020 |
| Q15 | AC7 | Is minor status judged at booking time or at the date of the appointment? | open (minors) | At booking time | 053 |
| Q16 | AC1 | What is shown when no slot matches, and how does a practitioner with several specialties appear? | assumption | An empty list with a message; the practitioner appears under each of their specialties | 004 |
| Q17 | AC1 | What is shown before a specialty is selected, and is the selection kept when the patient returns to the list? | assumption | No slot until a specialty is selected; the selection is kept | none (P3, deferred) |
| Q18 | AC5 | If the confirmation cannot be delivered, does the booking stand? Through which channel is it sent? | assumption | The booking stands; no channel is asserted | 031 |
| Q19 | Story | Can a person who is not a registered patient see or book slots? | open (access) | Booking refused | 026 |
| Q20 | AC4 | The same patient confirms the same slot twice. What happens? | assumption | One appointment only | 025 |
| Q21 | AC1 | Must booking work on a narrow screen? | assumption | Yes, tested at an assumed width of 375 px | none (P3, deferred) |

## Arbitrations pending

Everything below was passed without a human (`simulated`).

| ID | Point |
|---|---|
| G1 | US-ID US-001 kept from the source title |
| G2 | captured document and version taken as the right ones |
| G3 | extraction taken as written |
| G4 | 21 questions unanswered: 12 defaults applied, 9 left open |
| G5 | technique map and conditions not reviewed |
| G6 | ISO 8601 oracle not applied, for lack of an answer |
| G7 | priorities proposed but not arbitrated |
| G8 | scope P1 + P2 applied; 6 P3 conditions deferred |
| G9 | duplicate scan: nothing to reuse |
| G10 | synthesis not reviewed |
| G11 | export location and deliverables: defaults applied |

All priorities need arbitration. Start with those resting on an open question: AC3-C7, AC4-C6, AC6-C8, AC7-C7, AC7-C8, AC7-C9, AC7-C10, AC7-C11, AC8-C3, AC8-C4.

## Review order

Low confidence first, then P1, then P2.

| Scenario | Title | Priority | Confidence |
|---|---|---|---|
| BOOK-US-001-009 | A slot displayed in time but confirmed too late is refused | P1 | low (Q7) |
| BOOK-US-001-018 | A slot overlapping an appointment already held is refused | P1 | low (Q13) |
| BOOK-US-001-025 | Confirming the same slot twice creates one appointment only | P1 | low (Q20) |
| BOOK-US-001-026 | A person who is not a registered patient cannot book | P1 | low (Q19) |
| BOOK-US-001-029 | The confirmed time takes a coming clock change into account | P1 | low (Q12) |
| BOOK-US-001-031 | The appointment stands when the confirmation cannot be sent | P1 | low (Q18) |
| BOOK-US-001-033 | An appointment starting exactly 4 hours later can be cancelled | P1 | low (Q8) |
| BOOK-US-001-039 | A patient cannot cancel another patient's appointment | P1 | low (Q6) |
| BOOK-US-001-042 | A cancellation prepared in time but sent too late is refused | P1 | low (Q7) |
| BOOK-US-001-049 | A minor without a legal guardian's contact cannot book | P1 | low (Q1) |
| BOOK-US-001-050 | Slots of practitioners not authorized for minors are hidden from a minor | P1 | low (Q2) |
| BOOK-US-001-051 | The legal guardian's confirmation contains the connection link | P1 | low (Q3) |
| BOOK-US-001-052 | The legal guardian is told when a minor's appointment is cancelled | P1 | low (Q4) |
| BOOK-US-001-053 | A patient who comes of age before the appointment is still treated as a minor | P1 | low (Q15) |
| BOOK-US-001-055 | An authorization withdrawn after the slot was displayed prevents the booking | P1 | low (Q7) |
| BOOK-US-001-058 | A refused booking is recorded in the audit trail | P1 | low (Q5) |
| BOOK-US-001-059 | A refused cancellation is recorded in the audit trail | P1 | low (Q5) |
| BOOK-US-001-004 | A practitioner with two specialties is found under each of them | P2 | low (Q16) |
| BOOK-US-001-010 | A late clock on the patient's device does not extend the limit | P2 | low (Q7) |
| BOOK-US-001-011 | A patient refused under the 2-hour limit is told the reason | P2 | low (Q10) |
| BOOK-US-001-014 | Past appointments do not count towards the cap | P2 | low (Q9) |
| BOOK-US-001-015 | A cancelled appointment frees a place under the cap | P2 | low (Q9) |
| BOOK-US-001-017 | A patient refused at the cap is told the reason | P2 | low (Q10) |
| BOOK-US-001-020 | A booking refused for two reasons gives at least one of them | P2 | low (Q14) |
| BOOK-US-001-037 | A cancelled slot is offered again to other patients | P2 | low (Q11) |
| BOOK-US-001-038 | A cancelled slot still follows the 2-hour booking limit | P2 | low (Q11) |
| BOOK-US-001-040 | An appointment already cancelled cannot be cancelled again | P2 | low (Q9) |
| BOOK-US-001-054 | A minor refused by the authorization rule is told the reason | P2 | low (Q10) |
| BOOK-US-001-001 | From choosing a specialty to a confirmed appointment | P1 | normal |
| BOOK-US-001-006 | A slot starting exactly 2 hours later can be booked | P1 | normal |
| BOOK-US-001-007 | A slot starting just under 2 hours later is refused | P1 | normal |
| BOOK-US-001-016 | Two bookings confirmed at once cannot exceed the cap | P1 | normal |
| BOOK-US-001-022 | A slot already booked by another patient is refused | P1 | normal |
| BOOK-US-001-023 | Only one of two simultaneous bookings of a slot succeeds | P1 | normal |
| BOOK-US-001-028 | The confirmation gives the date and time in the patient's timezone | P1 | normal |
| BOOK-US-001-030 | The confirmation contains a connection link | P1 | normal |
| BOOK-US-001-034 | An appointment starting just under 4 hours later cannot be cancelled | P1 | normal |
| BOOK-US-001-044 | A minor cannot book with a practitioner not authorized for minors | P1 | normal |
| BOOK-US-001-046 | The confirmation of a minor's booking is also sent to the legal guardian | P1 | normal |
| BOOK-US-001-056 | A booking is recorded in the audit trail | P1 | normal |
| BOOK-US-001-057 | A cancellation is recorded in the audit trail | P1 | normal |
| BOOK-US-001-002 | Slots of a practitioner of the selected specialty are shown | P2 | normal |
| BOOK-US-001-003 | Slots of a practitioner of another specialty are not shown | P2 | normal |
| BOOK-US-001-005 | A slot starting just over 2 hours later can be booked | P2 | normal |
| BOOK-US-001-008 | A slot that has already started is refused | P2 | normal |
| BOOK-US-001-012 | A patient below the cap can book | P2 | normal |
| BOOK-US-001-013 | A patient with 3 upcoming appointments cannot book a fourth | P2 | normal |
| BOOK-US-001-019 | Losing a contested slot does not use up a place under the cap | P2 | normal |
| BOOK-US-001-021 | A booked slot is no longer offered to other patients | P2 | normal |
| BOOK-US-001-024 | The patient who loses a slot is told it is gone | P2 | normal |
| BOOK-US-001-027 | The confirmation gives the practitioner's name | P2 | normal |
| BOOK-US-001-032 | An appointment starting just over 4 hours later can be cancelled | P2 | normal |
| BOOK-US-001-035 | A late cancellation is refused with an explanatory message | P2 | normal |
| BOOK-US-001-036 | An appointment that has started cannot be cancelled | P2 | normal |
| BOOK-US-001-041 | An appointment booked 3 hours before its start cannot be cancelled | P2 | normal |
| BOOK-US-001-043 | A minor can book with a practitioner authorized for minors | P2 | normal |
| BOOK-US-001-045 | An adult can book whatever the practitioner's authorization for minors | P2 | normal |
| BOOK-US-001-047 | A minor also receives the confirmation in person | P2 | normal |
| BOOK-US-001-048 | The confirmation of an adult's booking is not sent to a former guardian | P2 | normal |

## By technique

| Technique | ACs | Scenarios | Justification |
|---|---|---|---|
| ep | AC1, AC2, AC3, AC5, AC6, AC8 | 12 | inputs or states treated alike |
| boundary | AC2, AC3, AC5, AC6, AC7 | 10 | time limits, cap, clock change, coming of age |
| error-guessing | AC2, AC3, AC4, AC5, AC6, AC7, AC8 | 17 | concurrency, stale pages, failures and messages, from the ambiguity log |
| state-transition | AC3, AC4, AC6 | 7 | lifecycle of slots and appointments |
| decision-table | AC3, AC4, AC6, AC7 | 12 | who may do what, minors × authorization, combined refusals |
| scenario-based (`@smoke`) | AC1, AC4 | 1 | the goal of the story, end to end |

No case is grounded in an external standard: the ISO 8601 proposal was not answered.

## Priority rationale

One line per condition in the Rationale column of [coverage-matrix.md](coverage-matrix.md).

## Coverage gaps

- Deferred, P3, not requested: AC1-C4 (no slot matches: empty list with a message); AC1-C5 (no specialty selected yet: no slot shown); AC1-C6 (changing the specialty replaces the list); AC1-C7 (selection kept when the patient returns to the list); AC1-C9 (booking on a narrow screen (375 px assumed)); AC5-C6 (refused booking: no confirmation is sent).
- Direct requests that bypass the interface: they need an API description.
- Changing or moving an appointment: absent from the source.
- Access to the audit trail and its retention: absent from the source.

## Out-of-slice dependencies

No sibling story is named in the source. These terms are used without being defined: patient registration, practitioner specialties, slot publication, patient's timezone, connection link, minor flag, authorization for minors, legal guardian's contact, audit trail storage.


---

---
stepsCompleted: []
lastStep: 07-emission
lastSaved: 2026-12-30
status: pending-validation
---
# Coverage matrix — US-001

Priorities are proposed, not arbitrated.

| AC | Condition | Description | Req-neg | Scenario | Priority | Rationale | Confidence | Reuse notes |
|---|---|---|---|---|---|---|---|---|
| AC1 | AC1-C1 | Matching specialty: the practitioner's slots are shown |  | BOOK-US-001-002 | P2 | Without it no slot can be found; new filter logic | normal | no duplicates found |
| AC1 | AC1-C2 | Other specialty: the practitioner's slots are not shown |  | BOOK-US-001-003 | P2 | Wrong specialty booked; new filter logic | normal | no duplicates found |
| AC1 | AC1-C3 | Practitioner with two specialties: shown under each |  | BOOK-US-001-004 | P2 | Available slots would be missed; multi-value case is unspecified | low (Q16, assumption) | no duplicates found |
| AC1 | AC1-C4 | No slot matches: empty list with a message |  | deferred, P3, not requested | P3 | Confusing screen only | low (Q16, assumption) | no duplicates found |
| AC1 | AC1-C5 | No specialty selected yet: no slot shown |  | deferred, P3, not requested | P3 | Extra slots on screen, no wrong booking by itself | low (Q17, assumption) | no duplicates found |
| AC1 | AC1-C6 | Changing the specialty replaces the list |  | deferred, P3, not requested | P3 | Stale list possible, but simple logic | normal | no duplicates found |
| AC1 | AC1-C7 | Selection kept when the patient returns to the list |  | deferred, P3, not requested | P3 | Convenience only | low (Q17, assumption) | no duplicates found |
| AC1 | AC1-C8 | Journey: from choosing a specialty to a confirmed appointment |  | BOOK-US-001-001 | P1 | The whole purpose of the story; crosses several rules | normal | no duplicates found |
| AC1 | AC1-C9 | Booking on a narrow screen (375 px assumed) |  | deferred, P3, not requested | P3 | No device named in the source | low (Q21, assumption) | no duplicates found |
| AC2 | AC2-C1 | Start 2 h + 1 s away: accepted |  | BOOK-US-001-005 | P2 | Valid bookings lost; time arithmetic | normal | no duplicates found |
| AC2 | AC2-C2 | Start exactly 2 h away: accepted |  | BOOK-US-001-006 | P1 | Exact bound, the usual place for an off-by-one | normal | no duplicates found |
| AC2 | AC2-C3 | Start 2 h - 1 s away: refused | yes | BOOK-US-001-007 | P1 | Practitioner not given the notice; exact bound | normal | no duplicates found |
| AC2 | AC2-C4 | Slot already started: refused | yes | BOOK-US-001-008 | P2 | Unusable appointment; time arithmetic | normal | no duplicates found |
| AC2 | AC2-C5 | Slot displayed in time but confirmed too late: refused | yes | BOOK-US-001-009 | P1 | Limit checked only at display is a common defect | low (Q7, assumption) | no duplicates found |
| AC2 | AC2-C6 | Patient's device clock is late: the limit still applies | yes | BOOK-US-001-010 | P2 | Limit could be bypassed by a wrong clock | low (Q7, assumption) | no duplicates found |
| AC2 | AC2-C7 | Refusal under 2 h: the patient is told the reason | yes | BOOK-US-001-011 | P2 | Patient may believe the booking succeeded | low (Q10, assumption) | no duplicates found |
| AC3 | AC3-C1 | 2 upcoming appointments: a third is accepted |  | BOOK-US-001-012 | P2 | Patient wrongly blocked; counting logic | normal | no duplicates found |
| AC3 | AC3-C2 | 3 upcoming appointments: a fourth is refused | yes | BOOK-US-001-013 | P2 | Cap not enforced; counting logic | normal | no duplicates found |
| AC3 | AC3-C3 | Past appointments do not count |  | BOOK-US-001-014 | P2 | Regular patients would be blocked for good | low (Q9, assumption) | no duplicates found |
| AC3 | AC3-C4 | A cancelled appointment frees a place |  | BOOK-US-001-015 | P2 | Patient wrongly blocked after cancelling | low (Q9, assumption) | no duplicates found |
| AC3 | AC3-C5 | 2 upcoming, two bookings confirmed at once: only one accepted | yes | BOOK-US-001-016 | P1 | Concurrent logic | normal | no duplicates found |
| AC3 | AC3-C6 | Refusal at the cap: the patient is told the reason | yes | BOOK-US-001-017 | P2 | Patient cannot tell what to do | low (Q10, assumption) | no duplicates found |
| AC3 | AC3-C7 | New appointment overlapping an existing one: refused | yes | BOOK-US-001-018 | P1 | Patient cannot attend both; rule is open | low (Q13, open) | no duplicates found |
| AC3 | AC3-C8 | Losing a contested slot does not use up a place |  | BOOK-US-001-019 | P2 | Patient wrongly blocked; failure path | normal | no duplicates found |
| AC3 | AC3-C9 | Two refusal reasons at once: refused with at least one of them | yes | BOOK-US-001-020 | P2 | Precedence is unspecified | low (Q14, assumption) | no duplicates found |
| AC4 | AC4-C1 | Booked slot is no longer offered to others |  | BOOK-US-001-021 | P2 | Patients are led to a dead end | normal | no duplicates found |
| AC4 | AC4-C2 | Slot already booked: a second patient is refused | yes | BOOK-US-001-022 | P1 | Two patients at the same consultation | normal | no duplicates found |
| AC4 | AC4-C3 | Two patients confirm at once: only one accepted | yes | BOOK-US-001-023 | P1 | Two patients at the same consultation; concurrent logic | normal | no duplicates found |
| AC4 | AC4-C4 | The losing patient is told the slot is gone | yes | BOOK-US-001-024 | P2 | Patient may believe the booking succeeded | normal | no duplicates found |
| AC4 | AC4-C5 | Same patient confirms twice: one appointment |  | BOOK-US-001-025 | P1 | Uses up the cap; repeated submission is a common defect | low (Q20, assumption) | no duplicates found |
| AC4 | AC4-C6 | Person who is not a registered patient: booking refused | yes | BOOK-US-001-026 | P1 | Access to a health service; boundary is open | low (Q19, open) | no duplicates found |
| AC5 | AC5-C1 | Confirmation contains the practitioner's name |  | BOOK-US-001-027 | P2 | Patient does not know whom they will see | normal | no duplicates found |
| AC5 | AC5-C2 | Confirmation gives date and time in the patient's timezone |  | BOOK-US-001-028 | P1 | A wrong time means a missed consultation | normal | no duplicates found |
| AC5 | AC5-C3 | Clock change between booking and appointment: local time is right |  | BOOK-US-001-029 | P1 | Missed consultation; clock changes are error-prone | low (Q12, assumption) | no duplicates found |
| AC5 | AC5-C4 | Confirmation contains a connection link |  | BOOK-US-001-030 | P1 | No link, no consultation | normal | no duplicates found |
| AC5 | AC5-C5 | Confirmation cannot be sent: the appointment stands |  | BOOK-US-001-031 | P1 | Failure path not described | low (Q18, assumption) | no duplicates found |
| AC5 | AC5-C6 | Refused booking: no confirmation is sent |  | deferred, P3, not requested | P3 | Misleading message, no lost appointment | normal | no duplicates found |
| AC6 | AC6-C1 | Start 4 h + 1 s away: cancellation accepted |  | BOOK-US-001-032 | P2 | Patient wrongly held to an appointment | normal | no duplicates found |
| AC6 | AC6-C2 | Start exactly 4 h away: cancellation accepted |  | BOOK-US-001-033 | P1 | Exact bound, wording can be read both ways | low (Q8, assumption) | no duplicates found |
| AC6 | AC6-C3 | Start 4 h - 1 s away: cancellation refused | yes | BOOK-US-001-034 | P1 | Practitioner loses the slot; exact bound | normal | no duplicates found |
| AC6 | AC6-C4 | Late cancellation: an explanatory message is shown | yes | BOOK-US-001-035 | P2 | Patient does not know they are still expected | normal | no duplicates found |
| AC6 | AC6-C5 | Appointment already started: cancellation refused | yes | BOOK-US-001-036 | P2 | Wrong attendance record | normal | no duplicates found |
| AC6 | AC6-C6 | Cancelled slot is offered again |  | BOOK-US-001-037 | P2 | Consultation time lost | low (Q11, assumption) | no duplicates found |
| AC6 | AC6-C7 | Cancelled slot now under 2 h away: booking refused | yes | BOOK-US-001-038 | P2 | Freed slots could escape the 2-hour rule | low (Q11, assumption) | no duplicates found |
| AC6 | AC6-C8 | Another patient tries to cancel: refused | yes | BOOK-US-001-039 | P1 | Loss of care caused by a third party; boundary is open | low (Q6, open) | no duplicates found |
| AC6 | AC6-C9 | Appointment already cancelled: second cancellation refused | yes | BOOK-US-001-040 | P2 | Little harm; transition is unspecified | low (Q9, assumption) | no duplicates found |
| AC6 | AC6-C10 | Appointment booked 3 h before its start: cancellation refused | yes | BOOK-US-001-041 | P2 | Two time rules meet | normal | no duplicates found |
| AC6 | AC6-C11 | Page opened in time but cancellation sent too late: refused | yes | BOOK-US-001-042 | P1 | Limit checked only at display is a common defect | low (Q7, assumption) | no duplicates found |
| AC7 | AC7-C1 | Minor, authorized practitioner: accepted |  | BOOK-US-001-043 | P2 | Minor deprived of care; simple rule | normal | no duplicates found |
| AC7 | AC7-C2 | Minor, unauthorized practitioner: refused | yes | BOOK-US-001-044 | P1 | Safety of minors | normal | no duplicates found |
| AC7 | AC7-C3 | Adult, unauthorized practitioner: accepted |  | BOOK-US-001-045 | P2 | Rule for minors could spill over to adults | normal | no duplicates found |
| AC7 | AC7-C4 | Adult, authorized practitioner: accepted |  | BOOK-US-001-045 | P2 | Rule for minors could spill over to adults | normal | no duplicates found |
| AC7 | AC7-C5 | Minor: the confirmation is also sent to the guardian |  | BOOK-US-001-046 | P1 | Guardian not told of a minor's consultation | normal | no duplicates found |
| AC7 | AC7-C6 | Adult: no confirmation is sent to a former guardian |  | BOOK-US-001-048 | P2 | Private information sent to a third party | normal | no duplicates found |
| AC7 | AC7-C7 | Minor without guardian contact: booking refused | yes | BOOK-US-001-049 | P1 | Minor consults without guardian told; rule is open | low (Q1, open) | no duplicates found |
| AC7 | AC7-C8 | Minor: slots of unauthorized practitioners are hidden |  | BOOK-US-001-050 | P1 | Dead ends for the minor; rule is open | low (Q2, open) | no duplicates found |
| AC7 | AC7-C9 | The guardian's confirmation contains the connection link |  | BOOK-US-001-051 | P1 | Access to a minor's consultation; rule is open | low (Q3, open) | no duplicates found |
| AC7 | AC7-C10 | The guardian is told of the cancellation |  | BOOK-US-001-052 | P1 | Guardian relies on an outdated confirmation | low (Q4, open) | no duplicates found |
| AC7 | AC7-C11 | Minor at booking, adult at the appointment: unauthorized practitioner refused | yes | BOOK-US-001-053 | P1 | Safety of minors; rule is open | low (Q15, open) | no duplicates found |
| AC7 | AC7-C12 | Refusal for a minor: the patient is told the reason | yes | BOOK-US-001-054 | P2 | Patient cannot tell what to do | low (Q10, assumption) | no duplicates found |
| AC7 | AC7-C13 | Authorization withdrawn after display: booking refused | yes | BOOK-US-001-055 | P1 | Safety of minors; stale display | low (Q7, assumption) | no duplicates found |
| AC7 | AC7-C14 | Minor: the patient also receives the confirmation |  | BOOK-US-001-047 | P2 | Copy to the guardian could replace the original | normal | no duplicates found |
| AC8 | AC8-C1 | Booking recorded with who, what and when |  | BOOK-US-001-056 | P1 | Lost evidence; side effect easily omitted | normal | no duplicates found |
| AC8 | AC8-C2 | Cancellation recorded with who, what and when |  | BOOK-US-001-057 | P1 | Lost evidence; side effect easily omitted | normal | no duplicates found |
| AC8 | AC8-C3 | Refused booking recorded |  | BOOK-US-001-058 | P1 | Incomplete evidence; rule is open | low (Q5, open) | no duplicates found |
| AC8 | AC8-C4 | Refused cancellation recorded |  | BOOK-US-001-059 | P1 | Incomplete evidence; rule is open | low (Q5, open) | no duplicates found |

Duplicate scan: the project root held no `.feature` file before this generation, and no other test directory was designated.

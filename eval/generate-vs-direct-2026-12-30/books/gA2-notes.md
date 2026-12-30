---
stepsCompleted: [00-ingest, 01-review]
lastStep: 02-understand
lastSaved: 2026-12-30
status: pending-validation
---
# 02-understanding — US-001 Book a teleconsultation appointment

Knowledge base absent (`.qaia/knowledge/` does not exist): analysis rests on the source alone.

## Reformulation

A registered patient picks a specialty, sees the matching practitioners' slots and books one for a
remote consultation. The system enforces a 2-hour lead time, a cap of 3 upcoming appointments and
exclusive ownership of a slot, then sends a confirmation holding what the patient needs to attend.
Patients can withdraw up to 4 hours before the start. Minors are restricted to authorized
practitioners and their guardian is kept informed. Main risks: two patients on one slot, a minor
booked with a practitioner not authorized for minors, a patient missing a consultation because of
a wrong local time, and an audit trail that cannot establish what happened.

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

No human was available: no question below was answered. Every outcome is **simulated** and pending
validation. For `[open]` items the "proposed" column is a guess that is tested, not a decision.

### Pass 1 — highest impact

| ID | AC | Question | Why it matters for testing | Proposed answer | Outcome |
|---|---|---|---|---|---|
| Q1 | AC7 | A minor has no guardian contact on file: is the booking refused, or accepted without the guardian copy? | The mandatory guardian copy cannot be sent; opposite oracles | Refused, with an explanation | `[open]` (minors) |
| Q2 | AC7, AC1 | Does a minor see slots of practitioners not authorized for minors (and get refused), or are they hidden? | Decides whether the check is on the list, on the booking, or both | Hidden from the list | `[open]` (minors) |
| Q3 | AC8 | Are *refused* booking and cancellation attempts recorded in the audit trail? | "All booking and cancellation events" can include or exclude refusals | Recorded, marked as refused | `[open]` (legal evidence) |
| Q4 | AC6, AC4 | Does a cancelled appointment's slot become bookable again? | AC4 only describes a slot becoming unavailable | Yes, immediately, subject to AC2 | `[assumption]` |
| Q5 | AC6 | Is a cancellation at exactly 4 h 00 before the start accepted? | "up to 4 hours before" does not state the bound explicitly | Accepted (inclusive) | `[assumption]` |
| Q6 | AC2, AC6 | Against which clock, and at which moment, are the 2 h and 4 h measured? | A slot can be eligible when displayed and too close when confirmed | Server clock, when the patient confirms the action | `[assumption]` |
| Q7 | AC3 | What is an "upcoming" appointment: does a cancelled one, or one already started, still count towards the 3? | Decides when a 4th booking becomes possible | Only non-cancelled appointments whose start is in the future count | `[assumption]` |
| Q8 | AC4 | Is a slot held for a patient while they review it, before confirming? | Decides who wins when A opens first and B confirms first | No hold: the first confirmation wins | `[assumption]` |
| Q9 | AC1 | Can a visitor who is not signed in see the available slots? | Access boundary not stated; the story only names a registered patient | No: sign-in required | `[open]` (access boundary) |
| Q10 | AC6 | Who besides the patient may cancel an appointment (another patient, the guardian of a minor)? | "A patient can cancel an upcoming appointment" does not say *their own* | Nobody but the patient, guardian included (literal reading of AC6) | `[open]` (health-data access, minors) |

### Pass 2

| ID | AC | Question | Why it matters for testing | Proposed answer | Outcome |
|---|---|---|---|---|---|
| Q11 | AC6, AC7 | When a minor's appointment is cancelled, is the guardian informed? | The guardian was told of the booking and may rely on it | Yes, informed | `[open]` (minors) |
| Q12 | AC7 | The practitioner's authorization for minors is withdrawn after a minor has booked: does the appointment stand? | AC7 is phrased for the booking moment only | The appointment stands | `[open]` (minors) |
| Q13 | AC8 | What exactly do "who, what, when" contain (account or person, appointment reference, time reference)? | No precise oracle on field format is possible | Acting account, event type with its appointment, time of the event with its UTC offset | `[open]` (legal evidence) |
| Q14 | AC3 | May a patient hold two appointments that overlap in time? | No rule forbids it; a tester would otherwise dodge it by choosing distinct times | Refused | `[open]` (product policy) |
| Q15 | AC5 | Which is "the patient's timezone": the one in the profile or the device's? | Two different expected times for a travelling patient | The profile's | `[assumption]` |
| Q16 | AC1 | What is shown when no slot matches the selected specialty? | Empty state not described | An empty list with a message saying no slot is available | `[assumption]` |
| Q17 | AC5 | The confirmation cannot be delivered: does the booking stand? | AC5 ties the confirmation to a successful booking | The booking stands | `[assumption]` |
| Q18 | AC2, AC3, AC7 | Is the patient told why a booking is refused, and which reason is given when several apply? | Only AC4 and AC6 require an explanation | Told the reason; when several apply, any one applicable reason is acceptable | `[assumption]` |
| Q19 | AC1 | Is a practitioner with several specialties listed under each of them? | "whose specialty" is singular | Yes | `[assumption]` |
| Q20 | AC4 | The same patient confirms the same slot twice (double tap, or going back and confirming again): what results? | AC4 only speaks of *other* patients | One single appointment | `[assumption]` |
| Q21 | AC7, AC5 | The guardian's copy cannot be delivered while the patient's can: does the minor's booking stand? | Q17's default is not safe when a minor is involved | The booking stands | `[open]` (minors) |

Totals: 21 questions — 0 answered, 11 `[assumption]`, 10 `[open]`.

Answered literally by the source, so not asked: the 2 h bound is inclusive ("at least 2 hours",
AC2); the cap allows exactly 3 ("cannot hold more than 3", AC3).

Out-of-slice (not questions on this story): how the minor flag, the practitioner authorization and
the guardian contact are maintained; slot publication; the teleconsultation session itself.

## Category sweep (step 2)

- **Undefined terms, units, thresholds** — Q5, Q7, Q13, Q19
- **Durations: which clock** — Q6 (computation, AC2/AC6), Q15 (display, AC5)
- **Contradictions between ACs** — none found between two ACs; Q2 comes from their combination. No knowledge base to contradict
- **Missing behavior** — error paths Q1, Q17, Q18, Q21; empty state Q16; concurrency Q8, Q20; permissions Q9, Q10
- **Unspecified data rules** — formats Q13; uniqueness Q14. Rounding: not applicable, thresholds are whole hours compared to an instant. Display format of the date/time in AC5: not specified, so no scenario asserts a format, only the instant shown in the patient's local time

## Adversarial pass (by AC type)

- **AC1 — filtering** — filter removing 100 % of results: Q16; multi-valued key: Q19. Sort order and pagination of the slots are not mentioned in the source: no scenario asserts an order
- **AC2 — threshold** — bound inclusive per the wording; clock and moment: Q6
- **AC3 — quantity** — bound stated; what is counted: Q7; overlap: Q14
- **AC4 — state/concurrency** — hold before confirmation: Q8; repeated confirmation by the same patient: Q20; re-entrance (available → booked → available): Q4
- **AC5 — notification** — timezone: Q15; delivery failure: Q17
- **AC6 — lifecycle and threshold** — bound: Q5; clock: Q6; forbidden transition: cancelling an already cancelled appointment cannot apply to an *upcoming* appointment (Q7 reading), covered as such; access: Q10
- **AC7 — permissions** — list or booking check: Q2; missing guardian contact: Q1; revocation after booking: Q12; guardian copy undeliverable: Q21; guardian acting for the minor: Q10
- **AC8 — evidence** — refused attempts: Q3; content: Q13
- **Authentication** — Q9. Token expiry / revocation: not applicable, no token or session rule in this US

## Cross-AC interaction pass

| Pair | Interaction | Status |
|---|---|---|
| AC1 × AC4 | A booked slot disappears from other patients' lists | covered by AC4 |
| AC1 × AC7 | Specialty matches, practitioner not authorized for minors | `[open]` Q2 |
| AC2 × AC6 | Slot freed at 4 h before start is still at least 2 h away, so can be rebooked | `[assumption]` Q4 |
| AC2 × AC4 | Slot displayed when eligible, confirmed when under 2 h | `[assumption]` Q6 |
| AC3 × AC6 | Cancelling one of 3 frees a place in the cap | `[assumption]` Q7 |
| AC3 × AC6 (boundary) | 3 held, all under 4 h from start: none can be cancelled, a 4th stays refused until one starts | covered by AC3 + AC6; end of counting `[assumption]` Q7 |
| AC3 × AC4 | A lost slot must not count towards the loser's cap | covered: no booking was made |
| AC4 × AC5 | The loser receives no confirmation | covered by AC5 ("on successful booking") |
| AC5 × AC7 | The guardian's copy is the same confirmation | covered by AC7 ("the confirmation is also sent"); delivery failure `[open]` Q21 |
| AC6 × AC7 | Cancellation of a minor's appointment | `[open]` Q10, Q11 |
| AC4/AC6 × AC8 | Refused attempts in the trail | `[open]` Q3 |

## Triple-AC contradiction pass

- **AC1 (scoping) × AC7 (restricted) × AC4 (telling the patient the slot is gone)** — a minor filters on a specialty in which the only free slots belong to non-authorized practitioners. Empty list, visible but refused, or "gone"? Each rule is clear alone; the triple is undecided. Folded into Q2, with the empty-state wording in Q16.
- **AC2 × AC4 × AC6** — a slot freed by a cancellation re-enters availability. An accepted cancellation is at least 4 h ahead, so the 2 h rule never blocks it at that instant. No contradiction; depends on Q4.
- **AC3 × AC4 × AC7** — several refusal reasons at once (cap reached, slot gone, not authorized). Which reason is shown is undecided: Q18.

## Knowledge capture

No answer was given, so no reusable rule to propose.


---

---
stepsCompleted: [00-ingest, 01-review, 02-understand, 03-design, 04-prioritize]
lastStep: 05-generate
lastSaved: 2026-12-30
status: pending-validation
---
# Synthesis — US-001 Book a teleconsultation appointment

**No human took part in this run.** Every validation point was passed on its default and is pending. The priorities are not fit for a production go/no-go until someone reviews them.

| | |
|---|---|
| Date | 2026-12-30 |
| Scenarios | 49 blocks (13 outlines), 68 executable cases |
| Cases by priority (journey excluded) | P1: 36, P2: 31, P3: 0 |
| Journey (`@smoke`) | 1 |
| Level | e2e: 68, api: 0 |
| Acceptance criteria covered | 8 / 8 |
| Conditions covered | 51 / 52 (1 deferred, P3) |
| Required negatives covered | 20 / 20 |
| Negative ratio (signal only) | 22 / 67 = 0.33 |
| Low-confidence scenarios | 26 of 49 (33 cases) |
| Open questions / assumptions | 10 / 11 |
| Knowledge base | absent; vocabulary was unified within the book only |

Boundary coverage, counted separately: 11 cases, on AC2, AC3 and AC6.

Scenarios with a refusal, by AC: AC1 1, AC2 4, AC3 4, AC4 2, AC6 5, AC7 4. AC5 (content of the confirmation) and AC8 (recording) have no refusal path of their own, which lowers the ratio without leaving a gap.

## Questions to answer

Each answer confirms or overturns the scenarios listed. For open questions, the tested behaviour is a guess, not a default to rely on.

| ID | Question | Tested as | Status | Scenarios |
|---|---|---|---|---|
| Q1 | Minor with no guardian contact on file: refuse the booking, or accept without the guardian copy? | refused | open | 026 |
| Q2 | Are practitioners not authorized for minors hidden from a minor's list, or shown and refused? | hidden | open | 005 |
| Q3 | Are refused booking and cancellation attempts recorded in the audit trail? | recorded | open | 048 |
| Q4 | Does a cancelled appointment's slot become bookable again? | yes, immediately | assumption | 042 |
| Q5 | Is a cancellation at exactly 4 h 00 before the start accepted? | accepted | assumption | 038 |
| Q6 | Against which clock, and at which moment, are the 2 h and 4 h measured? | server clock, on confirmation | assumption | 009, 010, 041 |
| Q7 | Which appointments count as upcoming? | not cancelled and not yet started | assumption | 013, 014, 043 |
| Q8 | Is a slot held for a patient while they review it? | no, the first confirmation wins | assumption | 021 |
| Q9 | Can a visitor who is not signed in see the available slots? | no, sign-in required | open | 004 |
| Q10 | Who besides the patient may cancel an appointment (another patient, a minor's guardian)? | nobody | open | 044, 045 |
| Q11 | Is the guardian informed when a minor's appointment is cancelled? | yes | open | 046 |
| Q12 | Does a minor's appointment stand if the practitioner's authorization for minors is withdrawn afterwards? | it stands | open | 028 |
| Q13 | What exactly do who, what and when contain in an audit entry? | acting account, appointment reference, time with UTC offset | open | 049 |
| Q14 | May a patient hold two appointments that overlap in time? | no, refused | open | 016 |
| Q15 | Is the patient's timezone the one in the profile or the device's? | the profile's | assumption | 031 |
| Q16 | What is shown when no slot matches the selected specialty? | an empty list with a message | assumption | 002 |
| Q17 | Does the booking stand if the confirmation cannot be delivered? | it stands | assumption | 032 |
| Q18 | Is the patient told why a booking is refused, and which reason if several apply? | told; any applicable reason | assumption | 027 |
| Q19 | Is a practitioner with several specialties listed under each of them? | yes | assumption | 003 |
| Q20 | What results when the same patient confirms the same slot twice? | one single appointment | assumption | 022 |
| Q21 | Does a minor's booking stand if the guardian's copy cannot be delivered? | it stands | open | 036 |

## Arbitration list

- The 10 open questions and 11 assumptions above
- SIM-1 (simulated) — US-ID set to US-001 (key carried by the source)
- SIM-2 (simulated) — Captured source not confirmed as the right document and version
- SIM-3 (simulated) — Extraction not confirmed
- SIM-4 (simulated) — Questions Q1 to Q21 not put to anyone; proposed answers applied
- SIM-5 (simulated) — Technique map not approved
- SIM-6 (simulated) — ISO 8601 oracle proposed; default applied: not used
- SIM-7 (simulated) — Priorities proposed, not arbitrated; generation scope P1 + P2 applied by default
- SIM-8 (simulated) — Reuse list (no duplicate found) not confirmed
- SIM-9 (simulated) — Test book synthesis not reviewed
- AC1-C2 — list follows a change of filter: deferred, P3, not requested

## Review order

1. Low confidence, P1: 004, 005, 021, 022, 026, 028, 031, 036, 044, 045, 046, 048, 049
2. Low confidence, P2: 002, 003, 009, 010, 013, 014, 016, 027, 032, 038, 041, 042, 043
3. Normal confidence, P1: 006, 008, 012, 015, 017, 018, 019, 020, 025, 030, 034, 035, 039, 047
4. Normal confidence, P2: 001, 007, 011, 023, 024, 029, 033, 037, 040

(Numbers are the last three digits of `BOOK-US-001-NNN`.)

## By technique

| Technique | ACs | Scenarios | Cases | Justification |
|---|---|---|---|---|
| equivalence partitioning | AC1, AC5, AC6, AC8 | 9 | 19 | Classes treated alike: specialties, confirmation elements, timezones, event types |
| boundary values | AC2, AC3, AC6 | 7 | 11 | Thresholds of 2 h, 4 h and 3 appointments |
| decision table | AC2, AC3, AC7 | 6 | 10 | Patient flag × practitioner authorization, and refusal reasons |
| state transition | AC3, AC4, AC6, AC7 | 7 | 7 | Slot and appointment lifecycle |
| error guessing | AC1, AC2, AC3, AC4, AC5, AC6, AC7 | 19 | 20 | Concurrency, clocks, access and failures raised in the ambiguity log |
| scenario-based (journey) | AC1, AC4 | 1 | 1 | One end-to-end journey |

## Priority rationale

One line per condition in the *Rationale* column of [coverage-matrix.md](coverage-matrix.md). All of them need human arbitration.

## Limits of the slice

- **Defined elsewhere** (no sibling story is named in the source): registration and sign-in, the minor flag, practitioner authorization for minors, the guardian's contact, slot publication, the teleconsultation session.
- **Not described, so not tested**: the list of upcoming appointments, rescheduling, server-side checks on direct requests, protection, retention and readers of the audit trail.
- **Standard oracles**: none used. ISO 8601 was proposed for AC5 and not applied, because nobody accepted it.
- **Execution needs**: AC2, AC3 and AC6 scenarios need a controllable clock; AC4 races need two sessions.

## Matrix

See [coverage-matrix.md](coverage-matrix.md).


---

---
stepsCompleted: [00-ingest, 01-review, 02-understand, 03-design, 04-prioritize]
lastStep: 05-generate
lastSaved: 2026-12-30
status: pending-validation
---
# Coverage matrix — US-001

Priorities are proposed, not arbitrated. Duplicate scan: `.qaia/testbooks/` held no other book, no other test directory was designated.

| AC | Condition | Scenario | Priority | Rationale | Required negative | Confidence | Status | Reuse notes |
|---|---|---|---|---|---|---|---|---|
| AC1 | AC1-C1 | BOOK-US-001-001 | P2 | Patient books the wrong kind of consultation; filter is the entry point of every booking |  | normal | covered | no duplicates found |
| AC1 | AC1-C2 | — | P3 | Stale list is visible to the patient and self-corrected; simple refresh logic |  | — | deferred, P3, not requested | no duplicates found |
| AC1 | AC1-C3 | BOOK-US-001-002 | P2 | Patient cannot tell an empty result from a failure; behaviour not specified |  | low (Q16) | covered | no duplicates found |
| AC1 | AC1-C4 | BOOK-US-001-003 | P2 | Available care is hidden from patients; multi-valued data often mishandled |  | low (Q19) | covered | no duplicates found |
| AC1 | AC1-C5 | BOOK-US-001-004 | P1 | Access boundary on a health service; not stated in the source | yes | low (Q9) | covered | no duplicates found |
| AC2 | AC2-C1 | BOOK-US-001-007 | P2 | Off-by-one on an inclusive bound refuses legitimate bookings |  | normal | covered | no duplicates found |
| AC2 | AC2-C2 | BOOK-US-001-008 | P1 | Practitioner booked without notice; time comparisons are defect-prone | yes | normal | covered | no duplicates found |
| AC2 | AC2-C3 | BOOK-US-001-009 | P2 | Rule bypassed by waiting on the page; moment of evaluation not specified | yes | low (Q6) | covered | no duplicates found |
| AC2 | AC2-C4 | BOOK-US-001-010 | P2 | Rule bypassed by a wrong device clock; reference clock not specified | yes | low (Q6) | covered | no duplicates found |
| AC2 | AC2-C5 | BOOK-US-001-027 | P2 | Patient left without explanation; the source does not require one here | yes | low (Q18) | covered | no duplicates found |
| AC3 | AC3-C1 | BOOK-US-001-011 | P2 | Off-by-one on the cap refuses legitimate bookings |  | normal | covered | no duplicates found |
| AC3 | AC3-C2 | BOOK-US-001-012 | P1 | Slots hoarded to the detriment of other patients; counter logic | yes | normal | covered | no duplicates found |
| AC3 | AC3-C3 | BOOK-US-001-013 | P2 | Patient blocked by an appointment that no longer exists; counting rule not specified |  | low (Q7) | covered | no duplicates found |
| AC3 | AC3-C4 | BOOK-US-001-014 | P2 | Patient blocked by a past appointment; counting rule not specified |  | low (Q7) | covered | no duplicates found |
| AC3 | AC3-C5 | BOOK-US-001-015 | P1 | Cap bypassed by concurrency; check-then-write race | yes | normal | covered | no duplicates found |
| AC3 | AC3-C6 | BOOK-US-001-016 | P2 | Patient cannot attend both; no rule in the source | yes | low (Q14) | covered | no duplicates found |
| AC3 | AC3-C7 | BOOK-US-001-027 | P2 | Patient left without explanation; the source does not require one here | yes | low (Q18) | covered | no duplicates found |
| AC4 | AC4-C1 | BOOK-US-001-017 | P1 | Double booking of a consultation if the slot stays offered |  | normal | covered | no duplicates found |
| AC4 | AC4-C2 | BOOK-US-001-018 | P1 | Two patients in one consultation; concurrent writes |  | normal | covered | no duplicates found |
| AC4 | AC4-C3 | BOOK-US-001-019 | P1 | Patient believes they have an appointment and misses care | yes | normal | covered | no duplicates found |
| AC4 | AC4-C4 | BOOK-US-001-020 | P1 | Double booking through a stale page | yes | normal | covered | no duplicates found |
| AC4 | AC4-C5 | BOOK-US-001-021 | P1 | Opposite outcome if slots are held during review; not specified |  | low (Q8) | covered | no duplicates found |
| AC4 | AC4-C6 | BOOK-US-001-022 | P1 | Duplicate appointment uses up the cap; common double-tap defect, not specified |  | low (Q20) | covered | no duplicates found |
| AC4 | AC4-C7 | BOOK-US-001-023 | P2 | Patient wrongly blocked later by a booking that never succeeded |  | normal | covered | no duplicates found |
| AC5 | AC5-C1 | BOOK-US-001-029 | P2 | Without the link or the time the patient cannot attend; simple content |  | normal | covered | no duplicates found |
| AC5 | AC5-C2 | BOOK-US-001-030 | P1 | Patient connects at the wrong time and misses care; timezone conversion |  | normal | covered | no duplicates found |
| AC5 | AC5-C3 | BOOK-US-001-031 | P1 | Wrong time for a travelling patient; source of the timezone not specified |  | low (Q15) | covered | no duplicates found |
| AC5 | AC5-C4 | BOOK-US-001-032 | P2 | Slot lost or held without the patient knowing; not specified |  | low (Q17) | covered | no duplicates found |
| AC5 | AC5-C5 | BOOK-US-001-033 | P2 | Patient believes a refused booking succeeded |  | normal | covered | no duplicates found |
| AC6 | AC6-C1 | BOOK-US-001-037 | P2 | Legitimate cancellation refused, slot wasted |  | normal | covered | no duplicates found |
| AC6 | AC6-C2 | BOOK-US-001-038 | P2 | Outcome at the exact bound rests on a reading of 'up to' |  | low (Q5) | covered | no duplicates found |
| AC6 | AC6-C3 | BOOK-US-001-039 | P1 | Practitioner's time lost at short notice; time comparisons are defect-prone | yes | normal | covered | no duplicates found |
| AC6 | AC6-C4 | BOOK-US-001-040 | P2 | Patient does not understand the refusal; explicitly required | yes | normal | covered | no duplicates found |
| AC6 | AC6-C5 | BOOK-US-001-041 | P2 | Rule bypassed by waiting on the page; moment of evaluation not specified | yes | low (Q6) | covered | no duplicates found |
| AC6 | AC6-C6 | BOOK-US-001-042 | P2 | Freed capacity lost; not specified |  | low (Q4) | covered | no duplicates found |
| AC6 | AC6-C7 | BOOK-US-001-043 | P2 | A second cancellation could free a slot since rebooked by someone else | yes | low (Q7) | covered | no duplicates found |
| AC6 | AC6-C8 | BOOK-US-001-044 | P1 | Loss of care caused by a third party; access rule not stated | yes | low (Q10) | covered | no duplicates found |
| AC7 | AC7-C1 | BOOK-US-001-024 | P2 | Legitimate bookings refused if the restriction is applied too widely |  | normal | covered | no duplicates found |
| AC7 | AC7-C2 | BOOK-US-001-025 | P1 | Safeguarding of minors; condition combines two flags | yes | normal | covered | no duplicates found |
| AC7 | AC7-C3 | BOOK-US-001-027 | P2 | Minor left without explanation; the source does not require one here | yes | low (Q18) | covered | no duplicates found |
| AC7 | AC7-C4 | BOOK-US-001-005 | P1 | Safeguarding of minors; list behaviour not specified |  | low (Q2) | covered | no duplicates found |
| AC7 | AC7-C5 | BOOK-US-001-034 | P1 | Guardian unaware of a minor's consultation |  | normal | covered | no duplicates found |
| AC7 | AC7-C6 | BOOK-US-001-035 | P1 | Health-related information disclosed to a third party; leftover data case |  | normal | covered | no duplicates found |
| AC7 | AC7-C7 | BOOK-US-001-026 | P1 | Mandatory guardian copy impossible; not specified | yes | low (Q1) | covered | no duplicates found |
| AC7 | AC7-C8 | BOOK-US-001-036 | P1 | Guardian unaware of a minor's consultation; not specified |  | low (Q21) | covered | no duplicates found |
| AC7 | AC7-C9 | BOOK-US-001-028 | P1 | Safeguarding of minors; not specified |  | low (Q12) | covered | no duplicates found |
| AC7 | AC7-C10 | BOOK-US-001-046 | P1 | Guardian relies on a consultation that no longer exists; not specified |  | low (Q11) | covered | no duplicates found |
| AC7 | AC7-C11 | BOOK-US-001-045 | P1 | Authority over a minor's care; not specified | yes | low (Q10) | covered | no duplicates found |
| AC8 | AC8-C1 | BOOK-US-001-047 | P1 | No evidence in case of dispute; two separate event sources |  | normal | covered | no duplicates found |
| AC8 | AC8-C2 | BOOK-US-001-048 | P1 | Disputes about refusals cannot be settled; not specified |  | low (Q3) | covered | no duplicates found |
| AC8 | AC8-C3 | BOOK-US-001-049 | P1 | Entry present but unusable as evidence; content not specified |  | low (Q13) | covered | no duplicates found |
| AC1, AC4 | US-J1 | BOOK-US-001-006 | P1 | Main purpose of the feature |  | normal | covered | no duplicates found |

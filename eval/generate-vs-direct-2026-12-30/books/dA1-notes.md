# US-001 test book: notes

## Conventions

- **ID**: `@TC-<criterion>-<nn>`, never reused or renumbered. `X` marks a scenario crossing several criteria. A Scenario Outline has one ID for all its rows.
- **Criterion**: `@AC1` to `@AC8`, set on the feature for the single-criterion files (inherited by its scenarios) and on each scenario in `cross_criteria.feature`.
- **Priority**: `@P1` core rule, safety, privacy or data integrity; `@P2` secondary path; `@P3` rare combination.
- **Technique**: `@equivalence-partitioning`, `@boundary-value-analysis`, `@decision-table`, `@state-transition`, `@use-case-testing`, `@error-guessing`.
- **Dependency on an open question**: `@open-question` plus `@OQ-nn`. The expected result must be reviewed once the question is answered.
- "A booking/cancellation request is submitted" means the request reaches the server even if the screen offers no button for it.
- Quoted refusal messages describe the information to convey, not the exact wording.

## Open questions

| ID | Criterion | Question | Default assumed | Scenarios |
|---|---|---|---|---|
| OQ-01 | AC1 | Can a practitioner have several specialties? | Yes; slots appear under each one | TC-AC1-05 |
| OQ-02 | AC1 | What is shown when no specialty is selected? | No slot, and a prompt to select one | TC-AC1-06 |
| OQ-03 | AC1 | Can slots be viewed without signing in? | No; the story addresses registered patients | TC-AC1-07 |
| OQ-04 | AC2 | Is the 2-hour rule checked on opening the slot or on confirmation? | On confirmation | TC-AC2-05 |
| OQ-05 | AC1, AC2 | Are slots starting in under 2 hours hidden, or shown as not bookable? | Hidden | TC-AC2-06 |
| OQ-06 | AC3 | When does an appointment stop being "upcoming"? | At its start time | TC-AC3-04 |
| OQ-07 | AC3 | Do in-person appointments count towards the 3? | No; only teleconsultations | TC-AC3-05 |
| OQ-08 | AC3 | May a patient hold two appointments at the same time? | Yes; the story sets no such restriction | TC-AC3-07 |
| OQ-09 | AC4 | Is a slot held while a patient is completing the booking? | No; only confirmation takes the slot | TC-AC4-04 |
| OQ-10 | AC5 | Where does the patient's timezone come from, and what if it is missing? | From the profile; otherwise the clinic timezone, labelled | TC-AC5-03, TC-AC5-04 |
| OQ-11 | AC5 | Which channel carries the confirmation, and what if delivery fails? | Channel left open; the booking stands and the details are shown on screen | TC-AC5-06 |
| OQ-12 | AC6 | Is cancellation at exactly 4 hours allowed? | Yes; "up to 4 hours" is read as inclusive | TC-AC6-02 |
| OQ-13 | AC1, AC7 | Are slots of non-authorized practitioners hidden from minors, or only refused? AC1 mentions the specialty filter only | Hidden, and refused if requested anyway | TC-AC7-03, TC-X-08 |
| OQ-14 | AC5, AC7 | Does the guardian receive the same content, including the link, and in which timezone? | Same content, in the minor's timezone | TC-AC7-04 |
| OQ-15 | AC7 | What if a minor has no guardian contact? | Booking refused | TC-AC7-06 |
| OQ-16 | AC7 | Which date decides minority: booking or appointment? Who maintains the flag? | The flag as it stands at booking | TC-AC7-07 |
| OQ-17 | AC8 | Are refused attempts "events" to be recorded? | No; only completed bookings and cancellations | TC-AC8-04, TC-AC8-05, TC-X-06 |
| OQ-18 | AC8 | What if the audit trail cannot be written? | The booking is not completed | TC-AC8-06 |
| OQ-19 | AC4, AC6 | Does a cancelled slot become available again? | Yes, immediately | TC-X-03 |
| OQ-20 | AC2, AC6 | A slot booked 2 to 4 hours ahead can never be cancelled. Is this intended? Should the patient be warned, or given a grace period? | Intended; no grace period, no warning tested | TC-X-04 |
| OQ-21 | AC5, AC6 | Is the connection link disabled after cancellation? | Yes | TC-X-05 |
| OQ-22 | AC6, AC7 | Is the guardian told of a minor's cancellation? AC7 mentions the booking confirmation only | Yes | TC-X-09 |
| OQ-23 | AC2, AC3 | Which reason is given when several rules are broken? | All of them | TC-X-10 |

## Other assumptions

- All time limits use server time, to the second. Test environments need a controllable clock.
- "At least 2 hours" (AC2) includes exactly 2 hours.
- A patient can cancel only their own appointments.
- A refused booking or cancellation leaves the slot, the appointments and the limit count unchanged.
- Simultaneous scenarios need requests sent in parallel, repeated enough times to exercise the race.

## Not covered: the story says nothing

- Cancellation or rescheduling by the practitioner, the clinic or the guardian.
- Reading, retention and protection of the audit trail.
- Payment, reminders, the consultation itself, accessibility, performance and load.

## Coverage by criterion

| Criterion | Nominal | Boundaries | Refusals and errors | Interactions |
|---|---|---|---|---|
| AC1 Specialty filter | TC-AC1-01, 02, 03, 05 | TC-AC1-04 | TC-AC1-06, 07 | TC-X-08 |
| AC2 2-hour lead time | TC-AC2-01 | TC-AC2-01, 02, 03, 05 | TC-AC2-03, 04, 05, 06, 07 | TC-X-04, 10 |
| AC3 Limit of 3 | TC-AC3-01, 03, 05, 07 | TC-AC3-01, 02, 04 | TC-AC3-02, 06 | TC-X-01, 02, 07, 10 |
| AC4 Slot exclusivity | TC-AC4-01, 04, 06 | None: no numeric limit | TC-AC4-02, 03, 05 | TC-X-03, 06 |
| AC5 Confirmation | TC-AC5-01, 02, 03 | TC-AC5-03 (date and summer-time changes) | TC-AC5-04, 05, 06 | TC-X-05, 06 |
| AC6 Cancellation | TC-AC6-01 | TC-AC6-01, 02, 03, 05 | TC-AC6-03, 04, 05, 06, 07 | TC-X-01, 02, 03, 04, 05, 09 |
| AC7 Minors | TC-AC7-01, 04, 05 | TC-AC7-07 | TC-AC7-02, 03, 06 | TC-X-07, 08, 09 |
| AC8 Audit trail | TC-AC8-01, 02, 03 | None: no numeric limit | TC-AC8-04, 05, 06 | TC-X-06 |

# US-001 test book: notes

## Conventions

- **ID**: `@TC-US001-AC<n>-<nn>`, or `@TC-US001-INT-<nn>` for interactions. A Scenario Outline has one ID; name a row by its ID plus its example values.
- **Criterion**: `@AC1` to `@AC8`. In the per-criterion files, this tag and `@US-001` are set on the Feature and inherited by its scenarios. Interaction scenarios carry every criterion they combine.
- **Priority**: `@P1` = core rule, safety or data integrity; `@P2` = important variant; `@P3` = secondary or low likelihood.
- **Technique**: `@technique:<name>`.
- **Dependency on an open question**: `@assumption` plus `@OQ-<nn>`. If the answer differs from the default, review every scenario with that tag.
- The clock is controlled and starts at 2026-03-10T10:00:00Z. Times ending in `Z` are UTC.
- Refusal steps check the reason given, not exact wording: the story specifies no message text.
- "submits a booking/cancellation request" may bypass the screen (for example through the API), so that the server-side rule is tested even if the UI hides the action.

## Open questions

| ID | Criterion | Question | Default assumed | Scenarios |
|---|---|---|---|---|
| OQ-01 | AC1 | What is listed when no specialty is selected? | Nothing; the patient is asked to select one. | AC1-05 |
| OQ-02 | AC1 | Can a practitioner have several specialties? | Yes; listed under each. | AC1-06 |
| OQ-03 | Story, AC6 | Access rules are only implied ("registered patient"). Who may book and cancel? Can a guardian act for a minor? | Sign-in is required; only the appointment's own patient can cancel. Guardian access is not covered. | AC1-07, AC6-05 |
| OQ-04 | AC2 | Are slots starting in less than 2 hours hidden, or shown as not bookable? | Hidden. | AC2-03 |
| OQ-05 | AC2, AC6 | At what moment are the 2 h and 4 h limits checked? | On the server, when the patient confirms, to the second. | AC2-04, AC6-06 |
| OQ-06 | AC3 | Is an appointment in progress still "upcoming"? | No; it stops counting at its start time. | AC3-04 |
| OQ-07 | AC3 | May one patient hold two appointments at the same time? | Yes; the story does not forbid it. Worth challenging. | AC3-08 |
| OQ-08 | AC4 | Is a slot held while a patient is completing the booking? | No; the first confirmation wins. | AC4-04 |
| OQ-09 | AC5 | By which channel is the confirmation sent (email, SMS, in-app), and how fast? | One confirmation to the patient's registered contact; no delay is tested. | AC5-01 |
| OQ-10 | AC5 | Where does the patient's timezone come from (profile, device)? What if it is unknown? | From the patient's profile, always filled in. The unknown case is not covered. | AC5-02 |
| OQ-11 | AC5 | What happens if the confirmation cannot be delivered? | The booking stands and delivery is retried. | AC5-05 |
| OQ-12 | AC1, AC7 | Does a minor see slots of unauthorized practitioners? AC1 filters by specialty only; AC7 restricts booking only. | They are hidden, and a direct request is refused. | AC7-02, INT-08 |
| OQ-13 | AC7 | Does the guardian receive the same content, including the connection link? In whose timezone? | Same content, in the minor's timezone. | AC7-03 |
| OQ-14 | AC7 | What if a minor has no guardian contact? | Booking is refused. | AC7-05 |
| OQ-15 | AC7 | Who sets and removes the minor flag? Which date counts: booking or consultation? | The flag's value at booking time is used. | AC7-06 |
| OQ-16 | AC8 | What is the exact format of who, what and when? | The signed-in patient; the action and its slot or appointment; a UTC timestamp. | AC8-01, AC8-02, INT-11 |
| OQ-17 | AC8 | Do "all booking and cancellation events" include refused attempts? | No; only successful operations. | AC8-03, AC8-04, INT-06 |
| OQ-18 | AC8 | Can a booking go through if the audit trail is unavailable? | No; it is refused and nothing is saved. | AC8-06 |
| OQ-19 | AC4, AC6 | Does a cancelled slot become available again? | Yes, immediately, subject to the 2 h rule. | INT-03 |
| OQ-20 | AC2, AC6 | A slot booked 2 to 4 hours ahead can never be cancelled. Is this intended? Should the patient be warned, or given a grace period? | Applied literally: cancellation is refused. No warning is tested. | INT-04 |
| OQ-21 | AC6, AC7 | Is the guardian told when a minor cancels? Does the patient receive a cancellation message? | The guardian is not notified. A message to the patient is not covered. | INT-10 |
| OQ-22 | AC2, AC3, AC4, AC7 | Which reason is shown when several rules are broken? | One reason, in this order: slot gone, less than 2 h, minor not authorized, limit reached. | INT-12 |

## Other assumptions

- "At least 2 hours" and "up to 4 hours before" both include the exact limit.
- The limit of 3 counts all upcoming teleconsultations, whatever the practitioner or specialty. Cancelled and past appointments do not count.
- The booking rules hold under simultaneous requests, including from one patient on two devices.

## Coverage by criterion

| Criterion | Nominal | Boundaries | Refusals and errors | Interactions |
|---|---|---|---|---|
| AC1 Specialty filter | AC1-01, 02, 03, 06 | AC1-04 | AC1-05, 07 | INT-08 |
| AC2 Notice of 2 h | AC2-01, 05 | AC2-01, 02, 03 | AC2-02, 04, 05 | INT-04, 12 |
| AC3 Limit of 3 | AC3-01, 03, 06, 08 | AC3-01, 02, 04 | AC3-02, 05, 07 | INT-01, 02, 05, 09, 12 |
| AC4 Exclusive slot | AC4-01, 04, 05 | None (no numeric limit) | AC4-02, 03, 06 | INT-03, 05, 06, 07, 12 |
| AC5 Confirmation | AC5-01, 02, 04 | AC5-02 (day and clock changes) | AC5-03, 05 | INT-06 |
| AC6 Cancellation | AC6-01 | AC6-01, 02 | AC6-02, 03, 04, 05, 06 | INT-01, 02, 03, 04, 10 |
| AC7 Minors | AC7-01, 03, 04, 06 | None (no age is given) | AC7-01, 02, 05 | INT-07, 08, 09, 10, 11, 12 |
| AC8 Audit trail | AC8-01, 02, 05 | None (no numeric limit) | AC8-03, 04, 06 | INT-06, 11 |

## Not covered

The story gives nothing testable on these points: the video session itself and the link's validity, rescheduling, cancellation by the practitioner, reminders, audit retention and access rights, performance, and accessibility.

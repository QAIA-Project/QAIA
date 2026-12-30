# US-001 - Test book notes

## Conventions

- **ID**: `@TC-ACn-nn` (one criterion) or `@TC-INT-nn` (interaction). IDs are never reused. In a Scenario Outline, each row is identified by the ID plus the value shown in the title.
- **Criterion**: `@AC1` to `@AC8`; on the feature for files 01-08, on each scenario in file 09.
- **Priority**: `@P1` core rule, safety or data integrity; `@P2` secondary behaviour; `@P3` rare case.
- **Technique**: `@equivalence-partitioning`, `@boundary-value-analysis`, `@decision-table`, `@state-transition`, `@use-case`, `@error-guessing`.
- **`@assumption @Qnn`**: the expected result depends on open question Qnn below. Review it if the answer differs from the default.
- The clock is controlled by the test. Times ending in `Z` are UTC. Boundary tests need a controllable server clock.
- "Books / cancels" means the action is submitted and expected to succeed; "requests to" means the system may refuse. Refusals must also hold when the request bypasses the user interface.
- Messages are checked on meaning, not exact wording: the story gives no text.

## Open questions

| # | Criterion | Question | Default assumed | Scenarios |
|---|---|---|---|---|
| Q01 | AC1 | Can a practitioner have several specialties? | Yes; listed under each one | TC-AC1-03 |
| Q02 | AC1 | What is shown when no specialty is selected? | No slot, and a prompt to select one | TC-AC1-06 |
| Q03 | Story | What happens to a visitor who is not signed in? | Booking requires sign-in | TC-AC1-07 |
| Q04 | AC2, AC6 | At which moment are the 2 h and 4 h limits evaluated? | On the server, when the action is confirmed, to the second | TC-AC2-04, TC-AC6-07 |
| Q05 | AC2 | Are slots under 2 h hidden, or shown as not bookable? | Hidden, and refused if requested anyway | TC-AC2-05 |
| Q06 | AC3 | Until when is an appointment "upcoming"? | Until its start time; in progress no longer counts | TC-AC3-04 |
| Q07 | AC3 | Do in-person appointments count towards the 3? | No, teleconsultations only | TC-AC3-05 |
| Q08 | AC3 | Can a patient hold two appointments at overlapping times? | Not blocked, as the story does not forbid it | TC-AC3-08 |
| Q09 | AC4 | Is a slot held while a patient is completing the booking? | No hold; first confirmation wins | TC-AC4-04 |
| Q10 | AC5 | Which channel carries the confirmation (email, SMS, in-app)? | One message to the contact address on file | TC-AC5-01 |
| Q11 | AC5 | Where does the patient's timezone come from, and what if it is missing? | Patient profile; otherwise the clinic timezone, named in the message | TC-AC5-02, TC-AC5-03 |
| Q12 | AC5 | What if the confirmation cannot be delivered? | The booking stands and the details are shown on screen; retry policy to be defined | TC-AC5-06 |
| Q13 | AC6 | Is exactly 4 h 00 before the start still accepted? | Yes ("up to" is inclusive) | TC-AC6-02 |
| Q14 | AC7 | Are non-authorized practitioners hidden from minors, or shown and refused? | Hidden, and refused if requested anyway | TC-AC7-04, TC-INT-08 |
| Q15 | AC7 | Does the guardian get the same content, including the link, and in which timezone? | Same content, in the patient's timezone | TC-AC7-06 |
| Q16 | AC7 | Can a minor without a guardian contact book? | No, refused with an explanation | TC-AC7-08 |
| Q17 | AC8 | What are the exact audit format and timezone? | Acting user, action and slot, UTC timestamp | TC-AC8-01, TC-AC8-02 |
| Q18 | AC8 | Are refused attempts "events" to be recorded? | Not required; they must never appear as a completed booking or cancellation | TC-AC8-04, TC-AC8-05 |
| Q19 | AC8 | What if the audit trail is unavailable? | The booking is not completed | TC-AC8-06 |
| Q20 | AC8 | Is the trail tamper-proof? Who can read it, and for how long is it kept? | Patients cannot alter it; reading rights and retention not tested | TC-AC8-07 |
| Q21 | AC4, AC6 | Does a cancelled slot become bookable again? | Yes, immediately | TC-INT-01 |
| Q22 | AC2, AC6 | **Conflict**: a slot booked 2 h to under 4 h ahead can never be cancelled. Is this intended? Should the patient be warned or given a grace period? | Both rules apply as written; no grace period or warning | TC-INT-04 |
| Q23 | AC6, AC7 | Can a minor cancel alone? Can the guardian cancel? Is the guardian told? | The minor can cancel alone; guardian cancellation and notice not tested | TC-INT-11 |
| Q24 | All | If several rules are broken, which reason is shown? | All applicable reasons | TC-INT-12 |
| Q25 | AC6 | Are the patient and practitioner notified of a cancellation? | Not specified, not tested | none |
| Q26 | AC7 | Who sets the minor flag, at what age, and what if it changes after booking? | The flag's value at booking time applies; changes not tested | none |

## Other assumptions

- "Registered patient" means a signed-in user with a patient account.
- A patient can cancel only their own appointments (TC-AC6-06).
- Lead times are elapsed time, not clock difference, across daylight saving changes (TC-AC2-06, TC-AC6-08).
- Cancelled and completed appointments are not "upcoming" (TC-AC3-03).

## Coverage by criterion

| Criterion | Nominal | Boundaries | Refusals and errors | Interactions |
|---|---|---|---|---|
| AC1 | TC-AC1-01, 03, 04 | none (no numeric limit) | TC-AC1-02, 05, 06, 07 | TC-INT-01, 08 |
| AC2 | TC-AC2-01 | TC-AC2-02, 03, 04, 05 | TC-AC2-03, 04, 06 | TC-INT-04, 09, 12 |
| AC3 | TC-AC3-01, 03, 05, 07, 08 | TC-AC3-01, 02, 04 | TC-AC3-02, 06 | TC-INT-02, 03, 05, 09, 12 |
| AC4 | TC-AC4-01, 06 | none (ordering: TC-AC4-03, 04) | TC-AC4-02, 03, 05 | TC-INT-01, 05, 06, 07 |
| AC5 | TC-AC5-01, 02, 04 | TC-AC5-02 (date and DST change) | TC-AC5-03, 05, 06 | TC-INT-06, 10 |
| AC6 | TC-AC6-01 | TC-AC6-02, 03, 04, 07 | TC-AC6-04, 05, 06, 07, 08 | TC-INT-01, 02, 03, 04, 11 |
| AC7 | TC-AC7-01, 03, 05, 06 | none (minor status is a flag) | TC-AC7-02, 04, 07, 08 | TC-INT-08, 09, 10, 11 |
| AC8 | TC-AC8-01, 02, 03 | none (no numeric limit) | TC-AC8-04, 05, 06, 07 | TC-INT-07 |

## Not covered

Rescheduling, the video session itself, practitioner calendar management, payment, performance, accessibility, and security beyond the access checks above: the story does not mention them.

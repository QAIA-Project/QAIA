# Techniques, worked

## Boundaries

Rule: "from 50 EUR, delivery is free". Values: 49.99 (pays), 50.00 (free), 50.01 adds little here. Keep three values when the code
could hold two comparisons, otherwise two. Use the real step of the unit: a cent, a minute, a quarter of an hour, a day.
"From", "over", "up to", "within" each decide whether the limit is included. When the text is vague, that is a question, and the case
at the exact limit is tagged.

## Decision table

Rule: "Free from 50 EUR, except Corsica. Never over 30 kg."

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Amount at least 50 | no | yes | yes | yes | yes |
| Corsica | - | no | yes | no | yes |
| Over 30 kg | no | no | no | yes | yes |
| Result | pays | free | pays | pays | pays |

Columns merge only when the result cannot depend on the condition. "Never" can also mean "not delivered at all": a question.

## States

Draw every state against every action. Empty cells are the forbidden transitions: group them by risk, test the dangerous ones, and check
that the state, the history and the messages sent did not change. Then look at what accompanies a state: a timer, an owner, a reservation.
Going back restarts it, keeps it or loses it? Two actors can also act on the same state at the same moment: the person and the
automatic job.

## Overlaps

Existing 10:00 to 12:00. New: 09:00-10:00 (touches, allowed?), 12:00-13:00 (touches), 09:30-10:15 (over the start), 11:45-12:30
(over the end), 10:30-11:30 (inside), 09:00-13:00 (around), 10:00-12:00 (same). The ones around and inside are those that simple code
misses.

## Pairwise

When four or more independent settings combine, cover every pair, not every combination. Add by hand the two or three combinations that
carry the risk. State which settings you judged independent.

## Time

- Name the zone. Name the clock: server, browser, device.
- Months of different length, 29 February, the night of 23 or 25 hours.
- Deadlines: an action begun before and finished after.
- If the tests cannot move the clock, say so: it is a testability gap.

## Gherkin

One behaviour per scenario, one `When`. State in `Given`, result seen from outside in `Then`. Data in the scenario, not in a
hidden fixture. Use an outline only for values of the same behaviour.

```gherkin
@R2 @P1
Scenario: A booking that surrounds an existing one is refused
  Given room B is booked from 10:00 to 12:00 on 4 May
  When Ana books room B from 09:00 to 13:00 on 4 May
  Then the booking is refused with "This room is already booked from 10:00 to 12:00"
  And room B still has one booking on 4 May
```

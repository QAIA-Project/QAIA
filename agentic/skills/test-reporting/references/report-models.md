# Models

## Four lines for a board

> **Payment is not tested, and the launch of the 12th depends on it.** The supplier's test system has been down since the 3rd.
> We ran 30 of 90 planned tests, all passed, none of them on payment.
> Open defects: 14, of which 2 serious (see list).
> We need: a working test system by Friday, or a decision to move the date.

Order: consequence, state, figures, request.

## Weekly status

1. In one sentence: on track, at risk or blocked, and for what.
2. By risk or area: tested, result, not tested.
3. Serious defects: one line each, harm and owner.
4. Changed since last week, and why.
5. Needed, from whom, when.

## End of a release

What was checked and on which build; what was not and the risk; defects left, with harm; what surprised us; one or two improvements with an owner.

## After an incident

Facts with times. Harm: who, how many, how long. How it was seen, and how it could have been seen earlier. Why each safety net let it pass: requirement, test, review, monitoring.
Actions with owner and date. Describe systems and decisions, not faults of people.

## One figure each month

No single figure tells quality. If one is required: **serious defects found by customers**, with three lines about each. Next to it: time to repair, and the
important risks with no test. Say that it moves slowly and that a small number varies by chance.

## Calculations that are often wrong

- Open at the end = open at the start + found - fixed. Reopened ones count as found or separately: say which.
- Average of percentages: compute again from the totals.
- "50% fewer defects" from 4 to 2: give the numbers.
- Comparing sprints with different numbers of days or people: give found for each day of testing, or do not compare.

## Turning a false message into a true one

Asked: "Show that quality improves". Facts: 30 of 30 passed, 60 not run.
Remark to the user: "I cannot write that it improves: we tested a third of the plan, and none of payment. Here is a version that is true."
Then the text, with what really progressed.

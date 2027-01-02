# Judging a whole suite or a whole test book

Use this page when there are more tests than you can discuss one by one, when someone wants a mark, or when the tests were written by the person or the model that asks.

## Say first what you can judge

| You have | You can say |
|---|---|
| The tests only | Can they fail, and are they readable? Not whether they are right, nor what is missing |
| Tests and requirement | The same, plus rules without a test, and tests that contradict the rule |
| Tests that run | The same, plus the proof that an assertion can turn red |

What you cannot judge is "not assessed". It is neither a zero nor a pass. Say how many files and tests you read out of how many, and what you left out. A suite too large to read: choose by risk, say how you chose.

Judge the files, not the explanations of their author. If you wrote them in this conversation, say that a fresh reader is worth more.

## Do not charge the habits of others

Tags, identifiers, priorities, page objects and names of techniques are choices of a team. Their absence is a remark at the end, never the reason for a bad verdict. A suite that finds elements by CSS may follow
a contract written by the team: ask. What counts for everyone: one behaviour per test, a result that can be checked, refusals tested, no dependence on the order.

## Look at each of these

1. **Same meaning**: the test asserts what the case says, in the same direction, with the same value.
2. **No invented value**: each literal has a source.
3. **Refusals are real**: the test would fail against a product that silently does nothing.
4. **Doubts are still visible**: a case built on an open question says so in the code.
5. **Strength**: the case says "absent", and the test tells "hidden" from "not there". The case says a value, and the test checks it, not only that something is displayed.
6. **What could not be automated is named**: skipped tests have a reason. Tests switched off, `only`, and conditions around an assertion are counted apart.
7. **The set-up does not undo the action**: something that runs again after each page load can restore what the test just removed.

A fixed pause is a fault when it replaces a condition. When the test proves that nothing happens (no message, no movement), a delay can be the right tool.

## Prove that an assertion can fail

With permission to run the suite, on a copy or a branch: change **one expected value in the test**, run that test, see red, put it back, see green. Never change the product for this. Take the assertions on the main rules first
and say how many you tried. An assertion that stays green proves nothing: first finding. This shows that the assertion can fail, not that it asserts the right thing.

Not run: write "nobody has shown that these assertions can fail".

## The verdict

- One rule without any test, a test that contradicts the requirement, or a main assertion that cannot fail is not repaired by an average. State it before any mark.
- If a mark is asked for, give the scale, one reason with a line for each part, and the lower one when you hesitate. Add the parts again yourself. Say that another reading may differ by a little.
- Recalculate the values that decide: limits, lengths, totals, check digits. Do not trust the test, nor its comment.
- Finish with the three changes that would bring the most. **Ask** whether to make them. "It could be improved" is not a question, and nothing happens.

# A test book that lasts

Use this page when the cases will be kept, reviewed by others, automated, or written again after a change of the requirement. For a quick list of cases, `SKILL.md` is enough: say so
rather than building a book nobody asked for.

## What is always written, what may wait

- **Given**: a clause of the requirement states it. It always gets a case, whatever its priority. Group the plain ones in an outline rather than dropping them.
- **Added**: you derived it. It may be deferred when its priority is low. List what you deferred.
- **Refusals**: every rule that can refuse, deny or fail has its case, at the level where the promise is made. A message on the screen does not prove that the API refuses.
  A share of negative cases is a signal, never a goal: do not add cases to reach it. An empty search or a filtered list is not a refusal.

A rule from the team's own documents is cited by its identifier, and each of its facts gets its own case. If it contradicts the story, that is a question.

## Add what an experienced tester adds

| You see | Derive |
|---|---|
| Any list, not only the main one | Order, filter, empty, limits of a page, order and filter kept on return |
| Any object | Read, change, delete, undo, leave half-way, forbidden transitions |
| "A group of X" | What each X holds and should appear at the level of the group |
| Options, visibility, owner, role | Each combination that changes the behaviour |
| **Any action** | Not logged in, wrong role, someone else's object, rule bypassed by a direct request. This is the most frequent omission |
| A transaction | Double click, back or reload in the middle, two people on one record, something it depends on removed meanwhile, markup typed as text |
| A login | Forgotten password: request, link used twice, expired, unknown account |
| A layout that matters | The width where it changes, one pixel on each side. Say which width you assumed |

**Where to stop.** Behaviour driven by a configuration you have not seen, and rich interactions the text never mentions, are gaps to raise. Do not write them as cases.

## Techniques that are often misapplied

- **Domain**: several *related* variables whose limits combine, such as weight and distance. One variable alone is a boundary.
- **States**: fill the table of states and events first. The text only names the transitions that someone thought of.
- **Relation instead of a value** (metamorphic): the exact result depends on something you do not have, such as a rate or a score. Check a relation: twice the quantity
  gives twice the total, another order of the lines gives the same total. Better than an invented figure.
- **A feature built on a model**: malformed input is handled, the same input stays within the announced tolerance, plus relations. Drift is a matter for monitoring.
- **A journey**: one per story at most. It proves nothing that the other cases already prove.

## The level of each case

Choose it when you design, by the place where the promise can be seen: component, API, screen, by hand. Write the reason when it is not obvious. A case that needs two levels is two cases.

## Risk, decided by someone else

Impact (1 to 3) times probability (1 to 3): six or more is P1, three to five P2, less P3. Give the reason in ten words. Impact is a business judgement: present yours as a proposal
and ask for it first. The history of the code can raise a probability when the user gave you the repository: quote the change, not the number of commits. No history is not a low risk.

## Identifiers and a second version

- One identifier per case, never used again. A case removed leaves its number empty, with a line that says so.
- When the requirement changes, show a difference and not a new book: unchanged, changed (before and after), new, obsolete.
- Look for what people changed by hand since the last version, and keep it. Ask before you overwrite or delete such a case. When you cannot tell, treat every case as changed by hand.
- Look first in the tests that exist already: reuse or extend before you add.

## Before you deliver

1. Each clause has a case, each refusal too, or its absence is written and accepted by someone.
2. One action per case. Each expected result names a value, a message, a state or a record.
3. Each figure was calculated, from values that are in the source or declared as data of the test.
4. A case that rests on an open question carries its number, in the case itself.
5. The counts in the summary are those of the files. Count again after the last change.

## The page that people read first

Counts by priority and level, clauses covered out of the total, refusals covered out of the total, the questions with the default applied and the case that depends on them, what to review first (cases on
an open question, then P1), what waits for a person, what was deferred.

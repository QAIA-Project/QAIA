# From a source to numbered questions

Use this page when you must read a ticket, a page, a document or a folder before you review it, or when the review feeds a test book.

## Read only what was designated

- The source may come back empty or thin: a page that needs JavaScript, a login screen, a ticket that only holds a link. Say what was asked,
  what came back (size, shape) and what that makes impossible. Ask for an export or the text. Then stop.
- Do not fill the hole with a web search, a sibling ticket or a blog post, even labelled as such. What you add becomes a requirement that
  nobody wrote, and it will be tested.
- A detail the source leaves abstract stays abstract. Its vagueness is the question.
- Pictures, attachments and links you did not open are listed as "not analysed".
- Several stories in one source: list them and treat one at a time. A source that is not a requirement (a template, a recipe, a process): say so.
- Before you write any file, mask what points to a real person: names, e-mails, phones, cards, national numbers, health, addresses. Keep the kind
  and the count, never a table that links the original to its replacement.

## Jira tickets

Description, then the acceptance criteria, which often live in a custom field or a checklist. An epic is split first. Linked tickets and the parent are
dependencies to name, not content to merge. Comments are discussion, not rules, unless the user names one. Do not write the address of the internal server in a file.

## Cut into clauses

A sentence that states three facts is three clauses: number them (AC3.1, AC3.2, AC3.3). Each one will need a test, the plain ones too: a label, a field that
is emptied, a hidden button. Do not renumber afterwards, everything points to these numbers. A story rebuilt from a description is marked "reconstructed".

A table written as a sentence hides clauses. "Basic has 8 credits without carry-over, Premium 20 with at most 10 carried over" is five facts: two
grants, one absence of carry-over, one carry-over, one cap. Readers pick the cap, because it looks like a limit, and lose the four others.

## Three passes

1. **One rule at a time**: undefined words and units, limits included or not, every duration (against which clock?), every amount (on which base, before or
   after which other adjustment?), errors, empty states, rights, uniqueness.
2. **Two rules at a time**: for each pair that shares an object or a period, what happens when the result of one enters the other at its limit?
3. **Three rules at a time**: one that restricts a state, one that filters, one that shapes the message. Example: an archived invoice, a list limited to
   one branch, and a shop that answers "not found" for anything you may not see. Each pair agrees. All three together: empty list, or "not found"?

Never choose test data that avoids an undefined case. Three different dates, chosen so that no tie appears, hide the question of the tie.

## Sort each doubt, first match wins

| The doubt | Status |
|---|---|
| The source answers **this exact** case | Answered, with the quote. A quote about the maximum says nothing of the minimum |
| Money, health, minors, safety, legal evidence, and who may do what | **Open**. Nobody guesses a rate, a rounding, a period of grace or a right. Name the story that may answer |
| The answer is probably in a neighbouring story | Out of this story: name it |
| A default that any practitioner would accept without asking | Assumption, with the default written |
| Anything else | Open |

*How* something happens is not said: an assumption. *Whether* it is allowed is not said: open. "What is not declared is forbidden" is a business answer, and a safe default only
for an action that destroys.

## Put the questions to someone who does not test

Say three things: what the text does not settle (ask for the right behaviour, not for a test), why it matters (without an answer, a test will check our guess, be green and prove nothing),
and what happens if they do not answer (a stated default on small points, an open point on money, rights and health). "I don't know" is a useful answer. Silence is not.

Nobody answered: the default stays "proposed". Never write it as confirmed.

## Evidence from production

An access log, a table of errors or an APM export that the user gives can inform an **existing** question. Write it beside the question, with the period and the number of cases, and leave the question
open: "highest `limit` seen: 100 in 41,812 requests, 1 to 30 June. Observed only."

- Never seen is not impossible. The screen may prevent it, or the export may be filtered.
- The highest value seen is not the limit.
- Group by method, path and status together. A `GET` and a `POST` on the same path are two different promises.
- Name the questions that the data does not reach. Those need a person.

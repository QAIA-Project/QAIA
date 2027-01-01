# Reading evidence and writing what it supports

## Who had the wrong value first?

| What you see | What it suggests |
|---|---|
| The answer of the server is already wrong | The server or what is behind it. Not the browser's display |
| The answer is right, the screen is wrong | The page, its state or its cache |
| The request is already wrong | The form, the page, the client |
| Right after a reload | Something was kept: page state, browser cache, server cache, or a calculation made later |
| Right for one user only | Data, rights, language, experiment, version |
| `304`, `age`, `cache-control`, `x-cache` | A cache answered: which one? |

Two answers to the same question that differ a few seconds apart, with the same data, mean that something on the server was updated late.

## Intermittent defects

Give tries and failures, for each condition. With a failure rate p, n successes in a row happen by chance with probability (1 - p) to the
power n. At 40%, one success is 60% likely by chance: it says nothing. Six in a row leave less than 5%.

## Duplicate, related or new?

1. Same wrong result, same place, newer version: comment on the ticket, with the version.
2. Same rule broken in another document or screen: comment, and propose to widen the title.
3. Fixed ticket, same failure: reopen or create with a link, as the team does. Say in which version it was fixed.
4. Same words, other fact: say in one line why it is different.

Give the next person the test that decides between the remaining possibilities.

## Severity

| Level | Harm |
|---|---|
| Blocking | Money, data or safety lost, or the main journey impossible with no way round |
| Major | An important function wrong, a way round exists and is hard |
| Minor | Limited harm, easy way round |
| Trivial | Appearance |

One cent wrong on each legal document can be major because of the number and the law. Say the reason, not only the level.

## Before

"Search is broken again!!! Typing a name shows the wrong people, it must be the index. Happened to John Smith (john@acme.com)."

## After

```
Title: Customer search returns the previous search's results when typing quickly
Version 4.1.0, staging, Firefox 133, support agent account
Steps: 1. Open Customers. 2. Type "mar", then within a second "martin".
Expected: only customers containing "martin" (help page "Search")
Observed: 12 customers containing "mar", the field shows "martin"
Frequency: 4 of 10, never when typing slowly (0 of 10)
Evidence: GET ?q=martin answered at 10:02:01.120, GET ?q=mar answered at 10:02:01.480, after it
Severity: major, an agent can open the wrong customer. Way round: type again
To check: the page shows the last answer received, not the answer to the last question (not verified)
```

# Tools, commands and hotfixes

## What a coverage map does not see

- Files that are not code in the measured language: templates, SQL, views, configuration, styles, translations.
- Code reached by another process, a job or a message.
- What was written after the map was made. Ask for its date, and for the share of new files it ignores.
- New behaviour on lines already covered: covered is not checked.

Use it to add tests, not to exclude with certainty.

## Commands

| Tool | Selection |
|---|---|
| Jest | `jest --findRelatedTests src/a.ts`, `--changedSince=main` (follows imports only) |
| Vitest | `vitest related src/a.ts --run`, `--changed main` |
| pytest | `pytest -k "invoice or report"`, markers `-m`, `--lf` for the last failures |
| Playwright | `playwright test --grep "@invoice"`, `--only-changed=main` (follows imports of tests only) |
| Maven | `mvn test -Dtest='Invoice*,Report*'` |
| Gradle | `gradle test --tests '*Invoice*'` |

Check the number of tests found: zero found can be green.

## One-line hotfix

1. Test that reproduces the defect, red before, green after.
2. Tests of the function, and of each caller that shows or stores its result.
3. Three to five main journeys.
4. Rehearse the way back.
5. Full suite right after, started at once, with someone who reads the result.

For a change in rounding or a formula, compare old and new on real recent data, and look at every difference: quicker and stronger than many tests.

## Choosing under a limit

Value of a group = probability that this change breaks it x harm, divided by its minutes. Start with the highest. A group of 10 minutes that protects payments passes before
three short ones on display. Split a long suite if only a part is concerned.

## Example

Limit 20 minutes. Change: maximum length of a name from 50 to 200.

| Group | Min | Reason |
|---|---|---|
| customer form | 4 | Direct |
| labels and PDF | 7 | Long name cut or overflowing |
| partner export | 5 | Partner's column has 50 characters: a contract |
| login | - | Left: name not used |

16 of 20 minutes. By hand: print one label with 200 characters. Full suite tonight, 02:00.

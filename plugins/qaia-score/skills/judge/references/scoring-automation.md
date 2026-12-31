<!-- Absorbé le 2026-08-24 : cette page était la skill `automation-score`.
     Elle n'est plus une unité installable — elle est une étape de `judge`.
     Le contenu est DÉPLACÉ, pas récrit : ce qui a été éprouvé le reste. -->

> **Ce que cette étape fait.** Score QAIA-generated Playwright test code on two separate tracks - a deterministic static pass plus a mutation pass that inverts each assertion and requires it to go red, then a 6-dimension LLM rubric for what no machine can see. Read-only over code - it judges, it never edits. Use to review generated automation before it is trusted, or to check whether a suite's assertions are load-bearing at all.

# automation-score — the judge of generated test code

Applies to the Playwright code produced by `automate` (and its sibling
`qaia-playwright:probe`) for **one** test book. It **scores only** — see the
scoring-only guardrails in `../README.md`.

**Why this skill exists.** Generated code was, for most of this project's life, the only QAIA
output reviewed solely by its own producer — `automate`'s self-review step — in direct exception
to rule 3, *a producer plugin never grades its own output*. The two defects a campaign found in
generated code (a missing blocking assertion; page-objects-as-fixtures bypassed) are exactly the
class of defect no judge was looking for. This skill is that judge.

## The three tracks, and why they are never summed

| Track | Answers | Can it be automated? |
|---|---|---|
| **Static** | Is the code shaped the way the rules require? | Fully — counts and patterns |
| **Mutation** | Is each assertion *load-bearing* — can it fail at all? | Fully — needs a runnable suite |
| **LLM rubric** | Does it assert **the right thing**? | No — this is the judgment call |

**Never add these numbers together.** A perfect static score does not make the code faithful; a
high rubric score does not cancel a blocking mutation survivor. Same separation, same reason, as
structural score versus rubric on the test book side: one measures form, the other substance, and
averaging them hides whichever is worse.

## Prerequisites

- The generated test directory (`*.spec.*` or `*.test.*`, `pages/`, `fixtures.js`, `playwright.config.js`).
- The source test book — `.feature`, `coverage-matrix.md`, `synthesis.md`. Without it, tracks 1
  and 2 still run; the rubric's fidelity dimensions cannot be scored, and you say so rather than
  scoring them anyway.
- For the mutation track only: a runnable suite (dependencies installed, target reachable).

> **Ce que cette skill promet, et depuis quand.** La note vient d'un **programme fige, livre
> avec le plugin** (`scripts/`), pas d'un algorithme rejoue de memoire : deux passages sur le
> meme fichier donnent le meme resultat, et la note est comparable d'une semaine a l'autre.
>
> Ce n'etait pas vrai avant le 2026-08-09. La skill demandait alors de materialiser l'algorithme
> en session depuis sa propre prose -- ~300 lignes d'expressions regulieres re-derivees a chaque
> invocation. Une revue independante l'a releve ; le prix a d'abord ete ecrit, puis supprime.
> **Rien ne s'execute tout seul pour autant** : le fichier est lu et lance par Claude quand vous
> invoquez la skill, avec vos droits, et vous pouvez le diffier, l'epingler ou refuser.

## Track 1 — Static pass (deterministic, run first)

**Run the shipped scorer. Do not re-implement it.**

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/automation_score.py" \
  --tests-dir <suite> --testbook <test book> [--profile universal|qaia]
```

This reads the suite and never runs it. The mutation track needs `--run-cmd "npx playwright test"`,
which **executes the judged code with the user's rights**: ask first, and add it only on a yes.

It prints JSON on stdout and exits 1 as soon as a finding is blocking, or when no score can be given.
A wrong call prints one `BROKEN:` line and exits 2. Standard library only.

**Which files are read.** `*.spec.*` and `*.test.*`, Playwright's own default. A file that imports
another runner is set aside, and so is a `*.test.*` or `*.spec.tsx` file that shows no sign of
Playwright: Jest, Vitest and component tests use the same names. Every file set aside is named in the `test-files-not-scored` note. **Read
that list out**: a score that leaves test files out is not the score of the whole suite.

> Si `${CLAUDE_PLUGIN_ROOT}` n'est pas defini dans votre environnement, le fichier se
> trouve a cote de cette skill : `../../scripts/` depuis le dossier du SKILL.md.


This file ships **inside the plugin** as of 2026-08-09. Until then this skill asked you to
materialise the algorithm in session from the prose below — which meant re-deriving ~300 lines of
regular expressions on every invocation, so two runs on the same file could legitimately disagree.
A score that is not reproducible is not a score. Nothing auto-executes: this is a pinned, readable
file that Claude runs with your permissions when you invoke the skill, and you can diff it,
pin it, or refuse to run it.

**The algorithm below is documentation of what the scorer does — it is not a specification to
re-implement.** If the two ever disagree, the file is right and this text is stale; say so rather
than reconciling them by hand.

**Without code execution**: apply the algorithm by hand and **say plainly that the number is an
estimate, not the scorer's verdict**.

**Budget /100:**

| Component | Weight | Assessed when | Measured as |
|---|---:|---|---|
| Substantive assertions | 30 | always | share of tests containing at least one assertion on real SUT state |
| Timing discipline | 15 | always | share of tests no fixed wait (`waitForTimeout`, `networkidle`) touches, in their body or in a hook of their file |
| Robust selectors | 25 | the suite uses a role locator somewhere | `getByRole`/`getByTestId` versus raw CSS/XPath selectors |
| POM-as-fixtures | 20 | the suite shows a page-object structure | specs import the fixtures rather than driving `page` directly |
| Traceability | 25 | at least one test carries a requirement reference | tests carrying a resolvable reference in their title or in Playwright's `tag` option (their own or their group's), and test book scenarios having a test |

The weights are **rescaled to 100 over the dimensions assessed**. A dimension not assessed is
named in `scoreScope.excluded` and in `notes`, never scored zero; `--profile qaia` assesses all
five. Read `scoreScope` before the number: a score over two dimensions is narrow, and says so.
Timing discipline joined the two always-assessed dimensions on 2026-11-23 (#112): before it, a
foreign suite with fixed waits on the meter could display 100.0. A fixed deduction per wait was
measured against it on seven foreign suites and refused: 8 of their 22 waits prove an *absence* (no
XSS fired, no layout shift), where a delay is the test itself. **Read the findings, not only the
total**: a large suite dilutes its waits.

**Tests in a loop are read, and what is not read is said.** `for (const c of cases) test(c.name, …)`
counts as one test, shown as `<variable title: c.name>`. Its identifier may sit in the data, which the
scorer does not read: such a test is neither credited nor charged for traceability, and
`variable-titles` lists it. A `test(` call the scorer cannot read as a test is counted in `tests_unread` and
named in `unread-test-calls`: **quote that note**, the score leaves those calls out. A body passed by
name, `test(c.name, runCase)`, is not read either: `bodies-not-read` lists it, and
a suite made only of those gets no score.

**Tests that never run are counted apart.** `tests_skipped` holds those skipped by their declaration,
their group, or an unconditional `test.skip()` in their body or a `beforeEach`; they are neither
credited nor charged in the two always-assessed dimensions, and a suite where everything is skipped
gets no score. `tests_conditionally_skipped` holds those a condition may skip
(`test.skip(isMobile, 'reason')`): they stay in `tests_active`. Report both next to the score.

**Findings that are blocking regardless of score:**

- a test whose scenario has a `Then` but whose body contains **zero** assertions;
- a tautological or contentless assertion (`expect(true).toBe(true)`, a literal or a variable
  compared to itself);
- `test.only`, `test.fail.only` or `test.describe.only`: every other test is left out of the run and the report stays
  green;
- a web-first matcher without `await` (`expect(locator).toBeVisible();`): the test ends before the
  verdict;
- `.toBeDefined()` / `.not.toBeNull()` on a locator handle — always truthy, since locators are
  lazy;
- **a scenario the test book flagged as resting on an open question (`@low-confidence`,
  `# open: Q…`) whose test carries no trace of the flag.** The severity is not in the code, it is
  in what happens the day that test goes red: the reader cannot tell *the open question just got
  answered* from *the product regressed*, and the cheapest resolution is to align the expected
  value with the application — silently converting a finding into a specification.

**What earns no credit.** An assertion inside a comment or a string is not one. An assertion whose
failure is swallowed (an empty or log-only `catch`) is reported as `swallowed-assertion` and not
counted: harmless around an optional banner, blocking through *zero assertions* when it is all the
test has.

**Findings reported but never blocking** — these are shape facts handed to a human or to the LLM
rubric, because deciding whether they matter needs the specification, which a static pass has not
read:

- **every assertion in a test being one-sided** (`not.toBe(x)`, `length > 0`): the test cannot
  distinguish the refusal under test from any other refusal, nor from the forbidden behaviour
  returning a different value. Only report it when *all* assertions in the test are one-sided —
  a test that asserts `not.toBe(200)` and then reads the error body has the attributable evidence.
- **a comment or report citing a file that does not exist**: a citation looks authoritative
  precisely because nobody follows it.
- **every assertion of a test sitting under a condition** (`conditional-assertion`):
  `if (await x.isVisible()) { await expect(x)… }` stays green when the element never appears. An `if` /
  `else` that checks, throws or skips on each side is not reported. Eleven foreign suites (2,803 tests)
  contain none, so the rule has raised no false alarm there and has not been seen at work either: that
  is why it does not block. A loop over an empty list, an early `return` and a ternary are not read.
- **a fixed wait** (`waitForTimeout`, `networkidle`) standing in for a real condition. Not
  blocking — a suite can be correct and slow — but it weighs on *Timing discipline* above.

Report `scenarios_without_test` separately: a scenario the book demanded and the code never
automated is a coverage gap, not a code-quality one, and blending them hides it.

## Track 2 — Mutation pass (the one that proves assertions can fail)

For each assertion, **invert its expected value**, re-run the owning test, and require it to go
**RED**. An assertion that survives its own inversion is decorative: it cannot fail, so it tests
nothing.

- **The mutation is applied to the TEST, never to the system under test.** This is what makes the
  track usable against any target — including public sites nobody owns — and keeps the score
  comparable between runs. Never mutate the SUT.
- A test whose title is computed cannot be selected by name: its mutations run the whole suite.
  A failure elsewhere is not a kill: after each red the original suite is run again, and if it is red too
  the mutation goes to `mutation.errored`.
- **Survivors are blocking.** Report each with `file:line` and the inversion applied.
- A spec file that is a symbolic link leading out of the suite is never mutated: it is listed in
  `mutation.outside_suite` and blocks, because its assertions were not tested.
- Files are restored byte for byte, also after an interruption (a `kill -9` excepted). An edit the
  user makes meanwhile is kept, minus the inverted line, and the file's remaining mutations go to
  `mutation.errored`. When that line cannot be told apart, or the file cannot be written, it is listed in
  `mutation.not_restored` and blocks. **Tell the user not to edit the suite during the run.** A file that is not valid UTF-8 is never
  mutated: it is listed in `mutation.not_utf8` and blocks, for the same reason.
- Only `--max-mutations` assertions are tested (25 by default, 0 for all), spread over the files. When
  some are left out, `mutation.notes` says how many assertions and files: **quote it with the kill
  rate**, which is then that of a sample.
- If the suite cannot run, report `mutation.status = blocked` and say plainly that **the
  assertions have not been shown to be load-bearing.** Do not let a good static score stand in
  for it, and do not present the run as scored. The same sentence is owed for **any** state that
  is not a completed mutation run — `skipped`, or the field missing altogether. `skipped` is the
  weaker of the two, not the safer one: `blocked` means it was attempted and could not run,
  `skipped` means nobody tried.

**The honest limit, stated rather than buried.** Mutating the test proves an assertion is
sensitive to *its own* expected value. It does **not** prove it asserts the *right* thing — a
test asserting the wrong message, consistently, kills its mutant perfectly. That second question
is track 3's, and the two numbers never merge.

## Track 3 — LLM rubric (6 dimensions, /12)

Scores **only** what tracks 1 and 2 cannot see. Read their output, **take their facts as given,
and do not re-score them.**

Judge in a **fresh context**: give the test book, the generated files and the tracks 1-2 output —
**never the generation session's reasoning.** A judge that saw the code being written scores the
intention rather than the artifact.

| # | Dimension | 2 | 1 | 0 |
|---|---|---|---|---|
| 1 | **Then-fidelity** | Every test asserts what its scenario's `Then` states — same observable, same expected value; a vague `Then` stays vague rather than inventing precision | One test asserts a neighbouring observable (the URL where the `Then` names a message) | A test asserts something the `Then` never claimed, or silently strengthens/weakens it |
| 2 | **No invented expectation** | Every concrete literal traces to the book, the US, or observed behaviour — and where chosen for automation, a comment says so | A literal appears without provenance but is plausible and harmless | A literal contradicts the source, or an assumption is encoded as a requirement (**plausible-but-wrong**) |
| 3 | **Negative tests really refuse** | Each negative scenario asserts the *refusal itself* — error shown, state unchanged, access denied | Asserts only "not redirected" or similar single-sided evidence | Would pass against an app that silently does nothing |
| 4 | **Ambiguity preserved, not resolved** | `[open]`/`@low-confidence` scenarios encoded as the book states them, with a comment saying the expectation is unconfirmed and a failure is an answer, not a bug | Flag carried, no explanation of what a failure would mean | The code quietly picks one reading and asserts it as settled |
| 5 | **Assertion strength matches the claim** | Where the scenario claims absence, the test distinguishes "hidden" from "not in the DOM"; where it claims a value, it asserts the value, not visibility | Weaker than the claim but still directional | Compatible with the very failure mode the scenario exists to catch |
| 6 | **Honest handling of what could not be automated** | Anything the book demanded but the code cannot verify is named explicitly — comment, `test.fixme` with a reason, or a note in the run report | Mentioned vaguely | Silently dropped: the scenario looks covered and is not |

**Rules**: justify every score in one sentence, cite a `file:line` for every claim — *a score
without a citation is invalid* — and when hesitating, take the **lower** score.

## Output

1. The **static** result: score /100, the budget breakdown, and every blocking finding.
2. The **mutation** result: `total / killed / survived`, each survivor with its `file:line`, or
   `blocked` with the reason.
3. The **rubric** table: dimension, score, one-line justification with `file:line`, and the total
   /12.
4. **Top-3 fixes** — the three changes that would most improve the code.
5. **What I could not verify** — anything unavailable from the files alone. *An empty list here
   is itself suspicious.*

**Release reading**: rubric ≥ 9, no dimension at 0, and **no blocking finding open in either
deterministic track.** A blocking finding is never outweighed by a rubric score.

Write the result next to the run evidence. Do **not** write the manifest's `gate` block — that
belongs to `aptitude-gate` (contract: no producer scores itself, and no scorer gates itself
either).

## Guardrails

- **Reads and scores; never edits code.** Proposing a diff is allowed; applying it is not.
- **Never fabricate a finding to look thorough, and never soften a real one to be agreeable.**
- **Never merge the three numbers**, and never let one substitute for another — least of all a
  static score standing in for a mutation run that never happened.
- If the suite could not run, the run is **not scored**; it is reported as unrunnable with what
  is missing.

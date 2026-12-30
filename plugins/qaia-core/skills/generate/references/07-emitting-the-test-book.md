# Step 7 — the test book

Prerequisites: `03-design.md`, `04-priorities.md`. Output: `.qaia/testbooks/<US-ID>/`.

## The shape — copy it exactly

One `.feature` per functional area. The file is the whole output: no code fence, no preamble. Its
first non-comment line is the `Feature:` line, at column 0. The arrows below are not part of it.

```
Feature: <name>                                    <- column 0

  # condition: AC2-C3                              <- the condition(s) covered, always
  # open: Q5 - <the question, in one line>         <- only if it rests on a question
  @QAIA-US-004-001 @AC2 @P1 @e2e @boundary         <- one line of tags
  Scenario: <name>                                 <- column 2
    Given <state>                                  <- column 4
    When <the one action>
    Then <the one observable outcome>

  Scenario Outline: <name>
    Given <...>
    Examples:                                      <- column 4
      | header | header |                          <- column 6
```

- **Keywords in English, always**, whatever the project language; only the prose inside a step
  follows it. `Background:` sits at column 2 and carries no tag. No trailing whitespace, one space
  between tags.
- **Tags**: `@QAIA-<US-ID>-<NNN>` (never reused), `@AC<n>`, `@P1|@P2|@P3`, exactly one level
  `@e2e|@api` **read from the condition**, exactly one technique from step 4's palette (`@smoke`
  replaces it on the journey). `@negative` on a refusal, an error or a denied access.
  `@low-confidence` when the scenario rests on an `[assumption]` or `[open]` item.
- An `@api` scenario has its own shape: `references/api-steps.md`.

If the repository's `gherkin-lint` disagrees with this page, the linter is right: say so.

## The rules

- **Atomic**: one behaviour, one `When`, no second behaviour hidden in the `Then`. Preconditions
  are states ("a patient with 3 upcoming appointments"), never click-paths; no credentials.
- **`Scenario Outline`** for values of the *same* behaviour with the same priority and confidence.
  Prefer it to near-identical scenarios: a reader reviews one, not five.
- **Every outcome is observable**: name the value, the message, the state or the record a tester
  would look at. "It is refused" alone does not say what to check: "the booking is refused and
  the slot stays available" does.
- **Nothing contradicts the source, nothing is invented in silence.** On an `[open]` item, write the
  proposed default, tagged and commented. No message or screen the source does not mention, unless a
  question covers it.
- **Literals are computed and grounded**: do the arithmetic. If a value depends on a parameter the
  source does not give, assert the relation, or declare the fixture (`# rate-assumption: …`).

## Steps — first generation

1. **Scope.** Every `[source]` condition, whatever its priority, plus the `[added]` ones at P1 and
   P2, plus any `[added]` P3 that rests on a question. The other `[added]` P3 are deferred unless
   the user asks. Group plain `[source]` P3 conditions in outlines rather than dropping them.
2. **Duplicates.** Look in the project's committed `.feature` files; propose reuse. ⚠ VALIDATION if
   any. Record the result in the matrix, "none found" included.
3. **Write the scenarios**, sequentially. One sub-agent per criterion is possible on a very large
   story; it costs more, so ask first.
4. **Consolidate**: one vocabulary (`knowledge/glossary.md` if present), redundant scenarios merged,
   common state in a `Background` true for 100 % of the file.
5. **Lint**: `references/emission-lints.md`, before showing anything. Then write
   `state/<US-ID>/generated.snapshot.md`: one ID and content hash per scenario.
6. **Write** `coverage-matrix.md` (criterion, condition, scenario ID, priority, reason, confidence;
   deferred conditions at the end) and `synthesis.md` (contract in `../README.md`). The synthesis
   refers to the matrix; it does not copy it.
7. ⚠ VALIDATION: present the synthesis. Update `journey.md`, then run step 8.

## Steps — regeneration

1. **Find human edits first**, by hash against the snapshot. Without a snapshot, treat every
   scenario as edited and say so. Update checkpoints `00` to `04`, then compute the diff over the
   **whole** book: unchanged, modified (old and new), new, obsolete.
2. ⚠ VALIDATION for each edited scenario that would change and each obsolete one. Never overwrite or
   delete a human edit without explicit approval.
3. Regenerate matrix and synthesis; the synthesis gains a `CHANGELOG` section.

# The deterministic structural pass

## Why it runs first, and why its number never merges into the judged one

An LLM reading prose and scoring it swings by whole grades between two runs on the same file —
and swings **generously** on prose it could have written itself. A mechanical pass over structure
does not move at all.

That is the whole argument. This skill audits *any* book, including ones QAIA never generated, so
it must not skip the one pass that is immune to LLM self-indulgence — and it must not let that
pass be averaged into a judgement that is not.

## How to run it

**In Claude Code**: run the **shipped** scorer. Do not re-implement it.

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/structural_score.py" --batch <folder of .feature files>
```

It exits 1 when any book is FAIL or UNSCORED, 0 otherwise (CONCERNS included): a CI step can rely on it.
It exits 2, with a `BROKEN:` line, when it could not run: no book found, an option without its
value, or an argument it does not apply.

- `--batch` reads the subfolders too, and `file` is the path relative to the folder you passed. Two
  things are left out and announced on stderr: `node_modules`, and an `export/` file identical to the
  book next to that folder. Repeat that line in the report when it appears.
  A folder reached through a symbolic link is not followed.
- A file that is not valid UTF-8, or cannot be opened, is **UNSCORED** with the reason; the other
  books are still scored. Never report it as judged.
- Every lost point has a line in `findings` naming the scenario and the step: quote it, do not guess.

If `qaia-score` is not installed, say so and offer the one-line install rather than rebuilding the
algorithm from this page.

> **Corrected on 2026-08-24.** This page used to say "materialize a throwaway script implementing the
> algorithm below". The scorers have shipped in `plugins/qaia-score/scripts/` since 2026-08-09
> (ADR 0002), so a reader who followed it got **a scorer reinvented by the model on every run**: the
> very thing shipping the code was meant to remove. A check now ties the pages to the tools:
> [`check_skill_cli_claims.py`](https://github.com/QAIA-Project/QAIA/blob/main/eval/tools/check_skill_cli_claims.py).

The reference implementation, and the proof that it discriminates:
[`eval/tools/structural_score.py`](https://github.com/QAIA-Project/QAIA/blob/main/eval/tools/structural_score.py)
and [`eval/baselines/structural-score.md`](https://github.com/QAIA-Project/QAIA/blob/main/eval/baselines/structural-score.md).
**The algorithm described below documents what the scorer does; it is not a specification to
re-implement.**

**Without code execution**: execute the algorithm step by step and **say so** — reproducible by
construction of the prompt, and weaker than running the code.

Run it on **every** `.feature` file collected in step 1.

## Budget /100

| Component | Points | Measured as |
|---|---:|---|
| Readability | 25 | |
| Completeness | 30 | % of ACs covered by a scenario that *really* asserts, when a source or AC list is available — otherwise % of scenarios with a real assertion |
| Coherence | 20 | no truncated step |
| Traceability | 25 | stable ID + AC link |

Bands: **PASS ≥ 80**, **CONCERNS ≥ 60**, **FAIL < 60** — or FAIL outright on a forced stop,
whatever the score.

## Detectors that force a structural FAIL regardless of score

### C1 — hollow AC

A `Then` whose only evidence is an image, table or screenshot reference. **Not counted covered.**

### C2 — no expected result

A `Then` that is empty, or that only restates success — "works", "responds correctly" — with no
verifiable value, state or status. That is a question, not a test.

**What it lets through, so read for it yourself**: a digit or a quoted text anywhere in the `Then`
counts as concrete. `I like 3 kinds of tea`, `step 2 begins` and `"the thing" happens nicely` all pass
without a finding. No rule tried so far tells them from `the API responds 201`
([measure](https://github.com/QAIA-Project/QAIA/blob/main/eval/vague-literals-2027-01-01/REPORT.md)).
Name such a `Then` in the checklist review; the structural number will not.

### No action (a note, at no cost)

A scenario with an expected result and no `When`, `Background` included, is named in `notes`. It may
describe a state, or keep its action in a `Given`. If it does neither, tell the user that a reader
cannot know what to do before checking.

### Fabrication sniffer

Technical literals (URL, host, port, id, amount) untraceable to the source or oracle when one is
provided, plus `[À DÉFINIR]` / `TODO` / placeholder markers (−5 each). **≥ 3 hits → forced STOP.**

**Feed it the source when one is available.** Pass `--source` / `--acs` explicitly, and record
the command in the report. They describe one book, so `--batch` refuses them: score that book alone.

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/structural_score.py" <book.feature> --source <source.md> --acs AC1,AC2
```

**If a source or matrix exists in the inputs but was not passed, the report must say the sniffer
and the completeness score ran blind.** Never print `sniffer 0` or a completeness figure as if
they had been source-checked.

Run blind, `sniffer 0` means *"nothing was compared"*, not *"nothing was fabricated"*. Printed
without that caveat it is a false negative wearing the costume of a clean result — and the books
that have a source available are exactly the ones that most deserve the check.

### Redundancy (pesticide paradox)

A finding, and 3 points per scenario (15 at most), only when **every step is identical**, `Then`,
docstrings and `Examples` rows included. Case and spacing are ignored in a step, not in a docstring.
The title does not count.

Scenarios with the same `Given`/`When` shape but another literal, docstring, `Examples` row or `Then`
go to `notes`, at no cost: a boundary pair and a copy-paste look the same once literals are removed, so a human decides.

**What it lets through**: a copy whose `Given` or `When` is worded differently, by even one word, is
neither charged nor noted.

**A real per-value behavioral difference is not a duplicate**: a distinct validation rule or a
distinct boundary must not be flagged as one. Flagging genuine boundary coverage as redundancy is
how this detector, applied carelessly, argues for deleting the most valuable scenarios in a book.

## Relationship to the checklist

Two numbers, reported side by side, **never averaged**.

A forced structural STOP caps the eventual gate at **FAIL** no matter how the 8-dimension
checklist scores. The structural pass can override *toward* FAIL; it never upgrades a checklist
verdict. Two gates, the stricter wins.

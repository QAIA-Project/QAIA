# QAIA — dashboard

Two numbers, and only two: the ones the [redesign spec](superpowers/specs/2026-08-24-qaia-refonte-design.md)
keeps because neither depends on anything QAIA produced itself. Work order is in
[`ROADMAP.md`](ROADMAP.md) (French); the former chronological record is archived in
[`archive/STATUS-en.md`](archive/STATUS-en.md).

*Last updated: 2026-12-30.*

## 1. PASS rate on test books QAIA did not write

| | |
|---|---:|
| **PASS, default rubric** | **124 / 244 (50.8 %)** |
| CONCERNS / FAIL / not scoreable | 54 / 56 / 10 |
| corpus | the 15 repositories frozen on 2026-08-09, **each pinned to a commit**: 15 of 15 digests identical to the freeze |
| spec reference, replayed on this corpus | 96 (the level of the `--third-party` opt-in); target: the default at least that high |

**Target met: 124 ≥ 96.** The former figures 101 and 107 were measured on a corpus that had
already drifted (257 files); they do not describe this one
([#119](https://github.com/QAIA-Project/QAIA/issues/119),
[report](../eval/corpus-remeasure-2026-11-23/REPORT.md), French).

Replay:

```
python eval/tools/fetch_corpus.py eval/gherkin-external-2026-08-09/corpus.json <dir>
python eval/tools/score_corpus.py <dir>
```

Latest changes, on the frozen corpus: an observed state ("is refused", "is updated", "the loan is
<status>") counts as an expected result (120 → 124, on 2026-12-30, a fix to the tool); a state verb ("is visible", "displays") counts again as an
expected result, which a coding slip had prevented since 2026-08-10 (104 → 120, on 2026-12-30: a fix
to the tool, not progress in the books); a docstring is no longer read as scenarios (98 → 104),
after the two duplicate-detector fixes of 2026-08-24 (96 → 98).

## 2. Number of real users

| | |
|---|---:|
| **human pilots who ran the journey** | **0** |
| GitHub stars / forks / watchers | 0 / 1 / 0 |

The number that matters most, and the only one no commit can move: it depends on someone else
([#89](https://github.com/QAIA-Project/QAIA/issues/89)). The pilot kit is
[`PILOT-KIT.md`](PILOT-KIT.md).

## What the product is today

**4 skills, 3 plugins**: `qaia-core` 0.8.0 (`generate`), `qaia-playwright` 0.4.0 (`automate`,
`probe`), `qaia-score` 0.7.1 (`judge`). Pre-alpha.

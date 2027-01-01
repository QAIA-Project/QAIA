# The scorers, shipped

Three pinned scorers, which the matching skill **runs** instead of describing them again, and the
manifest validator. A fifth file is the JavaScript reading they share.

| File | What it scores | Dependencies |
|---|---|---|
| `structural_score.py` | the quality of a Gherkin test book | standard library only |
| `automation_score.py` | the substance of a Playwright suite (static track + mutation) | standard library, with `structural_score.py` and `js_source.py` next to it |
| `spec_suite_drift.py` | the gap between an OpenAPI specification and the suite that tests it | **PyYAML**, and `js_source.py` next to it |
| `js_source.py` | nothing, and it does not run on its own: it finds the tests in a JavaScript or TypeScript file, for the two above | standard library only |
| `validate_manifest.py` | nothing: it checks that `manifest.json` respects `OUTPUT-CONTRACT.md` | standard library only |

Their output, messages and `--help` are in English. The comments inside the code are in French, the
working language of the project.

## Why they are here

Until 2026-08-09, these three skills asked the model to **materialise the algorithm in session** from
their own prose, then to run it. The promise the project puts first — "a deterministic score, not an
LLM grading itself" — therefore held inside the QAIA repository, where these files are pinned and run
by a CI, and softened at the delivery boundary: what the user received was a model re-deriving ~300
lines of regular expressions on every invocation. Two runs on the same file could legitimately
diverge.

An independent review pointed it out. The cost was first simply written down, then the decision was
taken to remove it rather than document it.

## What this does not change

**Nothing runs by itself.** No hook, no agent, no MCP server, no install script. These files are read
and run by Claude when you invoke the skill, with your rights, in your session — exactly as before.
The difference is that the code is now pinned and readable rather than rewritten from memory: you can
diff it, pin it, or refuse to run it.

## What this changes

The phrase "100 % Markdown skills" is no longer true, and was removed everywhere it appeared.

## These files are copies

The originals live in [`eval/tools/`](https://github.com/QAIA-Project/QAIA/blob/main/eval/tools/) in
the QAIA repository, where a CI tests them on every commit by injecting faults. The copies above are
**byte-for-byte identical**, and
[`eval/tools/check_repo_structure.py`](https://github.com/QAIA-Project/QAIA/blob/main/eval/tools/check_repo_structure.py)
checks it on every CI run: if the original moves and the copy does not follow, the CI fails. A copy
with nothing watching it is a copy that silently stops matching.

## Running them by hand

```bash
python structural_score.py --batch <folder-of-books>
python automation_score.py --tests-dir <suite> --testbook <book> --skip-mutation
python spec_suite_drift.py --spec <openapi.yml> --tests-dir <suite>
python validate_manifest.py .qaia/reports/<US-ID>/manifest.json
```

The scorers print JSON on standard output and return 1 when a finding is blocking. The validator
prints one `PASS` or `FAIL` line per manifest and returns 1 at the first `FAIL`.

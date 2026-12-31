# Step 8 — the run manifest

Write `.qaia/reports/<US-ID>/manifest.json`, the envelope every QAIA plugin shares
(`../../OUTPUT-CONTRACT.md`), `"contract": "1.1"`. It projects the artifacts and invents nothing.
No test book → say which step is missing, never guess counts.

1. **Count from the files**:
   - `scenarios.total` = **executable cases**: an outline counts one per `Examples` row; `outlines`
     carries the unexpanded blocks. `byPriority` sums to `total` minus the `@smoke` journey;
   - `byLevel` (`e2e`, `api`) sums to `total`. If one scenario has no level tag, omit the block and
     say which;
   - `reqNegCovered` / `reqNegTotal` from `03-design.md`; the ratio as in
     `references/negative-ratio.md`; coverage from `coverage-matrix.md`;
   - `design.knowledgeApplied` = the `BR-KB-nnn` cited; questions, assumptions, `simulated` and
     low-confidence counts from `02-understanding.md` and the tags.
2. **Merge, never overwrite**: replace `design` and `openArbitrations`, append to `producers[]` and
   `artifacts[]`, leave `execution`, `gate` and a human-set `status` alone. On a first write, **omit
   `gate`** (not `null`): only `qaia-score` writes it.
3. **`openArbitrations`** lists every pending ⚠ VALIDATION, with its `sourceCheckpoint`.
4. **Read the time, never compose it**: `date -u +%Y-%m-%dT%H:%M:%SZ` just before writing, for
   `generatedAt` and your `producers[].at`. No command available → the date alone, never `T00:00:00Z`.
5. **Tell the user** in one line: cases by priority and level, criteria covered, refusals covered,
   pending decisions.

No secret, personal data or raw source in the manifest. If it disagrees with the files, the files
win: stop and say so. Without file tooling, print the JSON.

# Emission lints

Run them on the final set, after any merge, before showing anything.

**Blocking — halt and ask, do not emit then flag:**

1. **Every clause of `01-extraction.md` has a scenario.** A criterion with none is a hole in the
   book, not a low priority. Only a waiver the user approved lifts this.
2. **Every `[req-neg]` condition has a covering `@negative` scenario at its own level**
   ([ADR 0001](https://github.com/QAIA-Project/QAIA/blob/main/docs/adr/0001-negative-coverage-gate.md),
   [ADR 0008](https://github.com/QAIA-Project/QAIA/blob/main/docs/adr/0008-test-level-is-a-design-property.md)),
   or an approved waiver. An `[added]` one deferred at P3 stays listed with its reason. A refusal
   written with a positive assertion is a defect, not a decision for the user.

**Fix in place:**

3. One `When` per scenario; no second behaviour in a `Then`.
4. Every outcome names something observable.
5. Every asserted literal is computed, and its inputs are sourced or declared as fixtures.
6. `Background` holds only what is true for every scenario of the file.
7. `# condition:` above every scenario; `# open:` on every `@low-confidence` one.
8. No gap in the numbering without a `# retired: NNN` line.
9. The counts in the synthesis equal a literal count of tags in the files
   (`references/negative-ratio.md`).

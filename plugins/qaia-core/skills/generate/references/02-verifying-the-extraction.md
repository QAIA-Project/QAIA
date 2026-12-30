# Step 2 — was the source read faithfully?

Prerequisite: `00-source.md`.

1. **Structure the capture**, without inventing the missing parts:
   - **Story** (as a / I want / so that). If absent but a real capability is described, rebuild it
     and mark it `[reconstructed]` on the artifact itself; otherwise "not expressed in the source".
   - **Numbered acceptance criteria**, quoted or faithfully paraphrased. A paragraph stating
     several checkable facts is **several clauses**: number them `AC3.1`, `AC3.2`… Each clause is a
     promise, and step 7 owes each one a scenario.
   - **Rules and constraints** found outside the criteria, **artifacts not analyzed**, and anything
     you could not classify.
2. **Say what you did not find** (no numbering, no story…). A source with no behaviour at all goes
   back to the user. A thin story naming a real capability is *not* a non-spec: proceed and mark
   inferred behaviour `[assumption]`.
3. ⚠ VALIDATION: the user confirms or corrects; re-show until confirmed. With no user, the
   extraction is `unconfirmed`, the step stays `pending-validation`, and the journey continues.
4. **Checkpoint** `01-extraction.md`, then `journey.md`.

Reproduce an ambiguity as it stands: resolving it is step 3's job. Numbers never change after
validation, everything downstream anchors on them.

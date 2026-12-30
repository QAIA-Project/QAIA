# Step 3 — ambiguity hunt

Prerequisite: `01-extraction.md`. Check `knowledge/index.md` first: a project rule may already
answer a question. If production signals exist for the feature, `qaia-playwright:probe` can attach
evidence to a question; it never answers it.

## Steps

1. **Reformulate** in 3 to 5 sentences: who, what, why, main risk if it misbehaves.
2. **Hunt, criterion by criterion**, walking every category:
   - undefined terms and units; inclusive or exclusive thresholds;
   - **every duration or deadline: against which clock?** Attach the question to the criterion that
     computes, not the one that displays;
   - **every amount, percentage or cap: computed on which base, before or after which other
     adjustment?** One question per computation, even when a neighbouring one was already asked;
   - contradictions between criteria, or with the knowledge base;
   - missing behaviour: error paths, empty states, concurrency, permissions;
   - unspecified data rules: format, rounding, limits, uniqueness.
3. **Run the three passes** of `references/ambiguity-passes.md`: by criterion type, by pair of
   criteria, by triple. All mandatory.
4. **Write the questions**: `Q1, Q2…` without gaps, most impactful first, each with why it matters
   and your proposed default. About ten per pass; offer a second pass rather than flooding the user.
   Only gaps in the **requirement** qualify: whether something is easy to automate is not a question
   for the product owner.
5. **Classify each one** with the decision tree of the same page: `answered`, `[out-of-slice]`,
   `[open]` or `[assumption]`.
6. ⚠ VALIDATION — show the questions under this callout, verbatim:

   > **If you own the product rather than the tests, read this. You do not need the rest of
   > this page.**
   >
   > - **What you're being asked:** the specification does not say what should happen in the
   >   cases below. You are being asked what the *correct behaviour* is — not how to test it.
   > - **Why it matters:** every answer becomes a test. Don't answer, and we write a test asserting
   >   our best guess, which will pass, look green, and prove nothing about your actual rule.
   > - **If you don't answer:** on low-risk points we apply a stated default and mark it as an
   >   assumption. On money, safety, health data, minors or legal evidence we decide nothing: the
   >   point stays open and its tests are flagged as resting on a guess.
   >
   > "I don't know" is a useful answer. The unusable one is silence.

   "Not specified" from the user makes a low-risk default an `[assumption]`, and leaves a genuine
   product decision `[open]`.
7. **Checkpoint** `02-understanding.md`: the reformulation, one table of questions (ID, question,
   why, default, status), and one line per category of step 2 and per pass of step 3 — its question
   IDs, or "nothing: `<reason>`". A category with no line reads as forgotten. If an answer states a
   reusable rule, offer it as a `knowledge/` entry.

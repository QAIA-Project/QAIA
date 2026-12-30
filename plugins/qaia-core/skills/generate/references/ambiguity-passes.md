# The three passes, and how to classify what they find

## By criterion type

- **State machine** — can a state be reached twice? Does "supersedes" point to the immediate
  predecessor or the whole chain? Forbidden transitions, terminal states.
- **Auth, tokens, permissions** — revocation versus expiry, scope change mid-session, what each
  response path reveals.
- **Sorting, pagination** — ties, out-of-range pages, the shape of an empty result.
- **Thresholds, quantities** — inclusive or exclusive at every bound, rounding, units, clock, base.

**Never pick test data that dodges an undefined case.** Distinct dates chosen to avoid an
unspecified tie-break hide the question: number it first.

**An unstated access boundary is a question, never an assumption.** If the source does not say
whether an action needs authentication, it is `[open]`.

## By pair of criteria

For every pair sharing a resource, an entity or a time window: what happens when the outcome of
rule A feeds rule B at B's boundary? Log each as covered, `[assumption]` or `[open]`.

## By triple

Some contradictions need three rules: one that restricts a state, one that filters or scopes, one
that shapes the error. *Example: an archived invoice (rule 1), listed for one branch only (rule 2),
in a shop that answers "not found" for anything a user may not see (rule 3). Empty list, or "not
found"?* Each pair is consistent; the triple is a mandatory question.

## Classification — first match wins

1. **The source answers this exact case** → `answered`, cite the line. A quote about the maximum
   does not answer for the minimum.
2. **The answer likely lives in a sibling story** → `[out-of-slice]`, name the story.
3. **Protected domain and silent source** (minors, money, billing, health data, legal evidence) →
   `[open]`. Exception: an answer that is mechanically forced, because the opposite is absurd, is
   an `[assumption]`. Rates, caps, rounding and grace periods are policy, hence `[open]`.
4. **A default a reasonable practitioner accepts without escalation** → `[assumption]`.
5. **Otherwise** → `[open]`.

<!-- Examples here must never come from a story of eval/gold-set: three times, a run "found" an
     ambiguity this page had handed to it (US-001 twice, US-003; last one removed 2026-12-30). -->

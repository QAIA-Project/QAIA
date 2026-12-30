# Step 5 — standards as oracles

Run this step only when the story touches a published standard or comes with an API contract. The
standard supplies the edge cases **and** their expected results, cited, never guessed.

- **Built-in** (`oracles/library.md`, no network): card numbers (Luhn), dates (ISO 8601), email
  (RFC 5322), HTTP semantics, currencies (ISO 4217), countries (ISO 3166), IBAN (mod-97).
- **Project contract** (`oracles/openapi.md`): one OpenAPI or JSON Schema file the user designates.
  Resolve its internal `$ref` first, never fetch an external one. A contract with no documented
  4xx/5xx, or mutating operations with no declared auth, is **under-documented**: say so before
  presenting a near-empty result. An undocumented error path stays `[open]`; a refusal
  the contract implies without giving its code is still tested (`references/api-steps.md`). If the
  contract contradicts the story, ask: the story wins on intent, the contract on the API's shape.

## Steps

1. **Detect** the domains in `01-extraction.md` and `03-design.md`; name the oracle for each.
2. ⚠ VALIDATION — propose the cases under this callout, verbatim:

   > **If you own the product rather than the tests, read this. You do not need the rest of
   > this page.**
   >
   > - **What you're being asked:** this story touches something with a published standard. We can
   >   take the test cases and their correct answers from it. Does it apply to *your* product here?
   > - **Why it matters:** if it applies, results come from a citable rule instead of our judgement.
   >   If your system deliberately accepts what the standard rejects, these tests would fail on
   >   correct behaviour.
   > - **If you don't answer:** we do not apply it, and those edge cases stay untested.
   >
   > You do not need to know what the standard says. That part is ours.
3. **Add** the accepted cases to `03-design.md` as `[added]` conditions, tagged
   `@oracle:<standard>`; their scenarios carry `# oracle: <reference>`. An oracle case is never
   presented as a requirement of the story.

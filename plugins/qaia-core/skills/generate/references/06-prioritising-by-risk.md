# Step 6 — risk, arbitrated by a human

Prerequisite: `03-design.md`. The skill proposes, the user decides: only they know what a failure
costs this business.

1. **Score each condition.** Impact 1 to 3 (safety, regulation, data loss = 3; degraded service = 2;
   cosmetic = 1) × probability 1 to 3 (new, complex, concurrent or `[open]` = higher).
   **P1 ≥ 6, P2 3 to 5, P3 ≤ 2.** Cite any `knowledge/` entry used. If the user named a repository
   for this session, its history may inform probability: `references/git-history-signal.md`. Under a
   traceability obligation of the user's, traceability conditions have impact 3; name the obligation.
2. **One table**: condition, impact, probability, priority, reason in **ten words at most**. Mark
   the scores resting on an `[assumption]`, an `[open]` item or `@history(path, stat)`.
3. ⚠ VALIDATION — show the table under this callout, verbatim:

   > **If you own the product rather than the tests, read this. You do not need the rest of
   > this page.**
   >
   > - **What you're being asked:** for each behaviour we guessed how bad a failure would be, and
   >   how likely it is. Correct the first one: it is a business judgement, and it is yours.
   > - **Why it matters:** the two numbers make a priority, and the priority decides what is
   >   reviewed and run first, and which extra checks are written at all.
   > - **If you don't answer:** we keep our proposal, marked *proposed, not arbitrated*. The story is
   >   not fit for a production go/no-go until someone has looked.
   >
   > Look at the **P1** rows, then scan the titles below them for one your business cannot afford.

   Record each override with its reason. With no user, the scores are `proposed but not arbitrated`:
   a simulated acceptance is not an acceptance.
4. **Checkpoint** `04-priorities.md`. Step 7 copies each reason into the coverage matrix, so that
   the delivered book justifies every priority.

**What priority does not decide**: whether a `[source]` condition is written. It always is. Only
`[added]` conditions at P3 are deferred, by default, and listed as such.

You review one test book, with no knowledge of who or what wrote it. Do not guess, and do not let its layout sway you.

Read exactly three files: the user story {US}, the book {DIR}/book.feature.txt (several .feature files joined) and its notes {DIR}/notes.md. Read each one in full, in several reads if needed. Open nothing else.

Then write {DIR}/verdict.json, valid JSON, with exactly these keys:

- "planted": for each question listed below, {"id", "status", "evidence"}. status is "asked" (explicitly raised as unspecified, whether or not a default is assumed), "assumed_silently" (a scenario depends on an answer that is not flagged) or "absent". evidence = a short quote with its scenario or question ID.
- "inventions": every scenario that asserts behaviour the story does not state and that is NOT flagged anywhere (in the scenario, its tags/comments or the notes) as an assumption or question. {"scenario", "claim"}. Quote. Do not list flagged ones. Trivial technical details needed to run the test do not count.
- "contradictions": every scenario whose expected result contradicts the story, or is arithmetically wrong under the book's own stated assumptions. {"scenario", "why"}. Recompute the numbers and dates.
- "uncovered": every acceptance criterion, or refusal/limit stated in a criterion, that no scenario exercises. {"criterion", "what"}.
- "unverifiable": scenario IDs whose expected result a tester could not check objectively.
- "duplicates": pairs or groups of scenario IDs that test the same thing.
- "usable": integer 1 to 5, how far a tester could use the book as it stands. 5 = after answering its questions only; 3 = after a day of rework; 1 = rewrite.
- "review_effort": one sentence on what makes the book easy or hard to review.

Be strict and factual: an entry without a precise quote or ID is not allowed. When unsure, leave it out of "inventions" and "contradictions".

Planted questions:
{Q}

Finish with one line: "done".

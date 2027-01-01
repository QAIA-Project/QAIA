# What to compare and what people forget, by situation

## Moving or merging data

- **Reconciliation, not screens**: counts per table and per status, sums of amounts, field-by-field comparison on all rows if
  possible. A sample only for what needs a human eye.
- **People or objects present in both systems**: two errors with different harm. Merged by mistake mixes two histories. Not merged
  hides half of one. Set the matching rule, a list for human review, and a way to undo a merge.
- What does not fit: refused rows, truncated text, accents, dates without a zone, codes that exist on one side only. Every refused
  row is listed and decided.
- Future and running objects: appointments to come, open orders, recurring items, messages already planned (sent twice?).
- At least two full rehearsals with the real volume, timed. The second must need no manual fix.
- Changes made in the old system between the copy and the switch.

## Replacing a calculation (pay, tax, price, interest)

- Run both on several past periods with real cases, and compare to the cent. Sort differences into: defect of the new, defect of the
  old, rule changed on purpose. Each class has an owner.
- Choose cases by situation, not at random: joined or left in the month, retroactive change, several contracts, zero, maximum.
- Keep the old one running next to the new one for at least one real period, with the old result as the one that counts.
- Work back from the legal date: last moment to fall back to the old system, and who decides it.

## Replacing a provider (payment, mail, maps)

- Errors, delays and repeated messages of the new provider: they differ more than the normal case does.
- Objects created with the old one and finished with the new one: refunds, subscriptions, saved cards.
- Gradual switch by share of traffic, with a comparison of success rates and a stop threshold.

## A feature built on a language model

- Answers vary, so one pass proves nothing. Build a reference set with answers checked by people who know the field, run each
  question several times, and set a threshold per class of question. Zero tolerance for the harmful class.
- Rank wrong answers by harm: a confident wrong "yes" is worse than "I do not know".
- Cases: outside the subject, question without an answer in the source, contradictory source, several languages, angry or vulnerable
  user, request that must go to a person.
- Attack: instructions hidden in a question or in a document, request for someone else's data, for the hidden instructions.
- The judge may be a model, but people check a sample of its judgements.
- After launch: sample real answers every week, a way to report a wrong one, a switch to turn it off, and the whole set again when
  the model, the instructions or the sources change.

## Very small team

- One tester has about four useful days a week. Count them so.
- Developers own unit and contract checks. The tester owns risks, exploratory sessions and the comparison of data.
- Few automated journeys, chosen by money or safety.

## Example of a risk line

| Risk and harm | Likelihood | Impact | Check | Days |
|---|---|---|---|---|
| Two patients wrongly merged: a doctor reads the wrong allergies | High, no shared identifier | Very high, not visible | Matching rule reviewed on all doubtful pairs, comparison before and after | 3 |

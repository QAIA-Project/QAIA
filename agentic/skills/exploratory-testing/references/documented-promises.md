# Does the product do what its documentation says?

Use this page when something runs and has a README, a help page, an API reference or a list of criteria. Here a defect is a **broken promise**, with the sentence that made it. An unpleasant surprise
with no sentence against it is a question.

## Before you touch anything

Only a system that the user hosts or owns, or whose owner gives a written permission: quote it in the report. A public demonstration site is somebody's system. Small inputs, no load, nothing that destroys data that others use.

## Steps

1. **List the promises that can be checked**: a code, a format, a limit, something that always holds. "Fast" is not one. Copy each sentence with its place and the date: pages change.
2. **Attack each promise** with what would break it: limits, other types, empty, very long, other alphabets, missing parts.
3. **Then two promises together**, when they touch the same object: two filters on one field, two options of one command, two operations in a row. Documentation lists functions side by side and
   rarely shows them combined. That is where "more than" and "less than", each right alone, returned everything. Pairs are enough.
4. **Compare with the sentence, not with a crash.** A 500 where a 400 is promised, a field that disappears, an option accepted and ignored are defects. An option that is accepted and does nothing is one
   of the worst: nobody sees it.
5. **Do it again** with the shortest request that still shows it.
6. **Keep a trace**: each confirmed defect becomes one case to replay, with the sentence it breaks. Do not repair the product.

## Report

| Promise, with its place | Tried | Seen | Kept? |
|---|---|---|---|

- The promises that were kept are in the table too, and the pairs have their own lines.
- **An attempt that did not go as planned is written as such**: an empty variable, a wrong address. It often gives an answer that looks normal, and the limit would be called tested when it was not.
- What you did not try.

Read the documentation and not the code when you look for this kind of defect. Someone who reads the code learns the wrong name of an option along with it. Read the code afterwards, to find the cause.

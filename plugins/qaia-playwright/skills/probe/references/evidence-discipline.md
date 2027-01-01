# The evidence discipline of a defect report

The rule: **every statement in the report must be readable in the attached evidence.**

It looks obvious. It is not, because a defect report is exactly the format where completing an
observation with a deduction is most tempting — and where the deduction reads like an observation.

## The four slips, from the most frequent to the most costly

**1. The deduced cause presented as observed.**

> ❌ "The server does not validate the parameter."
> ✅ "The request `DELETE /posts/1?_dependent=comments` returns `200` and both comments are still
> present in `GET /comments`. Cause: not established."

The first sentence may be true. Nothing in the trace says so. And if it is false, whoever fixes the
defect looks in the wrong place — with the confidence an assertive report gives them.

**2. Generalising from one case.**

> ❌ "Cascade deletion is broken."
> ✅ "`_dependent=comments` on `/posts/1` does not delete the comments. Not checked on other
> resources."

One observed case is one case. The `Scope` line of the report exists to say how far you looked, and
therefore also where you did not look.

**3. Severity without a readable consequence.**

A severity is a statement about consequences. "Critical" requires that the lost data, or the
authorisation boundary that was crossed, can be read in the evidence. Otherwise it is an opinion
with a strong word.

**4. The suggested fix.**

Suggesting a fix is asserting a cause. If the cause was not observed, there is no fix to suggest —
and a fix proposed by a machine that has not read the code is an invitation to break something else.

## What the rule does not forbid

It forbids **guessing**, not **looking**. Opening the code, reading the faulty line and quoting it
is observing: the report may then name the cause, and it must quote the line.

That is exactly what separates human ticket #1551 from the QAIA report on the same defect
(`verified-against-1551.md`): the human opened `src/app.ts`, so they were entitled to name the
cause, and they named it correctly. The QAIA campaign forbade itself to read the code, for protocol
reasons, so it wrote "not established". Both respect the rule.

## The test to apply before sending

For each sentence of the report: **which attached file contains it?** If none, there are two ways
out, and only two — delete the sentence, or go and get the evidence.

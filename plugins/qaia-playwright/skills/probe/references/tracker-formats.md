# Writing the defect in the tracker's format

The content does not change from one tracker to another. Only the container does. What follows says
where each field of the report goes, and what must not be lost on the way.

## The report, in its neutral form

```
Title      one line: which promise is not kept, where
Severity   + one sentence of argument
Version    the exact identifier of the SUT (commit, tag, build)
Scenario   @QAIA-xxx, and the .feature it lives in
Promise    verbatim quote of the requirement + its position
Steps      minimal reproduction, numbered, in the words of a user or a client
Expected   derived from the promise
Observed   read from the run, quoted from the evidence
Evidence   named files, each referenced above
Cause      "not established" unless observed. If observed: say what was observed.
Scope      what was checked besides, and found intact
```

## GitHub Issues

Title → title. The body takes everything else in Markdown, in the order above. Evidence is attached
by drag and drop; **reference each item by name in the text**, otherwise nobody makes the link
between the screenshot at the bottom and the statement at the top.

Severity and scope have no dedicated field: put them at the top of the body, not in labels — a label
changes without leaving a trace, an argued sentence does not.

The `@QAIA-xxx` scenario goes in the body **and** in the title if the project accepts prefixes: that
is what lets someone find the defect again from the test book months later.

## Jira

| Report field | Jira field |
|---|---|
| Title | Summary |
| Severity + argument | the `Severity` field if it exists, otherwise at the top of Description |
| Version | `Affects Version/s` — the field exists, use it |
| Steps | `Steps to Reproduce` if the Bug type has it, otherwise Description |
| Expected / Observed | dedicated fields if they exist, otherwise Description |
| `@QAIA-xxx` scenario | a label, **and** in plain text in the Description |
| Evidence | attachments |

Classic trap: Jira readily confuses `Priority` and `Severity`. Do not fill one in place of the
other. Severity is a consequence, priority is a scheduling decision — and the project manager
decides the second, not the tester.

## Azure DevOps

Type `Bug`. `Repro Steps` takes steps, expected and observed. `System Info` takes the version of the
SUT. Severity has its own field. The scenario goes in Tags.

## What must never be lost in translation

Three elements systematically disappear when a report is adapted to a form:

1. **The verbatim quote of the promise.** Without it, the discussion becomes "it is a bug" / "it is
   the expected behaviour", and gets lost.
2. **The `Cause: not established` line.** Many forms have no field for it, and the absence of a
   cause then reads like an oversight rather than a position taken.
3. **The `Scope` line.** It tells whoever fixes the defect what was *not* checked.

When the form has no field for them, these three elements go at the top of the description. Never at
the end: nobody reads the end of a defect report.

# The report in a tracker, and sentences that say too much

## Before you send: which evidence contains this sentence?

Take the sentences one by one. No evidence: delete it, or go and get it.

| Written | What the evidence allows |
|---|---|
| "The server does not validate the parameter" | "The request answers 200 and both comments are still there. Cause: not established" |
| "Cascade deletion is broken" | "It does not delete the comments of post 1. Not checked elsewhere" |
| "Critical" | Critical because lost data, or data of someone else, can be **seen** in the evidence |
| "Add a check in the controller" | Nothing. A repair supposes a cause |

Looking is allowed: open the code, quote the line, and then name the cause. Guessing is not. A report with the exact line is repaired sooner, a report with steps to replay stays useful after the repair. Give both when you can.

A success that does nothing (200, and no effect) is at least major: nobody further on can notice it.

No rule against what you saw: it is a question for the product owner, not a defect. A test that gives two results on the same code is a problem of the test until shown otherwise.

Run the failing test alone. If it only fails with the others, that is the defect to describe: an order or a shared state.

## Where each part goes

| Part | GitHub, GitLab | Jira | Azure DevOps |
|---|---|---|---|
| Title | Title | Summary | Title |
| Steps, expected, observed | Body | Description, or the fields of the project | `Repro Steps` |
| Version | Body, first lines | `Affects versions` and `Environment` | `System Info` |
| Severity and its reason | Body, first lines. A label loses the reason | Field if there is one, otherwise Description | `Severity` |
| Test case | Body | Label and Description | Tag, or a link to the test case |
| Evidence | Attached, and **named in the text** | The same | The same |

Fields differ between projects: look at a recent ticket, or ask. Severity is the harm. Priority is the calendar, and it belongs to those who plan: leave it empty and say so.

Three things get lost in forms. Put them at the top of the description:

1. the exact sentence of the rule that is broken;
2. "Cause: not established", otherwise it looks forgotten;
3. what you checked around it and found sound, and what you did not check.

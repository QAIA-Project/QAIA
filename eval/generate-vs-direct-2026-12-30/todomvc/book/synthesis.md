---
stepsCompleted: []
lastStep: 05-testbook
lastSaved: 2026-12-30
status: unconfirmed
---
# Synthesis — US-TODO, TodoMVC functionality

Date: 2026-12-30. No human took part in this run: every gate is simulated and waits for validation.

| Measure | Value |
|---|---|
| Scenarios | 45, which run as 56 cases (7 outlines) |
| Cases by priority | P1 24, P2 26, P3 5, plus 1 journey |
| Level | 56 e2e, 0 api |
| Acceptance criteria with a scenario | 15 of 16. **AC2 (focus on load) has none**: its only condition is P3 |
| Conditions with a scenario | 46 of 63; 17 P3 conditions deferred |
| Refusals covered (the gate) | 2 of 2 |
| Negative ratio (a signal, not a gate) | 2 of 55 cases, 4% |
| Low-confidence scenarios | 11 |
| Questions without a human answer | 11, all with a default applied |
| Knowledge base | absent; vocabulary was unified within the book only |

**Why the negative ratio is low.** The source describes one refusal only: a blank title creates no todo (AC3). An empty edit deletes the todo and Escape cancels a change; both are normal outcomes, not refusals.

## Review order

1. The 11 `@low-confidence` scenarios: 008 (Q9, P1), 013 (Q2, P1), 020 (Q1, P1), 003 (Q4, P2), 017 (Q3, P2), 038 (Q6, P2), 006 (Q7, P3), 007 (Q8, P3), 009 (Q5, P3), 035 (Q11, P3), 041 (Q10, P3).
2. Other P1 scenarios: 004, 011, 016, 018, 024, 026, 027, 029, 032, 033, 034, 036, 039, 042, 043, 045.
3. Other P2 scenarios: 001, 002, 005, 010, 012, 014, 015, 019, 021, 022, 023, 025, 028, 030, 031, 037, 040, 044.
4. Other P3 scenarios: none.

## Questions for the product owner

Each default below is a guess that a scenario now asserts. Changing an answer changes that scenario.

| ID | Question | Default applied | Status | Scenario |
|---|---|---|---|---|
| Q1 | What does clicking the remove button do? The source only says that hovering shows it. | The todo is removed from the list at once, with no confirmation. | `[assumption]` | 020 |
| Q2 | When a filter is on, does "Mark all as complete" also change the todos the filter hides? | Yes: "all the todos" means the whole list. | `[assumption]` | 013 |
| Q3 | All todos are completed and a new one is added. Does "Mark all as complete" become unchecked? | Yes, it becomes unchecked. | `[assumption]` | 017 |
| Q4 | Todos exist but the current filter shows none. Do `#main` and `#footer` stay visible? | They stay visible: "no todos" means an empty list, not an empty view. | `[assumption]` | 003 |
| Q5 | A todo is added while the filter is `#/completed`. Is it shown? | It is created but not shown until the filter changes. | `[assumption]` | 009 |
| Q6 | The page is reloaded in the middle of an edit. Is the unsaved text kept? | No: the todo comes back with its previous title. | `[assumption]` | 038 |
| Q7 | Enter is pressed on an input holding only spaces. Is the input cleared? | No, the input keeps its content. | `[assumption]` | 006 |
| Q8 | Can two todos have the same title? | Yes, both are kept as separate todos. | `[assumption]` | 007 |
| Q9 | How is a title containing HTML markup displayed? | As plain text, exactly as typed. | `[assumption]` | 008 |
| Q10 | What is shown for an unknown route such as `#/unknown`? | All the todos, as for `#/`. | `[assumption]` | 041 |
| Q11 | The keys `id`, `title`, `completed` are asked for "if possible". Is a product that uses other keys at fault? | Yes, the three keys are expected. | `[assumption]` | 035 |

Left for a second round of questions, with no scenario: two tabs open on the same list; corrupted, full or refused storage; a maximum title length; reaching the remove button without a mouse.

## Waiting for a human decision

| ID | What was passed without a human | Recorded in |
|---|---|---|
| S1 | The captured document is the right one, in the right version | `00-source.md` |
| S2 | The extraction is faithful, including the numbering AC1 to AC16 and the reconstructed story | `01-extraction.md` |
| S3 | The defaults applied to Q1 to Q11 | `02-understanding.md` |
| S4 | The choice of techniques and conditions | `03-design.md` |
| S5 | The impact and probability scores | `04-priorities.md` |
| S6 | The scope: P1 and P2, plus the P3 conditions that carry an assumption; 17 P3 conditions deferred | `journey.md` |
| S7 | The review of the synthesis | `journey.md` |

## Deferred P3 conditions

The default scope is P1 and P2. P3 is written on request. The P3 conditions that rest on an assumption were written anyway, so that every assumption has a scenario.

| Condition | Behaviour |
|---|---|
| AC1-C1 | No todo stored: `#main` and `#footer` hidden |
| AC2-C1 | Page loaded: the new-todo input has the focus |
| AC3-C2 | Enter with a title: input cleared |
| AC3-C3 | Title with spaces around it: trimmed |
| AC3-C10 | Enter pressed twice in a row: one todo only |
| AC5-C3 | Some todos checked, not all: checkbox unchecked |
| AC7-C2 | Double-click: the item's checkbox and remove button are hidden |
| AC8-C1 | Pointer on the todo: remove button shown |
| AC8-C2 | Pointer elsewhere: remove button not shown |
| AC9-C3 | Enter, blur: title trimmed |
| AC11-C2 | The number is in a `<strong>` tag |
| AC12-C2 | No completed todo: button hidden |
| AC12-C3 | A completed todo: button shown |
| AC13-C2 | Storage name starts with `todos-` |
| AC13-C6 | Reload during an edit: no todo in editing mode |
| AC14-C2 | Filter link followed: it alone has the `selected` class (3 routes) |
| AC14-C3 | Application opened with no route: all todos listed |

## Techniques

| Technique | AC | Scenarios | Why |
|---|---|---|---|
| equivalence partitioning | AC1, AC3, AC12, AC13, AC14, AC16 | 8 | Inputs and states fall into classes the page treats alike. |
| error guessing | AC1, AC3, AC14 | 6 | Cases the source leaves out, taken from the questions, plus the Back button. |
| decision table | AC3, AC4, AC5, AC9, AC11, AC12, AC15 | 14 | The result depends on several facts at once: filter, todo states, content of the field. |
| state transition | AC6, AC7, AC9, AC10, AC13 | 11 | A todo moves between active, completed and editing. |
| CRUD | AC8, AC13 | 4 | Create, change and delete must each work and survive a reload. |
| boundary values | AC11 | 1 | The wording of the counter changes around 1. |
| end-to-end journey | AC3, AC6, AC12, AC13 | 1 | One journey through the whole feature. |

No standard (card, date, email, HTTP…) applies to this US, so no case comes from an external oracle.

## Priorities

The one-line reason for each priority is in the Rationale column of [coverage-matrix.md](coverage-matrix.md). **All 63 scores need arbitration.** Start with the 19 P1 conditions: AC3-C1, AC3-C8, AC4-C2, AC4-C4, AC5-C4, AC6-C1, AC8-C3, AC9-C1, AC9-C4, AC10-C1, AC10-C3, AC12-C1, AC12-C4, AC13-C1, AC13-C4, AC14-C1, AC15-C1, AC15-C2, J-C1.

## Limits of this book

- `[out-of-slice]` Only the section Functionality was supplied. Other sections of the TodoMVC specification, the `/assets` folder and the value of `[framework]` were not seen.
- The `#!/` route form is allowed, not required, so it has no scenario. The `autofocus` attribute is only preferred, so only the focus itself is a condition.
- Layout on small screens is not described by the source and is not covered.
- The files were checked with a script written for this run. No Gherkin parser and no `gherkin-lint` was available, so neither has been run.

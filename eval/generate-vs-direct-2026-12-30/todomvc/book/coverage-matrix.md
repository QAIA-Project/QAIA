---
stepsCompleted: []
lastStep: 05-testbook
lastSaved: 2026-12-30
status: unconfirmed
---
# Coverage matrix — US-TODO

Priorities are proposed, not arbitrated. Scenario numbers are the last part of `QAIA-US-TODO-nnn`.

| AC | Condition | Behaviour | Scenario | Priority | Rationale | Confidence | Reuse notes |
|---|---|---|---|---|---|---|---|
| AC1 | AC1-C1 | No todo stored: `#main` and `#footer` hidden | none: deferred, P3, not requested | P3 | An empty frame is untidy but nothing is lost. | – | no duplicates found |
| AC1 | AC1-C2 | The last todo disappears: both become hidden | 002 | P2 | Cosmetic, but the page must react to a list that has just become empty. | high | no duplicates found |
| AC1 | AC1-C3 | First todo created: both become visible | 001 | P2 | Without the list on screen the application is unusable; the rule is simple. | high | no duplicates found |
| AC1 | AC1-C4 | Todos exist, the filter shows none: both stay visible | 003 | P2 | If the footer went away, the person could no longer change filter. | low, Q4 | no duplicates found |
| AC2 | AC2-C1 | Page loaded: the new-todo input has the focus | none: deferred, P3, not requested | P3 | One extra click if it fails. | – | no duplicates found |
| AC3 | AC3-C1 | Enter with a title: todo added at the end of the list | 004 | P1 | Core function: without it there is no list. | high | no duplicates found |
| AC3 | AC3-C2 | Enter with a title: input cleared | none: deferred, P3, not requested | P3 | The next todo would start with the text of the last one. | – | no duplicates found |
| AC3 | AC3-C3 | Title with spaces around it: trimmed | none: deferred, P3, not requested | P3 | Stray spaces are barely visible. | – | no duplicates found |
| AC3 | AC3-C4 `[req-neg]` | Empty input: no todo created | 005 | P2 | Blank todos clutter the list and distort the counter. | high | no duplicates found |
| AC3 | AC3-C5 `[req-neg]` | Spaces only: no todo created | 005 | P2 | Same harm as an empty todo, and easier to miss in code. | high | no duplicates found |
| AC3 | AC3-C6 | Spaces only: input keeps its content | 006 | P3 | Leftover spaces in the input only. | low, Q7 | no duplicates found |
| AC3 | AC3-C7 | Same title as an existing todo: both kept | 007 | P3 | A todo the person typed would be missing. | low, Q8 | no duplicates found |
| AC3 | AC3-C8 | Title with HTML markup: shown as plain text | 008 | P1 | Interpreted markup could run code in the page and corrupt what is shown. | low, Q9 | no duplicates found |
| AC3 | AC3-C9 | Todo created while the filter is `#/completed`: not shown | 009 | P3 | The todo exists, only its display is in question. | low, Q5 | no duplicates found |
| AC3 | AC3-C10 | Enter pressed twice in a row: one todo only | none: deferred, P3, not requested | P3 | A duplicate or blank todo to clean up. | – | no duplicates found |
| AC4 | AC4-C1 | Check, with all active: all completed | 010 | P2 | Main path of a bulk change. | high | no duplicates found |
| AC4 | AC4-C2 | Check, with a mix: all completed | 011 | P1 | A mix is where a "toggle each" mistake inverts the finished todos. | high | no duplicates found |
| AC4 | AC4-C3 | Uncheck, with all completed: all active | 012 | P2 | Way back from a bulk change. | high | no duplicates found |
| AC4 | AC4-C4 | Check, with a filter on: hidden todos change too | 013 | P1 | A bulk change on todos the person cannot see. | low, Q2 | no duplicates found |
| AC5 | AC5-C1 | Last active todo checked: checkbox checked | 014 | P2 | The checkbox would lie about the list, and the next click would do the opposite. | high | no duplicates found |
| AC5 | AC5-C2 | One of several completed todos unchecked: checkbox unchecked | 015 | P2 | Same harm, in the other direction. | high | no duplicates found |
| AC5 | AC5-C3 | Some todos checked, not all: checkbox unchecked | none: deferred, P3, not requested | P3 | Same harm, simple rule. | – | no duplicates found |
| AC5 | AC5-C4 | Clear completed clicked with all completed: checkbox unchecked | 016 | P1 | The source warns about this case explicitly, a sign that it is often missed. | high | no duplicates found |
| AC5 | AC5-C5 | Active todo added to an all-completed list: checkbox unchecked | 017 | P2 | A stale checkbox would make the next click do the opposite. | low, Q3 | no duplicates found |
| AC6 | AC6-C1 | Active to completed: `completed` class present | 018 | P1 | Core function: completing a todo. | high | no duplicates found |
| AC6 | AC6-C2 | Completed to active: `completed` class absent | 019 | P2 | A todo ticked by mistake could not be recovered. | high | no duplicates found |
| AC7 | AC7-C1 | Double-click: `editing` class present | 021 | P2 | Without it no todo can be edited; simple trigger. | high | no duplicates found |
| AC7 | AC7-C2 | Double-click: the item's checkbox and remove button are hidden | none: deferred, P3, not requested | P3 | Overlapping controls, no loss. | – | no duplicates found |
| AC7 | AC7-C3 | Double-click: edit input holds the title | 022 | P2 | An empty field would push the person to retype, or to destroy the todo. | high | no duplicates found |
| AC7 | AC7-C4 | Double-click: edit input has the focus | 023 | P2 | Without focus, blur and keys do not work as promised. | high | no duplicates found |
| AC8 | AC8-C1 | Pointer on the todo: remove button shown | none: deferred, P3, not requested | P3 | The only direct way to delete one todo. | – | no duplicates found |
| AC8 | AC8-C2 | Pointer elsewhere: remove button not shown | none: deferred, P3, not requested | P3 | Visual noise only. | – | no duplicates found |
| AC8 | AC8-C3 | Remove button clicked: todo removed | 020 | P1 | Deletes data; the effect is not stated by the source. | low, Q1 | no duplicates found |
| AC9 | AC9-C1 | Enter, blur: new title saved | 024 | P1 | An edit that is not saved is lost work, and two events must save it. | high | no duplicates found |
| AC9 | AC9-C2 | Enter, blur: `editing` class removed | 025 | P2 | The todo would stay stuck in editing mode. | high | no duplicates found |
| AC9 | AC9-C3 | Enter, blur: title trimmed | none: deferred, P3, not requested | P3 | Stray spaces are barely visible. | – | no duplicates found |
| AC9 | AC9-C4 | Enter, blur with an empty field or only spaces: todo destroyed | 026 | P1 | Destroys a todo: must happen when promised, by either event. | high | no duplicates found |
| AC10 | AC10-C1 | Escape after a change: previous title kept | 027 | P1 | Leaving the field also fires blur, which saves: a cancelled change could be kept. | high | no duplicates found |
| AC10 | AC10-C2 | Escape: `editing` class removed | 028 | P2 | The todo would stay stuck in editing mode. | high | no duplicates found |
| AC10 | AC10-C3 | Escape after emptying the field: todo kept | 029 | P1 | The same blur could destroy a todo the person chose to keep. | high | no duplicates found |
| AC11 | AC11-C1 | 0, 1, 2 active todos: `0 items left`, `1 item left`, `2 items left` | 030 | P2 | A wrong count misleads the person, and the wording changes at three close values. | high | no duplicates found |
| AC11 | AC11-C2 | The number is in a `<strong>` tag | none: deferred, P3, not requested | P3 | Presentation only. | – | no duplicates found |
| AC11 | AC11-C3 | The count ignores the filter | 031 | P2 | A wrong number of remaining todos misleads the person. | high | no duplicates found |
| AC12 | AC12-C1 | Clicked: completed removed, active kept | 032 | P1 | Deletes data in bulk: must not touch active todos. | high | no duplicates found |
| AC12 | AC12-C2 | No completed todo: button hidden | none: deferred, P3, not requested | P3 | A button with no effect. | – | no duplicates found |
| AC12 | AC12-C3 | A completed todo: button shown | none: deferred, P3, not requested | P3 | Finished todos could not be cleared. | – | no duplicates found |
| AC12 | AC12-C4 | Clicked with the filter `#/active` on: hidden completed todos removed | 033 | P1 | A bulk delete of todos that are not on screen. | high | no duplicates found |
| AC13 | AC13-C1 | Reload: titles, order and completed states are back | 034 | P1 | The whole list would be lost. | high | no duplicates found |
| AC13 | AC13-C2 | Storage name starts with `todos-` | none: deferred, P3, not requested | P3 | Another name could mix the data of two applications on one origin. | – | no duplicates found |
| AC13 | AC13-C3 | Stored item has `id`, `title`, `completed` | 035 | P3 | Affects only what else reads the storage. | low, Q11 | no duplicates found |
| AC13 | AC13-C4 | Reload after an edit: new title is back | 036 | P1 | Lost work after a reload. | high | no duplicates found |
| AC13 | AC13-C5 | Reload after Clear completed: removed todos stay removed | 037 | P2 | Deleted todos would come back. | high | no duplicates found |
| AC13 | AC13-C6 | Reload during an edit: no todo in editing mode | none: deferred, P3, not requested | P3 | A leftover editing field, no loss. | – | no duplicates found |
| AC13 | AC13-C7 | Reload during an edit: previous title | 038 | P2 | Text the person did not confirm could replace the title. | low, Q6 | no duplicates found |
| AC14 | AC14-C1 | Filter link followed: the matching todos are listed (3 routes) | 039 | P1 | A wrong filter hides todos that need doing. | high | no duplicates found |
| AC14 | AC14-C2 | Filter link followed: it alone has the `selected` class (3 routes) | none: deferred, P3, not requested | P3 | The person could misread which filter is on. | – | no duplicates found |
| AC14 | AC14-C3 | Application opened with no route: all todos listed | none: deferred, P3, not requested | P3 | The first screen would be empty or partial. | – | no duplicates found |
| AC14 | AC14-C4 | Browser Back after a filter change: previous filter applied | 040 | P2 | Browser history is often left out when routing is written by hand. | high | no duplicates found |
| AC14 | AC14-C5 | Unknown route: all todos listed | 041 | P3 | Reached only with a mistyped address. | low, Q10 | no duplicates found |
| AC15 | AC15-C1 | Filter `#/active`, item checked: hidden | 042 | P1 | View and data must follow each other at once; often missed. | high | no duplicates found |
| AC15 | AC15-C2 | Filter `#/completed`, item unchecked: hidden | 043 | P1 | Same, for the other filter. | high | no duplicates found |
| AC16 | AC16-C1 | Reload with `#/active` or `#/completed`: same filter applied | 044 | P2 | The person would silently be looking at another list. | high | no duplicates found |
| all | J-C1 | Journey: add, complete, clear, reload | 045 | P1 | The main use of the application, end to end. | high | no duplicates found |

Duplicate scan: `.qaia/testbooks/` held no `.feature` file before this run and no other test directory was designated.

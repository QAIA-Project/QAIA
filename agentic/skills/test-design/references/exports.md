# Cases for Xray, TestRail or a spreadsheet

Only when the user asks. The files with the cases stay the source: correct there, then export again. Write a file, never call the tool with an account or a key. The user imports it.

These two mappings come from the public documentation of the tools, read in July 2026. **They were never tried on a real instance: say so.** Ask for the template exported from the user's own instance
and compare the headings before the import.

Common rules: one row per scenario, and one row per example of an outline (`-e1`, `-e2` after the identifier), with each
`<name>` replaced by the value of that example. Steps of a `Background` are copied in front of each scenario, otherwise a row read alone
has no starting state. Comments are not steps: move them to a description or a reference. Quote the fields that contain a comma, a quote or a line break, then read the file again and count the rows.

## Xray for Jira (CSV)

| Column | Content |
|---|---|
| `Issue Type` | `Test` |
| `Test Type` | `Automated[Cucumber]`. Some versions use `Cucumber`: check |
| `Cucumber Test Type` | `Scenario`, also for a row that comes from an outline: its values are already in the steps |
| `Summary` | Title, with `- Examples N` for a row of an outline |
| `Cucumber Scenario` | The steps only, `Background` included |
| `Labels` | Identifier without `@`, priority, technique. Jira may want one column per label |
| `Priority` | For example P1 `Highest`, P2 `Medium`, P3 `Low`: a proposal, each project has its own list |
| `Description` | The rule behind the case, and the open question if there is one |

## TestRail (CSV, template "Test Case (Text)")

| Column | Content |
|---|---|
| `Title` | Title, with `- Examples N` for a row of an outline |
| `Section` | Name of the feature |
| `Type`, `Priority` | Lists that differ in each project: matched by hand in the import screen |
| `Preconditions` | `Background`, then everything before the first `When` |
| `Steps` | From the first `When` to the first `Then`. Empty when the scenario has no action: say it |
| `Expected Result` | From the first `Then` |
| `References` | Identifier, and the rule behind the case |

TestRail also has a template for Given, When, Then. It may fit better: ask which one the project uses.

## Spreadsheet, or a reader who does not know Gherkin

One sheet for the cases, one for rules against cases, one for questions and assumptions. For a text version, copy the steps word for word under "Before", "Action" and "Expected": rewording a step
creates a second version of the truth.

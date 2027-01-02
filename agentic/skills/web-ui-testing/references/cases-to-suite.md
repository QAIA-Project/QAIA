# From a set of cases to a suite

Use this page to automate many cases at once, such as a Gherkin book, or to set up the structure of a suite. For one test, `SKILL.md` and the recipes are enough.

## Before the first line: can it be tested?

- **Seen**: can the test read the result? A value on the page, an answer, a status. Otherwise the assertion guesses.
- **Prepared**: can the test create its starting state by the API or a seed? Otherwise it must go through five screens.
- **Finished**: is there a sign that long work has ended?
- **Found**: do the elements have a role and a name, or a test id?

Report each gap with the cases it blocks, and what to add to the product. A selector by position or a chain of screens hides the gap and breaks later.

Without cases, do not invent identifiers as if they came from a book. Say that they are missing, and propose to write them first with the requirement.

## Structure, when the project has none

- One page object per screen, given to the tests as a fixture. It finds and acts, it does not assert: the assertion stays in the test, where its reader needs it.
- The identifier of the case in the title, so that requirement, case, test and result stay one chain.
- The level written in the case decides: an API case uses the request client, without a browser and without a page object. When the level and the steps disagree, say so, do not choose in silence.
- `retries: 0` while you build. A retry hides what you want to see.
- Shared data that cannot be separated: one worker, and say why.

## Which browsers

An engine matters for layout, native fields (date, number, file), focus and keyboard, storage and cookies, media, gestures. It changes nothing in an API call, a calculation or a message. Run the first
group on a second engine, WebKit first because it differs the most, and leave the others on one. Every project you add must be able to find something that the others cannot. A date field that looks
different is not a defect: check the value that the application receives.

## Read each test again against its case

These faults came from real generated suites. Each assertion looked right when read alone.

| Fault | How to see it |
|---|---|
| **The opposite of the case.** The case says that the field is enabled, the test expects it disabled, because that is what the application does. Green means that the defect is present | Put the `Then` and the assertion side by side. Same direction? |
| **The doubt is lost.** The case rests on an open question, the test does not say so. The day it turns red, someone "corrects" the expected value | The question is in the title or a comment: "a failure here is an answer, not a regression" |
| **Only what it is not.** `not.toBe(200)`, "the message is not empty" | Assert the refusal itself, its reason, and that nothing changed |
| **A figure from nowhere.** A code, a text or an amount that is in no source | Each value comes from the case, from the requirement, or from something you saw. Otherwise a comment says that you chose it |
| **A `Then` with two parts, one tested** | Count the parts |
| **The set-up wins.** `addInitScript` runs at each navigation. It filled the basket again after the application had emptied it: one test red for nothing, two green for nothing | For each "removed", "empty" or "back to zero": does something in the set-up put it back? |
| **The report says more than the code.** A file that does not exist, a project that ran nothing | Open what you cite |

A `Then` without a value that can be checked: do not invent one. Leave a comment with its text, and report the case as blocked.

Then break one thing: change an expected value and see the test turn red. A refusal means something only if the same call **succeeds** when it is allowed.

## In the pipeline

Give the suite what it needs to run without you: install, run, report kept, address and secrets from variables. In a container, the version of the image must be the version of Playwright in the lock
file, or no browser starts. Tests put aside as unstable run in a separate step that does not block, with their own report: visible, not forgotten.

## Report

Rule, case, test, result. Then the blocked cases with their reason, the gaps of the product, and how many of the most important cases really run, out of how many. A test that could not run is blocked, not passed.

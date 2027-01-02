# Checking the evidence

## Table to fill

| Question | Evidence | For this build? | Gap |
|---|---|---|---|
| Does the new part work? | | | |
| Does the rest still work? | | | |
| Does the reported defect have a test, red before and green after? | | | |
| Do data and migrations pass on a real volume? | | | |
| Does the way back work after the migration? | | | |
| Will we see a problem within minutes? | | | |
| Who acts, until when? | | | |

## Changes since the tests

Take them one by one: text, code, dependency, configuration, revert. A revert returns to a known state only if nothing else depended on it. A new driver,
library or runtime touches everything that uses it, however short the diff.

## Migrations and the way back

- Adding is reversible. Removing, renaming or changing type is not, when the previous version reads the old form.
- Repair: release in two steps. First stop using the column, later remove it.
- Data written by the new version: can the old one read it?
- No way back: then a repair forward must be ready, and the release goes by steps.

## Gradual release

Share of users, duration of each step, the figures watched, the value that stops it, who stops it. It reduces the number of victims, not the seriousness: do not use it for lost data
or double charges.

## When someone pushes

State the risk in their words: "If we ship tonight, customers whose bank is slow pay twice, and nobody is here on Saturday to see it." Then offer the
quickest safe way: smaller content, flag off, Tuesday morning, a build with only the repair. The person decides, and the accepted risk is
written with their name.

## Accepting a known problem

Only a person can do it, and never you. Write who, why and when, next to the finding. The finding stays, and your recommendation too: acceptance does not repair anything. Before you ask, separate two kinds:
a question that nobody answered (five minutes of someone's time, not a risk to accept), and a refusal that nobody tested (a real risk).

Add up again every total that decides, from its parts.

## Signs of weak evidence

- Expected values changed in the same commit as the code, without a changed requirement.
- Tests added to quarantine just before the release.
- The load test of another version.
- Totals without the list.
- A report by the team that wrote the code, with no link to the results.

## When all is well

Say go in one line, cite the build, name the accepted small defects, and the one or two things to watch. Half a page is enough.

# Step 4 — techniques and conditions

Prerequisite: `02-understanding.md`. Black-box only: conditions come from the requirement, never
from the application's code. White-box and exploratory testing are deliberate exclusions; say so if
asked. Origin of each rule, only to challenge one: `references/decision-trail.md`.

## Palette

| Technique | Fits when the criterion involves | Tag |
|---|---|---|
| Equivalence partitioning | classes treated the same way | `@ep` |
| Boundary value analysis | a threshold, limit, size or date — use the exact wording | `@boundary` |
| Domain testing | several *related* variables, each with its bounds, combined | `@domain-analysis` |
| Combinatorial (pairwise) | many independent parameters | `@pairwise` |
| State transition | a lifecycle — **build the state × event table first** | `@state-transition` |
| CRUD | a full entity lifecycle and its inverses | `@crud` |
| Decision table | combinations of conditions | `@decision-table` |
| Metamorphic | an exact result that cannot be stated, but a relation that can | `@metamorphic` |
| Error guessing | errors, empty states, concurrency — anchored on step 3's questions | `@error-guessing` |
| AI feature under test | an AI feature *of the target application* | `@ai-feature` |
| Scenario-based | one end-to-end journey per story at most | `@smoke` |

How to apply the ones often misapplied: `references/technique-notes.md`, only when you use one of
domain, state transition, metamorphic or AI.

## Steps

1. **Map each criterion to its techniques**, one sentence of justification each.
2. **Derive the conditions**, numbered `AC2-C3`: representative values, bounds ±1, table columns,
   valid and invalid transitions. For each, record:
   - its **origin**: `[source]` when a clause of `01-extraction.md` states it, `[added]` when you
     derived it. **Every clause has at least one `[source]` condition**, including the plain ones:
     a focus, a label, a cleared field, a hidden button;
   - its **level**, `[level: e2e]` or `[level: api]`: the interface through which the promise can be
     observed ([ADR 0008](https://github.com/QAIA-Project/QAIA/blob/main/docs/adr/0008-test-level-is-a-design-property.md)).
     A condition needing both is two conditions;
   - `[req-neg]` when the rule refuses, errors or denies. This is the checklist of the coverage
     gate, and it is discharged at the condition's own level.
3. **Expand** with `references/coverage-expansion.md`, and with `references/knowledge-conditions.md`
   when `knowledge/` exists. If the story touches a published standard, run step 5.
4. ⚠ VALIDATION: the map and its justifications.
5. **Checkpoint** `03-design.md`: the map, one table of conditions, the `BR-KB-nnn` applied, and one
   line per expansion pattern: what it gave, or why it does not apply.

## Guardrails

- **Descriptive prose in a specification is a hint, not a contract.** A rule written only in a
  `description`, or a `default:`, becomes an open question, not an asserted result.
- A condition resting on an `[open]` or `[assumption]` item carries that flag.

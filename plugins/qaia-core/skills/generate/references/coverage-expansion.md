# Expansion patterns — what a mature tester adds by reflex

Apply each pattern whose trigger matches. Every condition from here is `[added]`, cites its
technique, and carries `[assumption]` when it goes beyond the source.

| Pattern | Trigger | Derive |
|---|---|---|
| Lists | any set of items; **every** list, not just the main one | sort, filter, empty state, page bounds, persistence of sort and filter |
| Lifecycle | any entity | read, update, delete, inverse transitions, abandon midway, forbidden transitions |
| Children | "a group of X" | what X itself holds and would roll up here; if the source is silent, a gap to raise |
| Variation axes | flags, visibility, ownership, role | each combination that changes the behaviour |
| **Authorization** — the most common miss | any action | unauthenticated, wrong role, another user's resource, uniqueness violation, rule bypassed by a direct request |
| Protocol | an API | wrong method, replay, content type, empty or oversized body, unknown fields, collection-root mutation, paging contract, quota |
| Rendering | a visible UI whose layout matters to the criterion | width at the breakpoint ±1, collapsed navigation, target size (WCAG 2.5.8), hidden element, orientation. Name the width you assumed. "Mobile" means browser emulation |
| Account recovery | a sign-in or password feature | request, token, invalid value, unknown account |
| Interaction | any transaction in a session | double submit, back or refresh midway, two actors on one record, markup or right-to-left text shown as data, a dependency removed meanwhile |

## Unknown mechanism, unknown permission

- *How* it happens is unspecified → `[assumption]`. Never assert one mechanism with confidence.
- *Whether* it is allowed is unspecified → `[open]`. "Undeclared means forbidden" is a business
  answer; it is only a safe default for destructive or dangerous actions.

## The ceiling

Generating a condition is recall; asserting an outcome the source never states is fabrication.
Two families cannot be inferred from a thin story — behaviour driven by configuration, and rich
interactions the source never mentions. Raise them as gaps, do not write them.

"Shown as data" is not a refusal: such a condition is not `[req-neg]`
(`references/negative-ratio.md`).

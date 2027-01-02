# QAIA agentic

22 QA skills and 8 agents for Claude Code. **Text only**: no scorer, no script, no gate in code.
Two runs can give different answers.

Status: **experimental**. What is measured, and what is not, is in the
[audit of 1 January 2027](../eval/skills-audit-2027-01-01/REPORT.md).

## Skills

| Area | Skills |
|---|---|
| Design | `requirements-review`, `test-strategy`, `test-design`, `test-review`, `test-data`, `exploratory-testing` |
| API | `api-testing`, `contract-testing` |
| Interface | `web-ui-testing`, `visual-regression`, `accessibility-testing` |
| Mobile | `mobile-web-testing`, `native-mobile-testing` |
| Non-functional | `performance-testing`, `security-testing` |
| Delivery | `ci-quality-gate`, `failure-analysis`, `flaky-test-triage`, `regression-selection`, `defect-reporting` |
| Release | `release-readiness`, `test-reporting` |

**All skills and agents are on trial.** Eight skills did at least 0.10 better than Claude alone on three hard cases:
`api-testing`, `performance-testing`, `security-testing`, `test-data`, `test-reporting`, `test-strategy`, `visual-regression`,
`web-ui-testing`. They are not called "proven" yet: the same author wrote the cases and then the skills, and no case of theirs
comes from a real project.

Each skill is a `SKILL.md` with the method, and one or more pages in `references/` that Claude opens when it needs the depth.
Ten pages were added on 2 January 2027 from the older plugins. **Their effect has not been measured.**

## Agents

`qa-lead` answers alone, or shares the work between `qa-design`, `qa-api`, `qa-web`, `qa-mobile`, `qa-nonfunctional`,
`qa-ci` and `qa-release`. `qa-release` judges and has no right to edit.

## Use it in Claude Code

```
/plugin marketplace add QAIA-Project/QAIA
/plugin install qaia-agentic@qaia
/reload-plugins
```

- Just ask, in your own words. Claude chooses the skill.
- Name a skill: `/qaia-agentic:test-design <your requirement>`.
- Name an agent: `Use the qaia-agentic:qa-api agent on openapi.yaml`.
- The whole team: `claude --agent qaia-agentic:qa-lead`.

Install either this plugin or the older `qaia-core`, `qaia-playwright` and `qaia-score`, not both: their skills answer the
same requests (`generate` and `test-design`, `judge` and `test-review`), and Claude would have to guess.

## Change a skill or an agent

Edit the text. There is nothing to build.

1. **The description decides whether the skill is used.** It starts with "Use when", says what people really type, and names the
   neighbour skill when two are close. Avoid a colon followed by a space in it:
   Claude Code copes, stricter YAML readers refuse the file.
2. **`SKILL.md` holds what must never be lost**, `references/` the depth.
3. **Measure.** `evals/` holds the hard cases, `triggers/` the short requests that check which skill is chosen. Add a case
   before you correct a failure. Run them with the "Skill evals" workflow (paid, manual).

## Limits

- The agents use the tools you have. Without a browser, k6 or Maestro, they say "not run".
- The approval rules are instructions to the model. Claude Code's permissions are the real barrier.
- `kagent/` is set aside and not maintained.

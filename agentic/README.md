# QAIA agentic

QA skills and agents that are **model-driven only**: no scorer, no script, no gate in code.
Two runs can give different answers. The plugins under [`plugins/`](../plugins) are unchanged.

Status: **experimental**. The manifests are checked against the kagent schemas but have not been
run on a cluster. A [first measurement](../eval/agentic-evals-2027-01-01/REPORT.md) shows a clear gain
on few tasks, and several skills that often do not trigger.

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

Each is a `SKILL.md` folder, so it can also be copied into any agent that reads that format.

## Use it in Claude Code

```
/plugin marketplace add QAIA-Project/QAIA
/plugin install qaia-agentic@qaia
/reload-plugins
```

- A skill: `/qaia-agentic:test-design <your requirement>`, or just ask.
- An agent: `Use the qaia-agentic:qa-api agent on openapi.yaml`.
- The whole team: `claude --agent qaia-agentic:qa-lead`, which delegates to the specialists.

`agents/` is generated from `kagent/` by `python agentic/build_agents.py`; edit the templates.

## Agents for kagent 1.x

`qa-lead` sends each request to one of seven specialists: `qa-design`, `qa-api`, `qa-web`,
`qa-mobile`, `qa-nonfunctional`, `qa-ci`, `qa-release`.

You need kagent 1.x with its `kagent-default` Harness and `default-model-config`, Docker with
buildx, and a registry the cluster can pull from over HTTPS.

```bash
./deploy.sh ghcr.io/<you>/qaia-skills
```

The cluster must be allowed to pull the image: a new GitHub package is private, so make it public
or give the kagent node pool credentials for your registry.

The script builds one image holding all skills, pushes it, and applies the manifests pinned to
its digest. An OCI source is used because kagent's documentation says git skill sources do not
become ready yet.

## Limits

- The agents get no MCP server. On the `kagent` Harness they have its built-in file and `bash`
  tools. That image has no Python, Node or browser: running Playwright, k6 or Maestro needs a
  custom Harness image or an MCP server you add under `tools`.
- Nothing here makes a verdict reproducible. Use `qaia-score` when you need that.
- The approval rules are instructions to the model, not a permission system.

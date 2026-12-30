# qaia-core

QAIA core plugin: from user story to prioritized, traceable, atomic Gherkin test books.

**Status: 0.8.0, 1 skill.** Proven end-to-end on two independent domains — a healthcare-*shaped*
demo (`examples/medibook/`) and finance/HR (`examples/expense-demo/`) — plus a 24-case multi-model robustness corpus ([`eval/baselines/corpus-24-depth.md`](https://github.com/QAIA-Project/QAIA/blob/main/eval/baselines/corpus-24-depth.md)). See `eval/` at the repo root for the full evaluation trail.

## Install

From Claude Code:

```
/plugin marketplace add QAIA-Project/QAIA
/plugin install qaia-core@qaia
/reload-plugins
```

## Skills

| Skill | Journey step | Indicative token budget* |
|---|---|---|
| `generate` | **The journey** — ingest a story or an OpenAPI spec, verify the extraction, hunt ambiguities, choose ISTQB techniques per AC, ground oracles, prioritise by risk, emit the atomic Gherkin book with stable IDs and a coverage matrix, project the run manifest and, only on request, export (XLSX, Markdown, opt-in Xray/TestRail CSV). Nine steps, one skill; steps 2, 3 and 6 stop for a human | 104-119k tokens |

**Where the other skills went.** In 0.4.0 the ten journey skills (`us-ingest`, `openapi-ingest`,
`us-review`, `need-understanding`, `istqb-design`, `oracle-generate`, `prioritize`,
`testbook-generate`, `report`, `testbook-export`) became the steps of `generate`, one page each
under `skills/generate/references/`, **moved rather than rewritten** (they were rewritten, about three times shorter, in 0.7.0). Auditing a book
(`testbook-validate`, 0.3.0) moved to `qaia-score:judge`. In 0.5.0 six were **deleted**:
`hello`, `qaia-help` and the `qaia` router (nothing left to route with one entry point),
`rag-build` and `feedback` (the learning loop, never once exercised by a real correction — the
`knowledge/` files they wrote are plain Markdown a team can keep by hand, and `generate` still
reads them), and `test-plan-and-closure` (documents for a reader who does not exist yet). In
0.6.0 `signal-ingest` moved to `qaia-playwright:probe`, as one of its pages: production evidence is
the running software answering back, which is that face's question.

\* Orders of magnitude — never promises. The journey state lives in `.qaia/` (see `skills/README.md` for the full contract): every step checkpoints to disk, so an interrupted session resumes where it left off.

## Token budget — orders of magnitude

**Version 0.7.0, measured 2026-12-30: 104k to 119k tokens for a whole journey** (steps 1 to 8, four
runs on two gold-set stories, no human answering), against 147k to 167k for 0.6.3 and 64k to 72k for
a careful direct prompt with no skill. A blind judge rated all three equally usable (4 out of 5):
what the journey adds is the record, not better scenarios. Details and limits:
[`eval/generate-vs-direct-2026-12-30/`](https://github.com/QAIA-Project/QAIA/blob/main/eval/generate-vs-direct-2026-12-30/REPORT.md).

The per-command costs of 0.2.35 are archived:
[`docs/archive/COMMAND-COSTS-0.2.35.md`](https://github.com/QAIA-Project/QAIA/blob/main/docs/archive/COMMAND-COSTS-0.2.35.md).

The cost lands on your **subscription quota**, not an API bill. For context on the maintainer
side: evaluation campaigns consume ~115k to 1.76M tokens because they are multi-agent workflows —
that is **not** representative of a single user command.

## What that means against the subscription tiers

**The honest limit first.** Anthropic no longer publishes an exact, guaranteed figure of
messages or hours per tier — checked directly against the official help page (support.claude.com,
2026-07-28): *"Both Pro and Max plans offer usage limits that are shared across Claude and Claude
Code"*, with no quantification. The numbers below are **third-party estimates, unofficial**,
dated and sourced. Check them against your own account before committing a team to them; they are
not a contractual guarantee from Anthropic.

| Tier | 5-hour window (third-party, 2026-07-28) | Weekly cadence (third-party) |
|---|---|---|
| Pro (~$20/month) | ~45 prompts / 5h | no published range; usage judged suited to 2-5h a week of Claude Code on contained tasks |
| Max 5× (~$100/month) | ~225 prompts / 5h | ~140-280h of Claude Code per week |
| Max 20× (~$200/month) | ~900 prompts / 5h | ~240-480h of Claude Code per week |

**Why the measured token budget does not convert 1:1 into "journeys per week".** The subscription
quota is counted in **prompts and session time**, not raw tokens. A skill invocation that consumes
133k tokens internally (agent plus tools) generally counts as **one prompt** in the 5-hour window,
exactly like a short message. So the real limiting factor for a team is not the token volume
measured per command — it is the **number of skill invocations** (≈ one prompt each) and the
cumulative session time.

**Usage guidance, with that caveat attached.** A full QAIA journey — one `generate` invocation
carried through its nine steps, with a human reply at each of its three stops (steps 2, 3 and 6)
— costs on the order of **4 to 10 prompts** (more when a step is re-run after a human
arbitrates). *Until 0.4.0 the same journey was six separate commands, `us-ingest` →
`testbook-generate` → `report`, counted at 6 to 12 prompts; the merge removed the hand-offs, not
the work; the merged skill is measured at the top of this section
([#96](https://github.com/QAIA-Project/QAIA/issues/96)).* Either way it sits comfortably inside the 5-hour window of even the Pro tier (~45 prompts). For team
use, the real constraint is cumulative session time rather than an isolated prompt count: a team
of 3-5 developers running 1-2 full journeys a day stays in the order of magnitude of "contained"
individual usage per person, which the third-party sources above already call adequate for Pro.
Heavier use — several stories in parallel, frequent regeneration, optional steps such as
grounded oracles (`generate` step 5) or an audit by `qaia-score:judge` — pushes toward Max 5×. **Neither profile requires
Max 20×** on the basis of what QAIA consumes; that tier stays relevant for Claude Code usage
wider than QAIA alone.

**Not done, and said plainly: no real pilot team has yet reported its quota consumption over
several weeks.** This whole section is a **projection from the measured token budget**, not a
measurement of quota actually exhausted, and it is to be corrected the moment pilot feedback
exists.

## Portability

Skills are plain Markdown following the shared contract in `skills/README.md` — designed to work in any Claude surface with file access (decision D29). Claude Code adds comfort (XLSX tooling at `generate` step 9); the skills degrade gracefully and honestly without it.

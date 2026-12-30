# Per-command token costs, `qaia-core` 0.2.35

Moved from `plugins/qaia-core/README.md` on 2026-12-30, text unchanged. These commands no longer
exist; the current cost of `generate` is in that README.

**Version 0.2.35 — measured 2026-07-25, and partial.** The command names below are those of 0.2.35; since 0.4.0 the journey commands are steps of `generate`, and these per-step figures were not re-measured as one skill; `hello`, `qaia-help`, `rag-build` and `feedback` were deleted in 0.5.0. The table covers **14 of the 18 skills**: `test-plan-and-closure`, `openapi-ingest`, `signal-ingest` and `qaia` carry **no published cost**. Calling this "fully instrumented" while four skills were unmeasured is exactly the class of claim this project exists to refuse. The 14 measured commands in the table below
carry a real measurement, taken by the method described here.

**How they were measured.** Each command was applied faithfully, start to finish, by a dedicated
agent on a gold-set user story — no shortcuts. The figure is the total tokens that agent actually
consumed for the complete task (input + output, as reported by the orchestration layer). It is
**not** a self-report: an agent has no reliable access to its own counter, which was confirmed
repeatedly — no environment variable and no tool available to a delegated agent exposes its own
total. The number is read one level above the agent, where it is exposed. **One run per command,
so there is no average and no variance yet.**

| Command | Tokens, round trip | Measured? | What moves it |
|---|---|---|---|
| `hello` | **39.1k** | ✅ | read-only, one turn — well above the old ~1-5k estimate |
| `qaia-help` | **56.3k** (US-004 fixture) | ✅ | read-only, one turn, but reads a full 7-step journey state — above the old ~1-5k estimate |
| `us-ingest` | **44.9k** (US-002) | ✅ | size of the story, gates — **the measurement far exceeds the old ~5-20k estimate; reported as measured, not smoothed** |
| `us-review` | **73.8k** (US-002) | ✅ | size of the story, gates — above the old ~5-20k estimate |
| `prioritize` | **84.7k** (US-004) | ✅ | number of conditions to score (37 here) — above the old ~5-20k estimate |
| `feedback` | **88.5k** (US-004) | ✅ | corrections captured (4 here, 2 promoted to rules) — above the old ~5-20k estimate |
| `istqb-design` | **40.1k** (US-004) | ✅ | number of acceptance criteria, coverage expansion — consistent with the old estimate |
| `rag-build` | **67.6k** (new knowledge base, carpooling domain) | ✅ | full initialisation (5 files) vs. incremental addition to an existing base, number of business rules — above the old ~20-60k estimate, consistent with an initialisation run being the most expensive case |
| `need-understanding` | **91.1k** (US-002) | ✅ | ambiguity, number of criteria (8 questions over 8 criteria here), Q&A turns — above the old ~20-60k estimate |
| `oracle-generate` | **67.1k** (US-004) | ✅ | oracle domains detected (2 here: ISO 4217, ISO 8601) — above the old ~20-60k estimate |
| `testbook-generate` | **112.5k** (US-005), indicative range ~40-150k+ | ✅ | criteria × techniques; sub-agent parallelisation raises throughput **and** cost |
| `testbook-export` | **77.6k** (US-004 book, 4 files / 38 scenarios) | ✅ | book volume, deliverables produced (XLSX adds real cost) — above the old ~10-40k estimate |
| `testbook-validate` | **107.1k** (US-004) | ✅ | volume audited (4 files / 38 scenarios) plus the deterministic structural score replayed alongside the LLM judge |
| `report` | **139.7k** (US-004) | ✅ | volume of the full 7-step journey to consolidate — above the old ~10-40k estimate |

**The finding that runs across the table: 13 of the 14 measured commands cost more than the
expert estimate that preceded them**, several of them by a wide margin (`report` 139.7k against a
~10-40k estimate, `need-understanding` 91.1k against ~20-60k). Only `istqb-design` landed inside
its range. Nothing was adjusted downwards after the fact — the signal is that the old ranges, none
of which were ever instrumented, were **systematically optimistic**, rather than that one
particular command misbehaves.

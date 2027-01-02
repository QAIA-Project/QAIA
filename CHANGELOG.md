# Changelog

What changed in each version of the three plugins, newest first. The version a user gets is the
`version` field of each `plugins/<name>/.claude-plugin/plugin.json`; the plugins are versioned
independently (SemVer, pre-1.0: a minor bump may remove things). Dates are the commit dates on
`main`. The rationale behind each change is in the commit it cites, and before 2026-11-23 also in
[`docs/DECISIONS.md`](docs/DECISIONS.md) (frozen since).

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). This file was
written on 2026-11-23 and reconstructed from the git history for earlier versions; versions before
the redesign of 2026-08-24 are summarised rather than itemised.

## 2027-01-02 — `qaia-agentic` 0.3.0

### `qaia-agentic` 0.3.0
- **What `generate`, `automate`, `probe` and `judge` knew is now in the new skills** (#240, step 2 of
  ADR 0009): ten new pages under `references/`, in seven skills, and two existing pages completed. Each
  `SKILL.md` says when to open them. Nothing is removed from the older plugins. The page-by-page table,
  with what was left out and why, is in
  [`docs/reprise-anciennes-skills.md`](docs/reprise-anciennes-skills.md).
- Not measured: an evaluation is paid and needs the founder's agreement.
- Two values of the former oracle library change on the way: an IBAN in lower case and a date at `24:00`
  are questions to ask, no longer plain refusals.

## 2027-01-01 — `qaia-score` 0.9.0 · `qaia-core` 0.8.2 · `qaia-playwright` 0.4.2

### All three plugins
- **Everything shipped is in English** (#167). Five whole pages were in French, and so were the Markdown
  report, the messages and part of the `--help` of the scorers. JSON keys, finding kinds and exit codes do
  not change; a script that matched a French sentence has to be updated. The comments inside the Python
  files stay in French. `check_shipped_pages.py` now refuses a French sentence in a shipped file.

### `qaia-score` 0.9.0
- A scenario with an expected result and no `When`, `Background` included, is named in `notes`, at no cost.
  265 of the 4,050 scenarios of the foreign repositories are in that case (#149).
- In the Markdown report, a note that names scenarios now says which file it is about, under "Worth a
  look, at no cost". It used to be printed once for the whole batch.
- **A quoted URL is found in the source** given with `--source`. The closing quote or bracket was kept, so
  three quoted URLs forced a FAIL (#203).
- `--acs "AC1, AC2"` accepts the space; scenarios without any step are named as
  incomplete, `Background` or not, and no longer charged as copies of each other; `@QAIA-US-SITE-001-008` counts as a link to a criterion under `--profile qaia` (#203).
- `spec_suite_drift.py`: a server variable without a value still removes its prefix, and a specification
  reached through a symbolic link can cite itself by name (#203).
- The page on the structural pass now says what a digit or a quoted text lets through. The rule tried
  against it refused 205 of 2,149 expected results on books it had not been tuned on, nearly all of them
  legitimate, so none was enabled ([report](eval/vague-literals-2027-01-01/REPORT.md), #148).

## 2026-12-31 — `qaia-score` 0.8.0 · `qaia-core` 0.8.1 · `qaia-playwright` 0.4.1

### `qaia-score` 0.8.0
- **Tests written in a loop, or with a computed title, are read** by `automation_score.py` and
  `spec_suite_drift.py`: `for (const c of cases) test(c.name, …)`. The title is shown as
  `<variable title: …>`, and its traceability is neither credited nor charged. A `test(` call that is
  still not read is counted in `tests_unread` and named in a note. Both tools now share one reader, the
  new file `js_source.py` (#158).
- Mutations of a test with a computed title run the whole suite. They used to be filtered on a title that
  matched nothing, and were reported as never run. A red that also shows without the mutation is not
  counted as a kill.
- **New finding `conditional-assertion`, not blocking**: every assertion of the test sits under an `if`
  that may never be true. Measured on 11 foreign suites, 2,803 tests: no false alarm, and no real case
  either, hence a finding and not a refusal
  ([report](eval/conditional-assertions-2026-12-31/REPORT.md), #157).
- On Windows, quotes in `--run-cmd` no longer reach the runner, and backslashes stay. A path with a space
  made the mutation pass blame the suite. Checked by unit cases, not on a Windows machine (#207).
- « grisé » and "greyed out" are an observable state. No score moves on the 1,042 `.feature` files of the
  foreign repositories (#209).
- Running a scorer no longer leaves a `__pycache__` folder in the plugin.

### All three plugins
- `generatedAt` and every `at` of the manifest are read from the system clock, never composed; the date
  alone is accepted when no command can run. Two runs had stamped midnight everywhere (#210).

### Repository
- The Gemini adapter in `prompts/` is removed: it imposed the 40 % negative quota that ADR 0001 withdrew,
  and its output did not follow the contract `judge` expects. The prompt sent in July is kept in
  `eval/baselines/benchmark-58/` (#178).
- The `.qaia/` folder at the root, a run of version 0.2.35, moves to
  `docs/archive/us-002-journey-2026-08-10/` with its date and version (#183).

## Unreleased · demos, MCP bridge and repository checks, no plugin change

### Fixed
- `expense-demo` and `medibook` answer 400 to a JSON body that is not an object. `null` on
  `/api/login` used to stop the process, without authentication (#181). Both also accepted
  `__proto__` as an account without a password and `constructor` as a session token.
- `booking-api-demo` accepts only an RFC 3339 `date-time`: "2099" and "March 7 2099" were booked. The
  test book and its suite have three more cases, 29 in total (#182).
- MCP bridge: `score_feature` takes the requirement (`source`), the criteria (`acs`) and the profile.
  Without the requirement, the answer says that invented values were not looked for (#176).
- The hook that watches CI after a push reads every run of the commit, not the first one, and covers
  branches with a pull request (#179).
- Example books carry exactly one technique tag per scenario, the README describes the eight example
  folders as they are, and three dead links are repaired. Ten more stay in the raw outputs of a
  measurement, kept as produced (#184, #185, #186).

### Added
- Checks in `make check`: demo servers against hostile bodies, the CI hook against recorded API
  answers, example books, and internal links.

## 2026-12-30 — `qaia-score` 0.7.1

### Fixed
- **`judge` no longer refuses a sound book written elsewhere for lacking QAIA conventions.** When the
  requirement was supplied, it applied the /20 rubric, which scores 0 for a missing `@QAIA-*` ID, priority
  or synthesis, and any 0 is a FAIL. The checklist now depends on where the book comes from. On a foreign
  book, absent traceability is *not assessable*, never 0. A scenario with no expected result is still a
  FAIL (#205).

## 2026-12-30 — tag `v0.7.1-prealpha` · site and public pages, no plugin change

The release also contains the five sections below, all merged the same day and not tagged separately.

### Fixed
- The cost of `generate` is the one measured on 2026-12-30 everywhere it is quoted: 104k to 119k
  tokens against 64k to 72k for a direct prompt, about 1.6 times, with its limits. The July figure
  (2.9 times) stays as dated history, and the structural comparison is replayed with the current scorer
  (93 to 100 for a direct prompt, 92 to 98 for `generate`). `check_public_claims.py` refuses a stale
  one (#135).
- Excerpts announced as verbatim are identical to the file they quote, and cuts are marked. The home
  page had added an expected result to a scenario (#136).
- The try-it preview gives the same gate as `structural_score.py`: on the 244-file foreign corpus it
  differed on 152 books, now on none. One built-in example displayed 91 PASS where the scorer said 70
  CONCERNS. Pasted text is escaped. Browsers without lookbehind (Safari before 16.4) get the page and a
  notice. `check_site_preview.py` compares both (#137).
- Every page fits a 375 px screen, code blocks take keyboard focus, and `site-qa` checks width, axe
  and excerpts in CI: 43 tests instead of 26 (#138).

## 2026-12-30 — `qaia-core` 0.8.0

### `qaia-core` 0.8.0: oracles corrected at their source

#### Changed
- **A refusal whose status the contract does not declare is still tested (4xx, or a redirect to sign-in
  when the credential is missing or invalid), and its exact code stays an open question.** Two pages
  gave opposite instructions when `security` was present without a 401 or 403 (#173). **Breaking** for
  anyone who relied on `generate` asserting `401` or `403` in that case.
- The token costs of the commands removed since 0.2.35 moved from the README to
  `docs/archive/COMMAND-COSTS-0.2.35.md` (#175).

#### Fixed
- No refusal is expected where `security` is `[]` or has a `{}` entry: anonymous access is allowed there.
- An all-zeros card number passes the Luhn key and the length: the card oracle now also requires an
  accepted network prefix (#172).
- `429` is credited to RFC 6585, not RFC 9110 (#172).
- `UK` and `XX` are no longer called invalid country codes: one is reserved, the other left to users,
  so the question stays open (#172).
- The OpenAPI oracle reads null and exclusive bounds in their 3.0 and 3.1 forms, reads exclusive bounds
  in Swagger 2.0 and JSON Schema, and leaves null open where the schema does not say (#174).
- The Xray page no longer says TestRail is not covered (#164), and the decision trail names the current
  steps (#175).

## 2026-12-30 — `qaia-playwright` 0.4.0

### `qaia-playwright` 0.4.0: CI templates

The GitHub commands were run with Playwright 1.66.1. The GitLab template ran in a local emulator
(`gitlab-ci-local`, shell executor). The Jenkins template has not been executed on a server.

#### Changed
- The GitHub template uses Node 24 (Node 20 reached end of life on 2026-04-30) and the current majors
  of its actions, and limits its token to `contents: read` (#169, #170).
- The Playwright image tag of the GitLab and Jenkins templates is filled in by `automate` from the
  version in the suite's lockfile, instead of a frozen 1.62.0 (#169). **Breaking** for anyone copying a
  template by hand: replace `<PLAYWRIGHT_VERSION>`.

#### Fixed
- Quarantined tests run and are reported in all three templates, without blocking. GitLab and Jenkins
  only excluded them, so they disappeared (#168).
- The GitHub quarantine step no longer fails when nothing is quarantined, nor overwrites the reports of
  the blocking run: it writes `quarantine-junit.xml` and `quarantine-report/`. **Breaking** for a job that
  read quarantine results from `junit.xml`.
- The browser run of the GitHub template no longer erases the reports and traces of the `api` run, now in
  `api-junit.xml`, `api-report/` and `api-results/`. **Breaking** for a job that read `api` results
  from `junit.xml`, API-only suites included.
- An unset `BASE_URL` no longer reaches the suite as the text `null` with the Jenkins template (#171).

### Outside the plugins
- The repository CI runs on Node 24, and `check_ci_templates.py` fails when a template falls behind it.

## 2026-12-30 — `qaia-score` 0.7.0

### `qaia-score` 0.7.0: spec against suite, on real OpenAPI files

Guarded by `eval/tools/selfcheck_spec_suite_drift.py`. Only one of the seven foreign suites has an OpenAPI
file, and it uses none of these forms: the rules are proven on constructed cases.

#### Changed
- `spec_suite_drift.py` reports a declared range (`4XX`) when no test mentions any code of its
  hundred. **Breaking** for a pipeline whose specification declares ranges: it may now exit 1.
- It exits 3 (`UNCOMPARABLE`) when the suite only touches paths whose description could not be read. The
  JSON gains `notes`, `excludedPaths`, `unreadableFiles` and `counts.spec_paths_excluded`; a test file
  that cannot be opened is announced and no longer counted in `suite_files_read`.
- `validate_manifest.py` is shipped in `scripts/`, so a user can run the command of the output contract. It
  runs only when invoked, and `judge` does not pre-approve it (#166).

#### Fixed
- `4XX` covers a 409, and `default` covers any other code, with a note that the link is less precise (#161).
- The base path of `servers`, `/api/v1` and relative URLs included, or `basePath` in Swagger 2, is
  removed before comparing. An undeclared prefix is still reported (#162).
- A path described by `$ref` is read, inside the folder of the specification only. A remote, missing,
  circular or outside reference is announced and its path left out, instead of reported absent (#163).
- `validate_manifest.py` accepts `CONCERNS` with a score of 80 or more, which the scorer returns when a
  step is truncated. `--help`, a missing argument and an unreadable file no longer end in a traceback
  or a false verdict (#147).
- Two pages of `judge` had a note in the middle of a sentence, and one said the plugin ships no code
  (#165). `judge` points to the dashboard instead of an outdated PASS count (#135, partly).

### Outside the plugins
- `check_shipped_pages.py` runs in `make check`: no note cutting a sentence, no link in a command
  block, no reference to a script that is not shipped.

## 2026-12-30 — `qaia-score` 0.6.0

### `qaia-score` 0.6.0: the Gherkin scorer explains every point it takes

Guarded by `eval/tools/selfcheck_structural_score.py`. On the pinned 244-file foreign corpus no gate moves
and three scores do.

#### Changed
- **`structural_score.py --batch` reads subfolders**, and `file` is the path relative to the folder
  given. `node_modules` and an `export/` file identical to the book next to it are left out and
  announced on stderr (#146). **Breaking** for a caller that relied on the first level only.
- It refuses what it does not apply, with `BROKEN:` and exit 2: `--acs` or `--source` with `--batch`, a
  second file, an unknown option. They were ignored without a word. An option without its value ends the
  same way instead of a traceback (#147, this scorer). **Breaking** for a caller that passed them.
- Findings on hollow, vague and truncated steps quote the step, and markers give their line.
  **Breaking** for a caller that parsed the list of names.

#### Fixed
- The `Background` of a `Rule` no longer applies to the other rules: two different scenarios were
  billed as an exact copy (#143).
- Two scenarios that differ only by a docstring or by their `Examples` rows are no longer charged as an
  exact copy, and one different scenario no longer hides real copies of the same shape. Three files of
  the foreign corpus change score (91 and 94 to 100, 100 to 94).
- `executableCases` adds up the rows of every `Examples` block; only the last one counted (#144).
- A file that is not UTF-8, or cannot be opened, is UNSCORED with the reason, and the other books of
  the batch are still scored. One such file used to stop the whole run (#145).
- Every lost point has a finding that names the scenario and the step. On the foreign corpus, 73 books
  scored under 100 with no finding; none does now (#150).
- `structural-pass.md` promised to report near-duplicates; it now describes the exact-copy rule and
  what it lets through (#152).

## 2026-12-30 — `qaia-core` 0.7.0 · `qaia-playwright` 0.3.3 · `qaia-score` 0.5.0

Everything merged since `v0.2.0-prealpha` before that day is listed under the three versions below.

### `qaia-score` 0.5.0: the Playwright scorer reads what Playwright runs

Each rule is guarded in both directions by `eval/tools/selfcheck_false_verdicts.py`. Of seven foreign
suites, six keep their score. The mutation track was exercised with a fake runner, not with a real
Playwright run.

#### Changed
- **`automation_score.py` reads `*.test.*` as well as `*.spec.*`**, Playwright's own default. A
  `*.test.*`, `*.spec.tsx`, `.jsx`, `.mts` or `.cts` file that shows no sign of Playwright is set aside,
  and every test file set aside is named in `static.notes` (#155). **Breaking**: a mixed folder can get
  new findings and a different score.
- **`test.only`, `test.fail.only` and `test.describe.only` are blocking** (#156). **Breaking** for a
  suite that carries one.
- **Skipped tests are counted apart** (`tests_active`, `tests_skipped`, `tests_conditionally_skipped`)
  and leave the assertion and timing ratios. One foreign suite moves, 85.3 to 92.0: its 11 `test.fixme`
  were charged as tests without assertion. **Breaking**: a suite where nothing runs, or where no test
  is found, gets no score and exits 1.
- Test files of another runner no longer count as page objects.
- `automation_score.py` needs `structural_score.py` next to it. **Breaking** for a caller that copied
  the one file.
- A wrong call prints one `BROKEN:` line and exits 2; a `--testbook` that does not exist is refused
  instead of ignored (#147, this scorer). **Breaking** for a caller that passed a wrong path.

#### Fixed
- The mutation track restores files byte for byte, also after Ctrl-C, SIGTERM or a closed terminal (not
  `kill -9`). It turned CRLF into LF and lost every byte that was not UTF-8. A file that is not UTF-8
  is never mutated and blocks, in `mutation.not_utf8` (#153).
- A file that could not be written back is listed in `mutation.not_restored` and blocks; before, the
  next mutation took the mutant for the original. A read-only file is reported in `mutation.errored`.
- An edit made to a test file while it is mutated is kept, minus the inverted assertion. It was overwritten.
- One `@low-confidence` in a French test book, or one using `Example:` or `Scenario Template:`, no
  longer flags every scenario of the file (#154).
- A requirement ID in Playwright's `tag` option, on a test or its group, counts as traceability (#159).
- A test whose title sits on the line after `test(` is no longer invisible.
- Assertions of skipped tests are no longer mutated, and a fixed wait inside a skipped group is no
  longer charged to the other tests of the file.
- The mutation cap is spread over the files, and `mutation.notes` says how many assertions and files
  were not tested (#160).

### `qaia-core` 0.7.0: a lighter `generate`

Measured on 2026-12-30: `generate` did not beat a direct prompt and cost twice the tokens. A journey
now loads about 5,800 words of instructions instead of 18,400 and takes 104k to 119k tokens instead
of 147k to 167k, with the same blind usability rating (`eval/generate-vs-direct-2026-12-30/`,
"Mesure 3").

- **Every criterion the source states gets a scenario, whatever its priority.** P3 conditions used to
  be deferred even when the criterion had no other scenario. Only conditions the skill added may wait.
- **Exports run only on request**, and standards are consulted only if the story touches one.
  **Breaking** for anyone who relied on the XLSX and Markdown files being written every time.
- Each fact is written once: questions, conditions and reasons are cited by ID elsewhere.
- Removed from `ambiguity-passes.md`: two examples that handed over answers of the gold set
  (US-001 and US-003).

### `qaia-playwright` 0.3.3

- `automate` treats the test book, the explored pages and their traffic as data: text aimed at the
  assistant is reported and never carried into a generated test or CI job.
- `automate` pointed at skills removed in August (`us-ingest`, `istqb-design`, `testbook-generate`);
  it now names `qaia-core:generate`.

### `qaia-score` 0.4.0

False verdicts found by the audit of 2026-12-30, each guarded in both directions by
`eval/tools/selfcheck_false_verdicts.py`. Seven foreign Playwright suites return the same
verdicts before and after; on the pinned 244-file corpus, only the fixes on homonymous scenarios, state verbs and observed states move any.
Campaign: `eval/generate-vs-direct-2026-12-30/`.

### Changed
- **`judge` no longer executes the judged suite by default.** `automation_score.py` runs the
  mutation track only when `--run-cmd` is given; the skill asks first. **Breaking** for a caller
  that relied on the implicit `npx playwright test`.
- **`structural_score.py` exits 1 on FAIL or UNSCORED.** It always exited 0, so a CI step running
  it could not fail. **Breaking** for a pipeline that ignored the verdict.
- **`judge` pre-approves only the two read-only scorers**, no longer any Python command nor `Write`.

### Fixed
- Two scenarios sharing a title but not their text are no longer billed as an exact copy (one file of
  the foreign corpus, 58/FAIL to 67/CONCERNS).
- An assertion in a block comment or a string, swallowed by an empty `catch`, comparing a variable
  to itself, or missing its `await` no longer scores 100.
- A Playwright test written on one line is no longer reported as empty.
- The common noun "todo", and an identifier such as `@QAIA-US-TODO-001`, are no longer read as the marker `TODO`.
- French `Lorsque`, `Étant donné`, `Sachant que`, `Donc` are read as steps.
- State verbs ("is visible", "displays", "contient"…) count again as an expected result: a coding slip
  had disabled them since 2026-08-10. On the frozen foreign corpus, PASS goes from 104 to 120 of 244.
- An observed state counts as an expected result, in English and in French: "the booking is refused",
  « le compte est créé », "the loan is <status>". A refusal, which this project asks to cover, used to
  be scored as no assertion at all. Judgements ("is correct", "is nice") still do not count. On the
  frozen foreign corpus, PASS goes from 120 to 124 of 244 and no file scores lower.
- `spec_suite_drift.py` no longer has `--json <path>`: `judge` pre-approves it as read-only, and that
  option wrote a file wherever it was told to. The same JSON goes to standard output. **Breaking** for
  a caller of that option. `selfcheck_judge_read_only.py` now holds the promise.
- The mutation track no longer writes through a symbolic link that leaves the suite: the file is
  listed in `outside_suite` and left alone.

### Outside the plugins
- `mcp-bridge` serves the pages a skill refers to (`get_skill_page`), so a client can follow the
  journey (#122).
- `mutate_guards.py` runs in `make check`, on a copy of the repository. Run by hand only, it had
  silently lost 7 of its 46 mutations to a refactor.

## 2026-11-23 — tag `v0.2.0-prealpha` · `qaia-core` 0.6.3 · `qaia-playwright` 0.3.2 · `qaia-score` 0.3.3

The second tag of the repository, and the first since the redesign: 4 skills in 3 plugins.

No behaviour change in any skill. Every document of the repository was re-read against the
product as it stands; what had gone stale was corrected or marked as dated.

### Changed
- **All plugins** — the shipped copy of the output contract (`OUTPUT-CONTRACT.md`) names the
  current skills (`generate`, `automate`, `judge`) instead of the ones merged since; it explains
  that `judge` still signs `scoredBy` with the former name of its step.
- **`qaia-core`** — the shared journey contract (`skills/README.md`) no longer describes a
  `feedback/` folder written by a skill deleted in 0.5.0, nor refers to the deleted `qaia` router
  or to the former step skills by name. The usage guidance of the README counts one `generate`
  journey instead of six commands, and says its token cost has not been re-measured (#96).
- **`qaia-score`** — the README and `skills/README.md` describe one skill and its five pages,
  not "four skills"; the universal-scale figure is the current one (104 PASS on the pinned
  244-file corpus), the former one (0 PASS on 257 files) dated.

### Fixed
- `eval/tools/validate_manifest.py` (maintainer tooling, not shipped) accepts `judge` as a
  checking skill: a manifest signed `qaia-score:judge` was refused as a producer scoring itself.

### Documentation, outside the plugins
- README (EN/FR), CONTRIBUTING, SECURITY (hardening table checked against the repository: branch
  protection and signed releases are **not** active), PILOT-KIT (it still told pilots to run
  `/qaia-core:hello` and `us-ingest`, both deleted), ROADMAP, DEMO-TARGETS, the competitive
  analysis, ADRs 0001/0003/0007, the site and `llms.txt`, the outreach drafts (three directory PRs
  reported "open" had been closed unmerged since August), and the example READMEs.
- The ~2.9× token-cost figure is now dated everywhere it appears: measured in July 2026 on the
  six-skill journey, not re-measured since the merge (#96).
- `mcp-bridge/README.md` states a real gap: the bridge serves `SKILL.md` files only, so a client
  receives none of the step pages the merged skills depend on (#122).
- New issues from the pass: #122 (the bridge), #123 (timing discipline, proportion against a
  capped deduction), #124 (branch protection and signed releases, a maintainer decision).
- This changelog.

### Repository
- The two branches that had never reached `main` are merged and every branch is deleted.
  `claude/iats-open-source-prompt-hf5d2j` was a second implementation of #112 (a capped
  deduction): its code was **not** kept, because the two rules merged without conflict and would
  have counted each wait twice; its report is kept as a trace and the choice is open in #123.
  `claude/ai-content-similarity-test-n9qghq` was an experiment unrelated to QAIA (similarity and
  NLI on AI-generated French text), moved to `eval/nli-similarity-2026-10-05/`.

## 2026-11-23 — product development resumes

### `qaia-score` 0.3.2 — `b2a79cb`
- **Changed** — the automation rubric gains a universal dimension, *timing discipline*: a test
  that waits a fixed time (`waitForTimeout`, `networkidle`) loses points, and a wait in a shared
  hook counts against every test of its file (#112). Measured first on six suites written by
  others: none scores 100 any more. A second rule ("every assertion is weak") was tried and
  withdrawn — its only hit on six suites was a false positive.

### `qaia-core` 0.6.2 — `842d578`, `72d5797`
- **Added** — emission rule 8: every scenario carries `# condition: ID` above its tags, so a
  refusal condition can be matched to the scenario that discharges it **at its level** (#107). A
  new check, `eval/tools/check_level_discharge.py`, enforces it on the reference pairs.
- **Fixed** — two pages of `generate` contradicted each other on when a text-field condition is a
  required refusal; the closed definition of `negative-ratio.md` now wins.

### `qaia-core` 0.6.1 · `qaia-playwright` 0.3.1 — `801c1eb`
- **Changed** — `probe` probes neighbouring promises *together*, by pairs: the defect it had missed
  on the first blind run was a composition of two (#120).
- **Changed** — `generate` no longer proves a partial update with a field the resource already
  carries, and treats a client-supplied id of another type as its own test class (#121).

### Repository, same day
- The foreign corpus behind the dashboard is pinned commit by commit — 15 of 15 digests identical
  to the freeze; the default rubric scores **104 / 244** on it (#119).
- The two shipped Playwright suites (`booking-api-demo`, `site-qa`) run in CI, against the site
  exactly as `pages.yml` publishes it (#108).
- Planning documents archived, `docs/STATUS.md` reduced to a two-number dashboard,
  `agents-tier/` deleted, `DECISIONS.md` frozen at D203.

## 2026-11-23 — `qaia-core` 0.6.0 · `qaia-playwright` 0.3.0 — `f45c004`

### Changed
- **`probe` absorbs four skills**: `contract-probe`, `traffic-replay`, `defect-report` and
  `signal-ingest` (the last from `qaia-core`) become its pages, moved rather than rewritten.
  **7 skills → 4** (#118).

## 2026-10-26 — `qaia-core` 0.4.0, 0.5.0 · `qaia-playwright` 0.2.0

### Changed
- **`qaia-core` 0.4.0 — `d13bbb1`** — ten journey skills (`us-ingest`, `openapi-ingest`,
  `us-review`, `need-understanding`, `istqb-design`, `oracle-generate`, `prioritize`,
  `testbook-generate`, `report`, `testbook-export`) become the steps of one skill, `generate`.

### Removed
- **`e2df967` — seventeen skills deleted in one commit.** `qaia-core` 0.5.0: `hello`,
  `qaia-help`, the `qaia` router, `rag-build`, `feedback`, `test-plan-and-closure`.
  `qaia-playwright` 0.2.0: `a11y-audit`, `security-surface`, `usability-heuristic-review`,
  `perf-check`, `visual-check`, `locator-repair`, `flaky-detect`, `run-report`, `confirm-fix`,
  `impact-select`. The `qaia-testdata` plugin and its `dataset-generate` skill go with them.
  Reasons per group are in [`plugins/qaia-core/CATALOGUE.md`](plugins/qaia-core/CATALOGUE.md).

## 2026-10-16 — `qaia-score` 0.3.1 — `c25b8dd`

### Security
- `judge` declares least-privilege permissions and an explicit boundary for injected
  instructions and external data (#114, gates 2 and 3).

## 2026-08-24 — the redesign begins · `qaia-core` 0.3.0 · `qaia-score` 0.3.0 — `e4fb308`

### Changed
- **`judge` absorbs five skills**: `testbook-validate` (from `qaia-core`), `testbook-score`,
  `automation-score`, `spec-suite-drift`, `aptitude-gate`, moved rather than rewritten.
- The structural scorer's default becomes the universal scale: books written outside QAIA are
  judged on Gherkin's own conventions, `--profile qaia` is the opt-in overlay. Plan:
  [`docs/superpowers/specs/2026-08-24-qaia-refonte-design.md`](docs/superpowers/specs/2026-08-24-qaia-refonte-design.md).

## Before the redesign — July and August 2026

Summarised; each line is one or more versions, the commit messages and `docs/DECISIONS.md` carry
the detail.

- **2026-08-09 — `qaia-score` 0.2.4** — `spec-suite-drift`, the 36th skill. The deterministic
  scorers start shipping as pinned Python in `plugins/qaia-score/scripts/` (ADR 0002) instead of
  being rebuilt from prose in each session.
- **2026-08-08 — `qaia-core` 0.2.31–0.2.35, `qaia-playwright` 0.1.21–0.1.27, `qaia-score`
  0.2.1–0.2.3** — the output contract ships with every plugin; an OpenAPI spec becomes a second
  entry point; test plan and closure report; `defect-report`, `impact-select`, `confirm-fix`.
- **2026-08-01 — `qaia-core` 0.2.27–0.2.30, `qaia-playwright` 0.1.18–0.1.20, `qaia-score`
  0.1.8–0.2.0** — oversized skills split into pages; the judge of generated test code reaches the
  product.
- **2026-07-28 to 2026-07-31 — `qaia-core` 0.2.18–0.2.26, `qaia-playwright` 0.1.11–0.1.17,
  `qaia-score` 0.1.5–0.1.7** — a real k6 load script; cold reviews by four business personas;
  the structural score gets its own block in the manifest; the benchmark against a direct prompt
  (~2.9× the tokens).
- **2026-07-25 to 2026-07-26 — `qaia-core` 0.2.9–0.2.17, `qaia-playwright` 0.1.2–0.1.10,
  `qaia-score` 0.1.1–0.1.4** — first public version, three plugins and 23 skills (`ec0529e`);
  then Xray and TestRail exports, `flaky-detect`, `locator-repair`, `traffic-replay`,
  `contract-probe`.
- **2026-08-07** — tag `v0.1.0-prealpha`, the first tag, published as a GitHub pre-release.

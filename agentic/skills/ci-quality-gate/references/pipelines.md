# Pipelines in detail

## GitHub Actions, with a job that decides

```yaml
on:
  pull_request:
  push: { branches: [main] }
permissions: { contents: read }
concurrency: { group: "ci-${{ github.ref }}", cancel-in-progress: true }
defaults: { run: { shell: bash } }          # bash here means: -e and pipefail
jobs:
  unit:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@<full commit id>
      - uses: actions/setup-node@<full commit id>
        with: { node-version-file: .nvmrc, cache: npm }
      - run: npm ci
      - run: npm test -- --ci
  e2e:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    strategy: { fail-fast: false, matrix: { shard: [1, 2, 3, 4] } }
    steps:
      # checkout, install
      - run: npx playwright test --shard=${{ matrix.shard }}/${{ strategy.job-total }}
      - if: ${{ !cancelled() }}
        uses: actions/upload-artifact@<full commit id>
        with: { name: "report-${{ matrix.shard }}", path: playwright-report }
  gate:                                     # the only required check
    if: always()
    needs: [unit, e2e]
    runs-on: ubuntu-latest
    steps:
      - run: test "${{ contains(needs.*.result, 'failure') || contains(needs.*.result, 'cancelled') || contains(needs.*.result, 'skipped') }}" = false
```
The total of shards comes from the list itself. `gate` runs always and **fails** when one of the others did not succeed.

With no `shell:` given, GitHub runs `bash -e` **without** pipefail. With `shell: bash`, it adds it.

## Filters by path

Put the filter inside a job and not on the whole workflow, so that the required check always answers. Include the lock file, the configuration, the tests and the workflow.

## Secrets and forks

| Event | Code that runs | Secrets |
|---|---|---|
| `pull_request` from a fork | The request's | No |
| `pull_request_target` | The target's, unless you check out the request | **Yes** |
| `workflow_run` | The target's | **Yes** |

Never check out, install or run the request's code in the last two. Tests that need a secret run after a review, by an environment with approval, or after the merge.
Also: text of a title or a branch name placed inside `run:` is executed. Pass it by an environment variable.

## Makefile and shell

Each line is a separate shell. `.ONESHELL`, `SHELL := bash`, `.SHELLFLAGS := -eu -o pipefail -c`. An error of `find`, `git diff` or `grep` inside `$( )`, or before
a pipe, gives an empty list, and an empty list gives success. Count, print, refuse zero.

## GitLab

`allow_failure: true` and `when: manual` do not block. `rules:` can leave a pipeline empty. Option "pipelines must succeed" in the project. With bash
the runner sets `pipefail`; with plain `sh` it may not: write it, or avoid the pipe.

Browser tests, with the image of the **same version** as `@playwright/test` in the lock file (otherwise no browser starts):

```yaml
e2e:
  image: mcr.microsoft.com/playwright:v<version in the lock file>-noble
  timeout: 20 minutes
  script:
    - npm ci
    - npx playwright test --grep-invert "@quarantine"
  artifacts:
    when: always
    paths: [playwright-report/]
    reports: { junit: results.xml }     # written by the junit reporter of the project
```
Do not write `BASE_URL: "$BASE_URL"` under `variables:`. When it is not set, the tests can receive that text instead of their default.
Tests put aside as unstable are **excluded above** and run in a second job, in a later stage, with `when: always`, `allow_failure: true` and its own report files:
`npx playwright test --grep "@quarantine" --pass-with-no-tests`.

## Jenkins

`sh 'a | b'` loses `a`. `catchError` and `unstable` do not fail the build. JUnit with `allowEmptyResults: true` accepts no result.

## Retries

One at most, only for screens, with the list of tests that needed it published and an owner. A test that passes on the second try is counted as random, not as good. Zero for the
tests of the code that changes.

## A slow suite

Look at the longest shard, not at the sum. If one shard holds all the tests that share an account, more shards change nothing: give each worker an account. Then retries: three tries on slow
failures can double the time. Then tests that prove by the screen what an API test proves in a second.

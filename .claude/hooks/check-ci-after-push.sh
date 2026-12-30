#!/usr/bin/env bash
# Post-push CI verification hook (async).
#
# Runs in the background after `git push`; wakes the model (exit 2) only if CI
# failed, is still pending after a bounded wait, or couldn't be found -- stays
# silent (exit 0) on a clean success or when it can't safely check (no token,
# not a GitHub remote, commit not on the remote).
#
# EVERY workflow run of the commit counts, not the first one returned (#179). On a branch other
# than main, CI only starts with a pull request: no run there is normal, so it stays silent.
# Tested by eval/tools/selfcheck_ci_hook.py.
#
# Context: added 2026-07-30 after the "Lint Gherkin features" job broke
# silently across several commits and went unnoticed because no session
# re-checked CI status after pushing (see CLAUDE.md, commit 5c18a87).

set -u

TOKEN="${GITHUB_PERSONAL_ACCESS_TOKEN:-}"
[ -z "$TOKEN" ] && exit 0

ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
cd "$ROOT" || exit 0

BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null)
[ -z "$BRANCH" ] || [ "$BRANCH" = "HEAD" ] && exit 0

SHA=$(git rev-parse HEAD 2>/dev/null)
[ -z "$SHA" ] && exit 0

# HEAD must actually be on the remote before we ask GitHub about it. Without this the hook
# polls for 180s and then reports "aucun run trouve" for a commit the server has never seen --
# a false alarm on every local-only commit (observed twice on e4bfe9e, 2026-07-31). Repeated
# false alarms are how a CI watchdog gets ignored, which is the exact failure D124 created it
# to prevent.
git fetch --quiet origin 2>/dev/null || true
if ! git merge-base --is-ancestor "$SHA" "origin/$BRANCH" 2>/dev/null; then
  exit 0
fi

REMOTE=$(git remote get-url origin 2>/dev/null)
REPO=$(echo "$REMOTE" | sed -E 's#.*github\.com[:/]+([^/]+/[^/.]+)(\.git)?$#\1#')
case "$REPO" in */*) ;; *) exit 0 ;; esac

HERE="$ROOT/.claude/hooks"
PYTHON=$(command -v python || command -v python3) || exit 0
MAX_WAIT="${QAIA_CI_HOOK_MAX_WAIT:-180}"
INTERVAL="${QAIA_CI_HOOK_INTERVAL:-8}"
VERDICT="unreadable"
SECONDS=0    # real time: the calls count too, and settings.json kills the hook at 240 s
PREVIOUS=""

while :; do
  NOW=$(curl -sL --max-time 15 -H "Authorization: Bearer $TOKEN" \
    "https://api.github.com/repos/$REPO/actions/runs?head_sha=$SHA&per_page=100" 2>/dev/null \
    | "$PYTHON" "$HERE/ci_runs_verdict.py")
  # A failed call does not erase what the previous one said.
  case "$NOW" in ""|unreadable) ;; *) VERDICT="$NOW" ;; esac
  case "$NOW" in
    failure*) break ;;
    # Workflows of one push do not all appear at once: green twice in a row, with the same number
    # of runs, before going silent.
    success*) [ "$NOW" = "$PREVIOUS" ] && exit 0 ;;
  esac
  PREVIOUS="$NOW"
  [ "$SECONDS" -ge "$MAX_WAIT" ] && break
  sleep "$INTERVAL"
done

case "$VERDICT" in
  failure*)
    echo "CI EN ECHEC pour $SHA -> ${VERDICT#failure }. Diagnostiquer avant de considerer la tache terminee."
    exit 2 ;;
  pending*)
    echo "CI: ${VERDICT#pending } run(s) pour $SHA toujours en cours apres ${MAX_WAIT}s. Verifier plus tard : https://github.com/$REPO/actions"
    exit 2 ;;
  success*) exit 0 ;;
  unreadable)
    echo "CI: reponse de GitHub illisible pour $SHA (reseau, jeton ou quota). Verifier manuellement : https://github.com/$REPO/actions"
    exit 2 ;;
esac
[ "$BRANCH" != "main" ] && exit 0
echo "CI: aucun run GitHub Actions trouve pour $SHA sur main apres ${MAX_WAIT}s. Verifier manuellement : https://github.com/$REPO/actions"
exit 2

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eprouve `check-ci-after-push.sh` avec des reponses d'API enregistrees, sans reseau.

Le hook est ne d'une CI rouge que personne n'avait vue, et ne lisait que le premier run renvoye
(#179, 2026-12-30). Il tourne ici dans un depot jetable, avec un faux `curl` place devant le vrai
qui rend une reponse par appel, la derniere se repetant.

Run: python eval/tools/selfcheck_ci_hook.py
Exit 0 tous les cas conformes, 1 au moins un cas diverge, 2 hook ou bash introuvable.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOOKS = os.path.join(ROOT, ".claude", "hooks")
FILES = ("check-ci-after-push.sh", "ci_runs_verdict.py")
FAKE_CURL = """#!/usr/bin/env bash
n=$(cat "$FAKE_DIR/n" 2>/dev/null || echo 0)
[ -f "$FAKE_DIR/$n.json" ] || n=$((n - 1))
cat "$FAKE_DIR/$n.json"
echo $((n + 1)) > "$FAKE_DIR/n"
"""


def run(i, name, conclusion, event="push"):
    return {"id": i, "workflow_id": name, "name": name, "event": event, "html_url": "https://x/%d" % i,
            "status": "completed" if conclusion else "in_progress", "conclusion": conclusion}


GREEN, RED = run(3, "CI", "success"), run(2, "pages", "failure")
WAIT = run(2, "pages", None)
# (code attendu, texte attendu dans la sortie, intitule, branche, une liste de runs par appel ;
#  None : GitHub repond une erreur)
CASES = [
    (0, "", "un seul run vert", "main", [[GREEN]]),
    (2, "pages : failure", "le premier vert, le second rouge", "main", [[GREEN, RED]]),
    (2, "pages : failure", "un rouge pendant qu'un autre tourne", "main", [[run(3, "CI", None), RED]]),
    (2, "toujours en cours", "un run ne finit pas", "main", [[GREEN, WAIT]]),
    (2, "pages : failure", "le second run apparait apres le premier vert", "main", [[GREEN], [GREEN, RED]]),
    (2, "CI : cancelled", "un run annule n'est pas un vert", "main", [[run(3, "CI", "cancelled")]]),
    (0, "", "relance verte apres un rouge du meme workflow", "main", [[run(9, "pages", "success"), RED]]),
    (2, "aucun run", "aucun run sur main", "main", [[]]),
    (0, "", "aucun run sur une branche sans PR", "sujet", [[]]),
    (2, "CI : failure", "un rouge sur une branche avec PR", "sujet",
     [[run(4, "CI", "failure", "pull_request")]]),
    (2, "illisible", "jeton refuse sur une branche", "sujet", [None]),
    (2, "toujours en cours", "la derniere reponse est illisible", "sujet", [[WAIT], None]),
]


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.invalid",
                    "-c", "commit.gpgsign=false"] + list(args),
                   cwd=cwd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def play(tmp, branch, responses):
    repo, fake = os.path.join(tmp, "depot"), os.path.join(tmp, "faux")
    os.makedirs(os.path.join(repo, ".claude", "hooks"))
    os.makedirs(fake)
    for f in FILES:
        shutil.copy(os.path.join(HOOKS, f), os.path.join(repo, ".claude", "hooks", f))
    git(repo, "init", "-q", "-b", branch)
    git(repo, "commit", "-q", "--allow-empty", "-m", "x")
    # Le `fetch` du hook echoue sur ce depot factice, et il le tolere : la reference suffit.
    git(repo, "remote", "add", "origin", os.path.join(tmp, "absent", "github.com", "o", "r.git"))
    git(repo, "update-ref", "refs/remotes/origin/" + branch, "HEAD")
    for i, runs in enumerate(responses):
        with open(os.path.join(fake, "%d.json" % i), "w", encoding="utf-8") as fh:
            json.dump({"message": "Bad credentials"} if runs is None else {"workflow_runs": runs}, fh)
    curl = os.path.join(fake, "curl")
    with open(curl, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(FAKE_CURL)
    os.chmod(curl, 0o755)
    env = dict(os.environ, PATH=fake + os.pathsep + os.environ["PATH"], FAKE_DIR=fake,
               GITHUB_PERSONAL_ACCESS_TOKEN="factice", QAIA_CI_HOOK_MAX_WAIT="2",
               QAIA_CI_HOOK_INTERVAL="1")
    p = subprocess.run(["bash", ".claude/hooks/check-ci-after-push.sh"], cwd=repo, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    return p.returncode, p.stdout.decode("utf-8", errors="replace")


def main():
    if not shutil.which("bash") or not all(os.path.isfile(os.path.join(HOOKS, f)) for f in FILES):
        print("BROKEN: bash ou le hook est introuvable", file=sys.stderr)
        return 2
    bad = 0
    for code, text, label, branch, responses in CASES:
        with tempfile.TemporaryDirectory() as tmp:
            got, out = play(tmp, branch, responses)
        ok = got == code and text in out and (code != 0 or not out.strip())
        bad += not ok
        print("  %s : %s%s" % ("ok" if ok else "ECHEC", label,
                               "" if ok else " -- code %s, sortie %r" % (got, out)))
    print("selfcheck_ci_hook : %d cas, %d ecart(s)" % (len(CASES), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

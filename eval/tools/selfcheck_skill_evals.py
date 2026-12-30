#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exerce `check_skill_evals.py` : le depot passe, chaque defaut injecte est nomme.

Run: python eval/tools/selfcheck_skill_evals.py     Exit 0 si tout se comporte comme attendu.
"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from check_skill_evals import CASES, ROOT, WORKFLOW, case_finding, load, workflow_findings  # noqa: E402

# (nom, avant, apres, extrait attendu du constat), dans le workflow
FAULTS = [
    ("lance par une PR", "  workflow_dispatch:\n", "  pull_request:\n  workflow_dispatch:\n", "autre declencheur"),
    ("lance par un commentaire", "  workflow_dispatch:\n", "  issue_comment:\n  workflow_dispatch:\n",
     "autre declencheur"),
    ("droits en ecriture", "contents: read", "contents: write", "autres droits"),
    ("droits elargis par un job", "    timeout-minutes: 330\n",
     "    timeout-minutes: 330\n    permissions: write-all\n", "autres droits"),
]
RUNNER_FAULTS = [
    ("plafond retire", '  --max-cost-usd "${MAX_COST_USD:?}" \\\n', "", "sans plafond"),
    ("shell large", '"Bash($py $scorer *)"', '"Bash($py *structural_score.py*)"', "shell large"),
    ("passages en parallele", "--concurrency 1 ", "--concurrency 8 ", "plusieurs passages"),
]

READS = ["K: ${{ secrets.ANTHROPIC_KEY }}", "K: ${{ secrets['ANTROPIC_KEY'] }}", "K: ${{ toJSON(secrets) }}",
         "secrets: inherit", "K: ${{ secrets[matrix.name] }}"]


def main():
    bad = []
    workflows, runner = load()

    def expect(name, findings, extract):
        if not any(extract in f for f in findings):
            bad.append("%s : attendu « %s », obtenu %s" % (name, extract, findings))

    if workflow_findings(workflows, runner):
        bad.append("le workflow actuel est refuse : %s" % workflow_findings(workflows, runner))
    for name, before, after, extract in FAULTS:
        if before not in workflows[WORKFLOW]:
            bad.append("%s : texte a remplacer introuvable" % name)
            continue
        faulty = dict(workflows, **{WORKFLOW: workflows[WORKFLOW].replace(before, after, 1)})
        expect(name, workflow_findings(faulty, runner), extract)
    for name, before, after, extract in RUNNER_FAULTS:
        if before not in runner:
            bad.append("%s : texte a remplacer introuvable" % name)
            continue
        expect(name, workflow_findings(workflows, runner.replace(before, after, 1)), extract)
    for text in READS:
        stolen = dict(workflows, **{".github/workflows/x.yml": text})
        expect("cle lue ailleurs par « %s »" % text, workflow_findings(stolen, runner), "seul")

    # Un cahier sain que ses notateurs attendent en FAIL : le verdict du scoreur ne colle plus.
    work = tempfile.mkdtemp(prefix="qaia-evals-self-")
    try:
        case = os.path.join(work, "sound-book")
        shutil.copytree(os.path.join(ROOT, CASES, "sound-book"), case)
        if case_finding(case):
            bad.append("le cas sain est refuse : %s" % case_finding(case))
        os.rename(os.path.join(case, "graders", "verdict-not-fail.md"),
                  os.path.join(case, "graders", "verdict-fail.md"))
        expect("verdict qui ne colle plus", [case_finding(case) or ""], "les notateurs attendent FAIL")
    finally:
        shutil.rmtree(work, ignore_errors=True)

    for line in bad:
        print("  BROKEN : %s" % line)
    print("selfcheck_skill_evals : %d defaut(s) injecte(s), %d anomalie(s)"
          % (len(FAULTS) + len(RUNNER_FAULTS) + len(READS) + 1, len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

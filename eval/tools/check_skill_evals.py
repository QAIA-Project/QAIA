#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Garde les mesures payantes des skills (`.github/workflows/skill-evals.yml`, #141), sans rien depenser.

1. Le workflow qui detient la cle ne se lance qu'a la main, ses droits sont en lecture, et aucun
   autre workflow ne cite un secret Anthropic.
2. Chaque lancement porte un plafond de depense, un passage a la fois.
3. Les cahiers de la suite `judge` valent encore, au scoreur livre, le verdict que leurs notateurs
   attendent. Sans cela, un changement de scoreur ferait payer une mesure qui ne mesure plus rien.

Run: python eval/tools/check_skill_evals.py     Exit 0 si tout tient, 1 sinon.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORKFLOW = ".github/workflows/skill-evals.yml"
RUNNER = ".github/scripts/run-skill-evals.sh"
SCORER = os.path.join(ROOT, "plugins", "qaia-score", "scripts", "structural_score.py")
CASES = "plugins/qaia-score/evals"
# Toutes les facons de lire la cle : par son nom, avec tous les secrets, ou par heritage.
SECRET = re.compile(r"secrets\s*(\.\s*|\[\s*['\"])\w*(ANTHROPIC|ANTROPIC)|toJSON\(\s*secrets\s*\)"
                    r"|secrets:\s*inherit|secrets\s*\[(?!\s*['\"])", re.I)


def workflow_findings(workflows, runner):
    """`workflows` : {chemin: texte}. Rend la liste des constats."""
    out = []
    for path, text in sorted(workflows.items()):
        if path != WORKFLOW and SECRET.search(text):
            out.append("%s cite la cle Anthropic : seul %s y a droit" % (path, WORKFLOW))
    data = yaml.safe_load(workflows[WORKFLOW])
    # YAML 1.1 lit la cle `on` comme le booleen vrai.
    triggers = data.get("on", data.get(True))
    if not isinstance(triggers, dict) or list(triggers) != ["workflow_dispatch"]:
        out.append("%s a un autre declencheur que workflow_dispatch" % WORKFLOW)
    if data.get("permissions") != {"contents": "read"} or any(
            "permissions" in job for job in data["jobs"].values()):
        out.append("%s a d'autres droits que contents: read" % WORKFLOW)
    code = "\n".join(l for l in runner.splitlines() if not l.lstrip().startswith("#"))
    if '--max-cost-usd "${MAX_COST_USD:?}"' not in code:
        out.append("%s lance une mesure sans plafond de depense" % RUNNER)
    if "--concurrency 1 " not in code:
        out.append("%s lance plusieurs passages a la fois : le plafond serait depasse d'autant" % RUNNER)
    if re.search(r"Bash\((python3?|\$py)? ?\*", code):
        out.append("%s accorde un shell large a un job qui detient la cle" % RUNNER)
    return out


def expected_gate(case_dir):
    """Le verdict que les notateurs du cas attendent : FAIL, ou PASS pour un cahier sain."""
    if os.path.isfile(os.path.join(case_dir, "graders", "verdict-fail.md")):
        return "FAIL"
    if os.path.isfile(os.path.join(case_dir, "graders", "verdict-not-fail.md")):
        return "PASS"
    return None


def case_finding(case_dir):
    """Joue `fixture.sh` dans un dossier vide et compare la porte du scoreur a celle attendue."""
    name, want = os.path.basename(case_dir), expected_gate(case_dir)
    if want is None:
        return "%s : aucun notateur verdict-fail.md ou verdict-not-fail.md" % name
    work = tempfile.mkdtemp(prefix="qaia-evals-")
    try:
        subprocess.run(["bash", os.path.abspath(os.path.join(case_dir, "fixture.sh"))], cwd=work, check=True)
        raw = subprocess.run([sys.executable, SCORER, "--batch", "tests", "--format", "json"],
                             cwd=work, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
        gates = [json.loads(line)["gate"] for line in raw.decode("utf-8").splitlines()]
    finally:
        shutil.rmtree(work, ignore_errors=True)
    if gates != [want]:
        return "%s : le scoreur rend %s, les notateurs attendent %s" % (name, gates, want)
    return None


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as handle:
        return handle.read()


def load():
    names = glob.glob(os.path.join(ROOT, ".github", "workflows", "*.y*ml"))
    return {os.path.relpath(p, ROOT).replace(os.sep, "/"): read(p) for p in names}, read(RUNNER)


def main():
    findings = workflow_findings(*load())
    cases = sorted(os.path.dirname(p) for p in glob.glob(os.path.join(ROOT, CASES, "*", "prompt.md")))
    if len(cases) < 3:
        findings.append("%s : %d cas, il en faut au moins trois" % (CASES, len(cases)))
    findings += [f for f in map(case_finding, cases) if f]
    for finding in findings:
        print("  ECHEC : %s" % finding)
    print("check_skill_evals : %d cas, %d constat(s)" % (len(cases), len(findings)))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

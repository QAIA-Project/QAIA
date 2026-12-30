#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exerce `check_ci_templates.py` : les vrais modeles passent, chaque defaut remis est nomme.

Les defauts sont ceux des modeles livres avant le 2026-12-30 (#168, #169, #170, #171), reinjectes
un par un dans les modeles actuels. Un remplacement qui ne trouve plus son texte est une erreur.

Run: python eval/tools/selfcheck_ci_templates.py     Exit 0 si tout se comporte comme attendu.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from check_ci_templates import GITHUB, GITLAB, JENKINS, load, verdict  # noqa: E402

# Lues dans le modele, pas ecrites ici : une montee de version ne doit pas casser ce fichier.
ACTION = re.search(r"actions/checkout@v\d+", load()[0][GITHUB]).group(0)
NODE = re.search(r"node-version: \d+", load()[0][GITHUB]).group(0)
RUN = '--grep "@quarantine" --pass-with-no-tests'
PERMS = "permissions:\n  contents: read\n"
# (nom, modele, avant, apres, extrait attendu du constat)
FAULTS = [
    ("action en retard", GITHUB, ACTION, "actions/checkout@v4", "checkout@v4, le depot est en v"),
    ("action non surveillee", GITHUB, ACTION, "someone/else@v1", "rien ne la surveille"),
    ("Node en retard", GITHUB, NODE, "node-version: 20", "Node [20]"),
    ("Node absent", GITHUB, NODE, "", "Node absent"),
    ("permissions absentes", GITHUB, PERMS, "", "permissions"),
    ("permissions en commentaire", GITHUB, PERMS, "# permissions:\n#   contents: read\n", "permissions"),
    ("permissions en ecriture", GITHUB, PERMS, "permissions: write-all\n", "permissions"),
    ("permission en trop", GITHUB, PERMS, PERMS + "  packages: write\n", "permissions"),
    ("quarantaine bloquante", GITHUB, "continue-on-error: true", "", "est bloquante"),
    ("quarantaine bloquante", GITLAB, "allow_failure: true", "", "est bloquante"),
    ("quarantaine bloquante", JENKINS, "buildResult: 'SUCCESS'", "buildResult: 'FAILURE'", "est bloquante"),
    ("quarantaine non publiee", GITHUB, "            tests/quarantine-junit.xml\n", "", "pas publie"),
    ("quarantaine non publiee", GITLAB, "junit: tests/quarantine-junit.xml", "junit: x.xml", "pas publie"),
    ("quarantaine qui rend instable", JENKINS, "skipMarkingBuildUnstable: true",
     "skipMarkingBuildUnstable: false", "pas publie"),
    ("JUnit api efface", GITHUB, "          PLAYWRIGHT_JUNIT_OUTPUT_FILE: api-junit.xml\n", "",
     "junit.xml est ecrit par deux"),
    ("HTML api efface", GITHUB, "          PLAYWRIGHT_HTML_OUTPUT_DIR: api-report\n", "",
     "playwright-report est ecrit par deux"),
    ("traces api effacees", GITHUB, " --output=api-results", "", "test-results est ecrit par deux"),
    ("JUnit api non publie", GITHUB, "            tests/api-junit.xml\n", "", "api-junit.xml n'est pas publie"),
    ("image figee", GITLAB, "v<PLAYWRIGHT_VERSION>", "v1.62.0", "figee"),
    ("image figee", JENKINS, "image 'mcr.microsoft.com/playwright:v<PLAYWRIGHT_VERSION>",
     "image 'mcr.microsoft.com/playwright:v1.62.0", "figee"),
    ("BASE_URL vaut null", JENKINS, "    API_TOKEN = credentials",
     '    BASE_URL  = "${env.BASE_URL}"\n    API_TOKEN = credentials', "BASE_URL redefinie"),
    ("BASE_URL vaut son nom", GITLAB, "  before_script:",
     '  variables:\n    BASE_URL: "$BASE_URL"\n  before_script:', "BASE_URL redefinie"),
]
for _name in (GITHUB, GITLAB, JENKINS):
    _is = "=" if _name == JENKINS else ": "
    FAULTS += [
        ("quarantaine jamais lancee", _name, RUN, "", "jamais lances"),
        ("quarantaine vide en echec", _name, RUN, '--grep "@quarantine"', "quand elle est vide"),
        ("quarantaine non exclue", _name, '--grep-invert "@quarantine"', "", "n'exclut pas"),
        ("rapport ecrase", _name, "FILE%squarantine-junit.xml" % _is, "FILE%sjunit.xml" % _is,
         "ecrase"),
        ("rapport HTML ecrase", _name, "DIR%squarantine-report" % _is, "DIR%splaywright-report" % _is,
         "ecrase"),
    ]


def main():
    templates, workflows = load()
    bad = []
    found = verdict(templates, workflows)
    if found:
        bad.append("les modeles livres sont accuses : %s" % found)
    # Le modele a le droit d'etre en avance sur le depot.
    ahead = dict(templates)
    ahead[GITHUB] = ahead[GITHUB].replace(ACTION, "actions/checkout@v99").replace(
        NODE, "node-version: 98")
    if verdict(ahead, workflows):
        bad.append("un modele en avance sur le depot est accuse")
    if not verdict(templates, []):
        bad.append("un depot sans workflow lisible passe au vert")
    for name, target, before, after, expected in FAULTS:
        if before not in templates[target]:
            bad.append("%s (%s) : texte a remplacer introuvable" % (name, target))
            continue
        broken = dict(templates)
        broken[target] = broken[target].replace(before, after)
        found = verdict(broken, workflows)
        if len(found) != 1 or expected not in found[0] or target not in found[0]:
            bad.append("%s (%s) : attendu un constat « %s », obtenu %s"
                       % (name, target, expected, found))
    for b in bad:
        print("  ECHEC : %s" % b)
    print("selfcheck_ci_templates : %d defaut(s) injecte(s), %d ecart(s)" % (len(FAULTS), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

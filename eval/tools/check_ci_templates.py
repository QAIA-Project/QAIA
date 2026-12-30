#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Echoue si les modeles de CI livres par `automate` prennent du retard ou perdent une promesse.

Dependabot met a jour `.github/workflows/`, jamais les modeles de `plugins/` : le 2026-12-30 le
depot etait en `checkout@v7` et livrait encore `checkout@v4` et Node 20 (#169). Les trois modeles
avaient aussi diverge entre eux : deux excluaient la quarantaine sans jamais la lancer (#168).

  - GitHub : chaque action et Node sont au moins a la version majeure utilisee par le depot, donc
    une PR Dependabot qui change de majeure rougit ici tant que le modele n'a pas suivi ;
  - GitHub : `permissions:` vaut exactement `contents: read` (#170) ;
  - les trois : la quarantaine est exclue du passage bloquant, puis lancee sans bloquer, verte
    quand elle est vide, et publiee sous ses propres noms de fichiers ;
  - GitHub : le passage `api` et le passage navigateur ne partagent aucun fichier de rapport ni
    dossier de traces, et tous sont publies : sinon le second efface les resultats du premier ;
  - GitLab, Jenkins : l'image n'a pas de version figee, `automate` la tire du lockfile ;
  - GitLab, Jenkins : une variable absente ne devient pas un texte (« null », #171).

Lecture de texte, pas d'execution : ce controle ne prouve pas qu'un modele tourne. Il ne connait
pas non plus le calendrier de Node : il compare au depot, qui doit lui-meme etre tenu a jour.

Run: python eval/tools/check_ci_templates.py     Exit 0 si tout tient, 1 sinon.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEMPLATES = os.path.join(ROOT, "plugins", "qaia-playwright", "skills", "automate", "templates")
GITHUB, GITLAB, JENKINS = "github-actions.yml", "gitlab-ci.yml", "Jenkinsfile"

PINNED = re.compile(r"uses:\s*([\w.-]+/[\w./-]+)@[0-9a-f]{40}\s*#\s*v(\d+)")
TAGGED = re.compile(r"uses:\s*([\w.-]+/[\w./-]+)@(\S+)")
NODE = re.compile(r"node-version:\s*['\"]?(\d+)")
NON_BLOCKING = {
    GITHUB: r"continue-on-error:\s*true",
    GITLAB: r"allow_failure:\s*true",
    JENKINS: r"catchError\(buildResult:\s*'SUCCESS'",
}
# Ce qui publie le rapport de quarantaine, par opposition a la variable qui le nomme.
PUBLISHED = {
    GITHUB: r"^\s*tests/quarantine-junit\.xml\s*$",
    GITLAB: r"junit:\s*tests/quarantine-junit\.xml",
    JENKINS: r"junit testResults:\s*'tests/quarantine-junit\.xml'[^)]*?skipMarkingBuildUnstable:\s*true",
}


def code(text):
    """Le modele sans ses lignes de commentaire : elles citent ce qu'il ne faut pas ecrire."""
    return "\n".join(l for l in text.splitlines() if not re.match(r"\s*(#|//)", l))


def blocking_reports(github):
    """Fichiers ecrits par chaque passage bloquant du modele GitHub, valeurs par defaut comprises."""
    runs = []
    for step in re.split(r"^\s*- (?=name:|run:|uses:)", github, flags=re.M):
        if "playwright test" not in step or '--grep "@quarantine"' in step:
            continue
        found = [re.search(p, step) for p in (r"PLAYWRIGHT_JUNIT_OUTPUT_FILE:\s*(\S+)",
                                              r"PLAYWRIGHT_HTML_OUTPUT_DIR:\s*(\S+)",
                                              r"--output=(\S+)")]
        runs.append([m.group(1) if m else default for m, default in
                     zip(found, ("junit.xml", "playwright-report", "test-results"))])
    return runs


def verdict(templates, workflows):
    """`templates` : {nom: texte} ; `workflows` : textes du depot. Rend la liste des constats."""
    out = []
    repo = "\n".join(code(w) for w in workflows)
    ours = {}
    for action, major in PINNED.findall(repo):
        ours[action] = max(int(major), ours.get(action, 0))
    node = max([int(v) for v in NODE.findall(repo)] or [0])
    if not ours or not node:
        return ["aucune action ou version de Node lue dans .github/workflows : perimetre casse"]

    github = code(templates[GITHUB])
    used = TAGGED.findall(github)
    if not used:
        out.append("%s : aucune action lue" % GITHUB)
    for action, ref in used:
        major = re.match(r"v(\d+)", ref)
        if action not in ours:
            out.append("%s : %s n'est pas utilisee par le depot, rien ne la surveille"
                       % (GITHUB, action))
        elif not major or int(major.group(1)) < ours[action]:
            out.append("%s : %s@%s, le depot est en v%d" % (GITHUB, action, ref, ours[action]))
    versions = [int(v) for v in NODE.findall(github)]
    if not versions or min(versions) < node:
        out.append("%s : Node %s, le depot est en %d" % (GITHUB, versions or "absent", node))
    blocks = re.findall(r"^\s*permissions:.*(?:\n[ \t]+[\w-]+:[ \t]*\w+[ \t]*$)*", github, re.M)
    if [b.split() for b in blocks] != [["permissions:", "contents:", "read"]]:
        out.append("%s : `permissions:` doit valoir exactement `contents: read`" % GITHUB)

    written = [path for run in blocking_reports(github) for path in run]
    for path in sorted(set(written)):
        if written.count(path) > 1:
            out.append("%s : %s est ecrit par deux passages bloquants, le second efface le premier"
                       % (GITHUB, path))
        if not re.search(r"^\s*tests/%s/?\s*$" % re.escape(path), github, re.M):
            out.append("%s : %s n'est pas publie" % (GITHUB, path))

    for name in (GITHUB, GITLAB, JENKINS):
        text = code(templates[name])
        if '--grep-invert "@quarantine"' not in text:
            out.append("%s : le passage bloquant n'exclut pas @quarantine" % name)
        runs = [l for l in text.splitlines() if '--grep "@quarantine"' in l]
        if not runs:
            out.append("%s : les tests @quarantine ne sont jamais lances" % name)
            continue
        if not all("--pass-with-no-tests" in l for l in runs):
            out.append("%s : la quarantaine echoue quand elle est vide" % name)
        if not re.search(NON_BLOCKING[name], text):
            out.append("%s : la quarantaine est bloquante" % name)
        if not re.search(r"PLAYWRIGHT_JUNIT_OUTPUT_FILE[:=]\s*quarantine-junit\.xml", text) \
                or not re.search(r"PLAYWRIGHT_HTML_OUTPUT_DIR[:=]\s*quarantine-report", text):
            out.append("%s : la quarantaine ecrase les rapports du passage bloquant" % name)
        if not re.search(PUBLISHED[name], text, re.M):
            out.append("%s : le rapport de quarantaine n'est pas publie" % name)

    for name in (GITLAB, JENKINS):
        text = code(templates[name])
        tags = re.findall(r"mcr\.microsoft\.com/playwright:([^\s']+)", text)
        if not tags or any("<PLAYWRIGHT_VERSION>" not in t for t in tags):
            out.append("%s : version de l'image figee ou absente : %s" % (name, tags))
        for var in re.findall(r'(\w+)\s*[:=]\s*"\$\{?(?:env\.)?\1\}?"', text):
            out.append("%s : %s redefinie par elle-meme, absente elle devient un texte"
                       % (name, var))
    return out


def read(path):
    return io.open(path, encoding="utf-8").read()


def load():
    return ({n: read(os.path.join(TEMPLATES, n)) for n in (GITHUB, GITLAB, JENKINS)},
            [read(p) for p in sorted(glob.glob(os.path.join(ROOT, ".github/workflows/*.yml")))])


def main():
    findings = verdict(*load())
    for f in findings:
        print("  ECHEC : %s" % f)
    print("check_ci_templates : 3 modele(s), %d constat(s)" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""`judge` n'execute rien sans accord : garde de ce que sa page pre-approuve.

`selfcheck_false_verdicts.py` prouve que `automation_score.py` ne lance la suite que sur
`--run-cmd`. Il reste l'autre porte : ce que le frontmatter autorise SANS question. Trois regles.

  1. seuls Read, Glob et les deux scoreurs de lecture y figurent, chemin complet a l'appui ;
  2. ces deux scoreurs ne savent ni lancer un programme, ni ecrire un fichier, ni ouvrir le
     reseau : verifie sur leur arbre syntaxique, pas sur leur documentation ;
  3. la commande que la page donne pour `automation_score.py` ne contient pas `--run-cmd`.

La regle 2 a trouve un defaut a sa premiere execution : `spec_suite_drift.py --json <chemin>`
ecrivait ou on voulait, sous une permission annoncee « lecture seule ».

Run: python eval/tools/selfcheck_judge_read_only.py
"""
import ast
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.join(os.path.dirname(os.path.dirname(HERE)), "plugins", "qaia-score")
READERS = ("structural_score.py", "spec_suite_drift.py")
ALLOWED = {"Read", "Glob"} | {
    'Bash(%s "${CLAUDE_PLUGIN_ROOT}/scripts/%s" *)' % (py, s)
    for py in ("python", "python3") for s in READERS}
SHARED = ("js_source.py",)          # importe par un lecteur : tenu a la meme regle que lui
MODULES = {"js_source","argparse", "glob", "io", "json", "os", "re", "sys", "yaml", "__future__", "collections"}
OS_CALLS = {"path", "walk", "listdir", "sep", "linesep", "getcwd"}
BUILTINS = {"exec", "eval", "compile", "__import__"}


def read(*parts):
    return io.open(os.path.join(PLUGIN, *parts), encoding="utf-8").read()


def permission_faults(page):
    m = re.search(r"^allowed-tools:\s*(.+)$", page.split("\n---", 1)[0], re.M)
    if not m:
        return ["le frontmatter ne declare pas allowed-tools"]
    tools = [t.strip() for t in re.split(r",\s*(?![^()]*\))", m.group(1))]
    return ["pre-approuve sans question : " + t for t in tools if t not in ALLOWED]


def writer_faults(source):
    """Ce qui, dans un scoreur, ferait plus que lire."""
    out = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [node.module] if isinstance(node, ast.ImportFrom) else [a.name for a in node.names]
            out += ["importe " + n for n in names if n.split(".")[0] not in MODULES]
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id == "os" and node.attr not in OS_CALLS:
                out.append("utilise os." + node.attr)
        elif isinstance(node, ast.Call):
            name = getattr(node.func, "id", getattr(node.func, "attr", ""))
            if name in BUILTINS and isinstance(node.func, ast.Name):
                out.append("appelle " + name)
            if name == "open":
                mode = node.args[1] if len(node.args) > 1 else next(
                    (k.value for k in node.keywords if k.arg == "mode"), None)
                if mode is not None and getattr(mode, "value", None) not in ("r", "rb"):
                    out.append("ouvre un fichier autrement qu'en lecture (ligne %d)" % node.lineno)
    return out


def command_faults(page):
    blocks = re.findall(r"```bash\n(.*?)```", page, re.S)
    runs = [b for b in blocks if "automation_score.py" in b]
    if not runs:
        return ["la page ne donne plus de commande pour automation_score.py"]
    return ["la commande par defaut execute la suite" for b in runs if "--run-cmd" in b]


def main():
    skill = read("skills", "judge", "SKILL.md")
    page = read("skills", "judge", "references", "scoring-automation.md")
    faults = permission_faults(skill) + command_faults(page)
    for name in READERS + SHARED:
        faults += ["%s %s" % (name, f) for f in writer_faults(read("scripts", name))]

    # Contre-epreuve : chaque regle doit voir la faute qu'elle garde.
    for extra in ("Bash(python *)", "Write", 'Bash(python "${CLAUDE_PLUGIN_ROOT}/scripts/automation_score.py" *)'):
        if not permission_faults(skill.replace("allowed-tools: Read,", "allowed-tools: Read, %s," % extra)):
            faults.append("CONTRE-EPREUVE : %s pre-approuve passerait inapercu" % extra)
    for code in ("import subprocess", "import os\nos.system('x')", "open('x', 'w')",
                 "import io\nio.open('x', mode='a')", "eval('1')", "from urllib import request"):
        if not writer_faults(code):
            faults.append("CONTRE-EPREUVE : %r passerait inapercu" % code)
    if not command_faults("```bash\npython automation_score.py --run-cmd x\n```"):
        faults.append("CONTRE-EPREUVE : --run-cmd par defaut passerait inapercu")

    for f in faults:
        print("::error::judge : " + f)
    if not faults:
        print("OK: judge ne pre-approuve que la lecture, et ses deux scoreurs ne font que lire.")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())

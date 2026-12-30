#!/usr/bin/env python3
"""Refuse, dans les pages livrees, trois fautes qui changent ce que le modele ou le lecteur fait.

Trouve le 2026-12-30 (#165, #166) :
  1. une note inseree au milieu d'une phrase. « it is / not a specification to re-implement »
     etait coupee en deux dans la page qui interdit justement de refaire le calcul ;
  2. « the plugin ships no code », sous une page qui demande de lancer le scoreur livre ;
  3. un lien Markdown dans un bloc de commande : copiee telle quelle, la ligne echoue.
Et ce que la correction de 3 suppose : un script cite par `${CLAUDE_PLUGIN_ROOT}/scripts/` existe.

Run: python eval/tools/check_shipped_pages.py
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPTS = os.path.join(ROOT, "plugins", "qaia-score", "scripts")


def faults(text):
    """[(ligne, faute)] d'une page."""
    out, fence, last, quoted = [], False, "", False
    for n, line in enumerate(text.split("\n"), 1):
        bare = line.strip()
        for script in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/scripts/([\w.-]+\.py)", line):
            if not os.path.isfile(os.path.join(SCRIPTS, script)):
                out.append((n, "cite un script que qaia-score ne livre pas : " + script))
        if bare.startswith("```"):
            fence, last = not fence, ""
            continue
        if fence:
            if re.search(r"\]\(https?://", line):
                out.append((n, "lien Markdown dans un bloc de commande"))
            continue
        if re.search(r"ships\s+no\s+code", last + " " + bare) and not re.search(r"ships\s+no\s+code", last):
            out.append((n, "dit que le plugin ne livre pas de code"))
        if bare.startswith(">"):
            # Un titre finit sans ponctuation ; une phrase qui finit sur un mot n'est pas finie.
            if not quoted and re.search(r"[\w,;]$", last) and not last.startswith("#"):
                out.append((n, "note inseree au milieu d'une phrase"))
            quoted = True
        elif bare:
            quoted = False
            last = bare
    return out


def pages():
    yield os.path.join(ROOT, "docs", "OUTPUT-CONTRACT.md")
    for dirpath, _dirs, files in os.walk(os.path.join(ROOT, "plugins")):
        for name in sorted(files):
            if name.endswith(".md"):
                yield os.path.join(dirpath, name)


# (texte, nombre de fautes attendu) -- chaque regle dans les deux sens.
PROOFS = (
    ("it is\n> note\n\nnot a rule.", 1),
    ("the only dependency in anything\n\n> note\n> suite\n\n   it ships.", 1),
    ("   it is\n   > note\n   not a rule.", 1),
    ("It is a rule.\n\n> note", 0),
    ("## Un titre\n\n> note", 0),
    ("which is why the\nplugin ships no code.", 1),
    ("which is why it ships\nno code at all.", 1),
    ("QAIA ships readable code.", 0),
    ("```\npython3 [a.py](https://example.com/a.py) x\n```", 1),
    ("```\npython3 a.py x\n```\nSee [a.py](https://example.com/a.py).", 0),
    ("python \"${CLAUDE_PLUGIN_ROOT}/scripts/nowhere.py\"", 1),
    ("python \"${CLAUDE_PLUGIN_ROOT}/scripts/structural_score.py\"", 0),
)


def main():
    bad = [text for text, want in PROOFS if len(faults(text)) != want]
    if bad:
        print("BROKEN: ce controle ne voit plus, ou voit a tort, la faute de : %r" % bad)
        return 2
    found, n = [], 0
    for path in pages():
        n += 1
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        found += ["%s:%d %s" % (rel, line, what)
                  for line, what in faults(io.open(path, encoding="utf-8").read())]
    for f in found:
        print("::error::" + f)
    if not found:
        print("OK: %d page(s) livree(s) sans note coupant une phrase ni commande a lien." % n)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())

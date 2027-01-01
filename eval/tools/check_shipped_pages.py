#!/usr/bin/env python3
"""Refuse, dans les fichiers livres, quatre fautes qui changent ce que le modele ou le lecteur fait.

Trouve le 2026-12-30 (#165, #166) :
  1. une note inseree au milieu d'une phrase. « it is / not a specification to re-implement »
     etait coupee en deux dans la page qui interdit justement de refaire le calcul ;
  2. « the plugin ships no code », sous une page qui demande de lancer le scoreur livre ;
  3. un lien Markdown dans un bloc de commande : copiee telle quelle, la ligne echoue.
  4. du francais dans un produit ecrit en anglais (#167) : cinq pages entieres, le rapport et les
     messages des scoreurs. Mots-outils comptes ligne a ligne ; les commentaires du code Python
     restent en francais, la langue de travail du projet, et un cahier francais cite entre
     guillemets ou en bloc `gherkin` est une donnee.
Et ce que la correction de 3 suppose : un script cite par `${CLAUDE_PLUGIN_ROOT}/scripts/` existe.

Run: python eval/tools/check_shipped_pages.py
"""
import ast
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPTS = os.path.join(ROOT, "plugins", "qaia-score", "scripts")


FRENCH = re.compile(r"\b(?:le|la|les|des|du|une|est|sont|dans|pour|avec|qui|que|sur|pas|ne|ce|cette|aux?|et|"
                    r"ou|par|sans|aucune?|elle|il|plus|deja|déjà|été|attend|fichiers?|illisible)\b", re.I)
ENGLISH = re.compile(r"\b(?:the|of|and|is|are|to|in|that|for|with|not|it|this|an?|or|by|from|no|on|be|was)\b", re.I)
# Une citation est une donnee : code, guillemets, ou deux langues mises en regard.
CITED = re.compile(r"`[^`]*`|\"[^\"]*\"|«[^»]*»|“[^”]*”")


def is_french(line):
    line = CITED.sub(" ", line)
    found = len(FRENCH.findall(line))
    return found >= 2 and found > len(ENGLISH.findall(line))


def french_lines(text):
    """Les lignes en francais d'une page ou d'un modele, blocs `gherkin` exceptes."""
    out, book = [], False
    for n, line in enumerate(text.split("\n"), 1):
        if line.strip().startswith("```"):
            book = not book and line.strip()[3:].strip().lower() in ("gherkin", "feature")
        elif not book and is_french(line):
            out.append((n, "phrase en francais : " + line.strip()[:80]))
    return out


def french_strings(source):
    """Les textes qu'un scoreur peut afficher : son `--help` et ses chaines, pas ses commentaires."""
    tree, inner = ast.parse(source), set()
    header = ast.get_docstring(tree, clean=False)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node) is not None:
            inner.add(id(node.body[0].value))
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str) or id(node) in inner:
            continue
        # Un motif de lecture connait les mots francais d'un cahier : ce n'est pas un message.
        if node.value != header and ("\\" in node.value or "(?" in node.value):
            continue
        for k, line in enumerate(node.value.split("\n")):
            if is_french(line):
                out.append((node.lineno + k, "message en francais : " + line.strip()[:80]))
    return out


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


def shipped_files():
    """Tout fichier texte livre : les modeles de CI et les scripts comptent autant que les pages."""
    for dirpath, _dirs, files in os.walk(os.path.join(ROOT, "plugins")):
        for name in sorted(files):
            if name.endswith((".md", ".yml", ".yaml", ".js", ".ts", ".sh", ".py", "Jenkinsfile")):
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

# (fonction, texte, nombre de lignes attendu)
LANGUAGE_PROOFS = (
    (french_lines, "Le fichier est lu par la skill.\nThe file is read by the skill.", 1),
    (french_lines, "    # Lance la suite dans le navigateur\n    # Runs the suite in the browser", 1),
    (french_lines, "Write « le compte est créé » or \"la page est vide\" as the book does.", 0),
    (french_lines, "```gherkin\nAlors le compte est créé par la page\n```\nThe end.", 0),
    (french_lines, "```\nTitre : la promesse qui n'est pas tenue\n```", 1),
    (french_strings, "print('BROKEN: le fichier est illisible')", 1),
    (french_strings, "# le fichier est illisible\ndef f():\n    \"\"\"Lit le fichier de la page.\"\"\"\n", 0),
    (french_strings, "\"\"\"Lit le fichier de la page.\"\"\"\n", 1),
    (french_strings, "import re\nX = re.compile(r'\\b(le|la) page est vide\\b')", 0),
)


def main():
    bad = [text for text, want in PROOFS if len(faults(text)) != want]
    bad += [text for check, text, want in LANGUAGE_PROOFS if len(check(text)) != want]
    if bad:
        print("BROKEN: ce controle ne voit plus, ou voit a tort, la faute de : %r" % bad)
        return 2
    found, n = [], 0
    for path in [os.path.join(ROOT, "docs", "OUTPUT-CONTRACT.md")] + list(shipped_files()):
        n += 1
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        with io.open(path, encoding="utf-8") as fh:
            text = fh.read()
        seen = french_strings(text) if path.endswith(".py") else french_lines(text)
        if path.endswith(".md"):
            seen += faults(text)
        found += ["%s:%d %s" % (rel, line, what) for line, what in sorted(seen)]
    for f in found:
        print("::error::" + f)
    if not found:
        print("OK: %d fichier(s) livre(s), en anglais, sans note coupant une phrase ni commande a lien." % n)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())

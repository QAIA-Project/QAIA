#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Echoue quand un texte public presente comme a faire ce que la feuille de route dit fait.

## Pourquoi ce fichier existe

Le cout de `generate` a ete remesure le 2026-12-30 et #96 fermee. Six textes publics disaient
encore « not re-measured yet (#96) », « roughly three times the token cost », « Pay the 3x » (#135) :
le chiffre perime etait ecrit partout, sa mise a jour a un seul endroit.

## Les trois regles, par paragraphe

1. Une mesure annoncee en attente cite une issue.
2. Une issue citee dans un paragraphe d'attente n'est pas close. L'etat est lu dans
   `docs/ROADMAP.md` (l'entree de l'issue porte « **Fait ») : aucun appel reseau.
3. Le facteur de juillet (2,9 ou « trois fois ») est date de juillet dans le meme paragraphe.

Ce qui n'est PAS verifie : une issue fermee sur GitHub que la feuille de route n'a pas encore
marquee « Fait », et une attente formulee avec d'autres mots que ceux de `PENDING`.

Run: python eval/tools/check_public_claims.py
Exit 0 conforme, 1 affirmation perimee, 2 perimetre casse.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PUBLIC = ("README.md", "README.fr.md", "site/*.html", "site/llms.txt",
          "docs/outreach/article-*.md")

PENDING = re.compile(
    r"\b(?:not|never)\s+(?:yet\s+)?(?:been\s+)?(?:yet\s+)?re-?measured|\bnot\s+been\s+re-?measured"
    r"|\b(?:pas|jamais)\s+(?:encore\s+)?(?:été\s+)?remesuré|\bn'ont\s+pas\s+encore\s+été\s+remesuré"
    r"|\bstill\s+(?:open|to\s+(?:do|be\s+\w+))\b|\b(?:reste|restent)\s+(?:ouverte?s?|à\s+(?:faire|mesurer))\b",
    re.I)
ISSUE = re.compile(r"(?<![\w&/])#(\d{1,4})\b(?![0-9a-fA-F])|QAIA-Project/QAIA/issues/(\d+)")
JULY_FACTOR = re.compile(r"\b2[.,]9\s*(?:×|x\b|times|fois)"
                         r"|(?<![\w.,])3\s?×|\b(?:three\s+times|triple|trois\s+fois)\b[^.]*\b(?:tokens?|cost|coût)",
                         re.I)
JULY = re.compile(r"\bJuly\b|\bjuillet\b|2026-07", re.I)
# Fin de paragraphe : ligne vide, puce Markdown, ou fermeture d'un bloc HTML.
BREAK = re.compile(r"\n\s*\n|\n(?=\s*[-*]\s)|</(?:p|li|h[1-6]|td|div|title)>|(?=<style)|</style>")


def done_issues(roadmap):
    """Les issues dont l'entree de liste porte « **Fait »."""
    done = set()
    for item in re.split(r"\n(?=\s*(?:\d+\.|-)\s)|\n\s*\n", roadmap):
        if re.search(r"\*\*Fait\b", item):
            done.update(re.findall(r"#(\d+)", item.split("**Fait")[0]))
    return done


def problems(text, done):
    out = []
    text = re.sub(r"<style.*?</style>|<script.*?</script>",
                  lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    at = 0
    for part in BREAK.split(text):
        start = text.index(part, at)
        at = start + len(part)
        line = text.count("\n", 0, start + len(part) - len(part.lstrip())) + 1
        flat = re.sub(r"\s+", " ", re.sub(r"</?(?:strong|em|code|b|i)>", "", part))
        pending = PENDING.search(flat)
        if pending:
            cited = [a or b for a, b in ISSUE.findall(flat)]
            closed = sorted(set(cited) & done, key=int)
            if closed:
                out.append((line, "« %s » alors que #%s est faite (docs/ROADMAP.md)"
                            % (pending.group(0), ", #".join(closed))))
            elif not cited:
                out.append((line, "« %s » sans issue qui le suive" % pending.group(0)))
        factor = JULY_FACTOR.search(flat)
        if factor and not JULY.search(flat):
            out.append((line, "« %s » est le facteur de juillet 2026, donne sans sa date"
                        % factor.group(0)[:60]))
    return out


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    done = done_issues(io.open(os.path.join(ROOT, "docs", "ROADMAP.md"), encoding="utf-8").read())
    if not done:
        print("BROKEN: aucune issue « Fait » lue dans docs/ROADMAP.md")
        return 2
    bad = read = 0
    for pattern in PUBLIC:
        paths = sorted(glob.glob(os.path.join(ROOT, pattern)))
        if not paths:
            print("BROKEN: aucun fichier pour %s" % pattern)
            return 2
        for path in paths:
            read += 1
            for line, why in problems(io.open(path, encoding="utf-8").read(), done):
                bad += 1
                print("%s:%d  %s" % (os.path.relpath(path, ROOT), line, why))
    if bad:
        print("\n%d affirmation(s) perimee(s) dans un texte public." % bad)
        return 1
    print("OK: %d texte(s) public(s), aucune mesure faite n'y est annoncee en attente "
          "(%d issue(s) faites connues)." % (read, len(done)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

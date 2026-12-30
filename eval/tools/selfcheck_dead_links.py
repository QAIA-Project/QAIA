#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eprouve la detection des liens morts de `check_repo_structure.py` dans les deux sens (#186).

Run: python eval/tools/selfcheck_dead_links.py
Exit 0 tous les cas conformes, 1 au moins un cas diverge.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import check_repo_structure as c  # noqa: E402

GUIDE = "# Guide\n\n## 2. État — à faire\n\n## Doublon\n\n## Doublon\n\n```\n# pas un titre\n```\n"
MAIN = "https://github.com/QAIA-Project/QAIA/blob/main/"
# (mort ?, lien)
CASES = [
    (False, "[a](guide.md)"),
    (False, "[a](../docs/guide.md#guide)"),
    (False, "[a](guide.md#2-état--à-faire)"),
    (False, "[a](guide.md#doublon-1)"),
    (False, "[a](" + MAIN + "docs/guide.md#doublon)"),
    (False, "[a](https://example.org/absent)"),
    (False, "`[a](absent.md)`"),
    (False, "```\n[a](absent.md)\n```"),
    (False, "[a](#ici)\n\n# Ici"),
    (True, "[a](absent.md)"),
    (True, "[a](guide.md#absent)"),
    (True, "[a](guide.md#doublon-2)"),
    (True, "[a](guide.md#pas-un-titre)"),
    (True, "[a](" + MAIN + "docs/absent.md)"),
    (True, "[a](#absent)"),
    (True, '<a href="absent.html">a</a>'),
]


def main():
    bad = 0
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, "docs"))
        with open(os.path.join(root, "docs", "guide.md"), "w", encoding="utf-8") as fh:
            fh.write(GUIDE)
        for dead, text in CASES:
            with open(os.path.join(root, "docs", "page.md"), "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
            if bool(c.dead_links(root, ["docs/page.md"])) != dead:
                bad += 1
                print("  ECHEC : %r devrait etre %s" % (text, "mort" if dead else "vivant"))
    print("selfcheck_dead_links : %d cas, %d ecart(s)" % (len(CASES), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

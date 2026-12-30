#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Les cahiers livres dans `examples/` suivent les conventions que le produit applique aux autres.

Trois cahiers avaient des scenarios sans etiquette de technique, ou avec deux (#185, 2026-12-30). Le
scoreur le signale sans rien retirer a la note, donc aucune porte ne le voyait.

Run: python eval/tools/check_example_books.py
Exit 0 tout est conforme, 1 sinon.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import structural_score  # noqa: E402

TAG_FINDINGS = ("technique tag count", "missing priority tag")


def problems(path):
    row = structural_score.score_feature(path, profile="qaia")
    out = [f for f in row["findings"] if f.startswith(TAG_FINDINGS)]
    if row["gate"] != "PASS":
        out.append("porte %s (%s)" % (row["gate"], row["gateReason"]))
    return out


def stale_copies(path):
    """Une copie sous `export/` qui differe de sa source est notee en plus d'elle."""
    copy = os.path.join(os.path.dirname(path), "export", os.path.basename(path))
    if not os.path.isfile(copy):
        return []
    with open(path, encoding="utf-8") as a, open(copy, encoding="utf-8") as b:
        return [] if a.read() == b.read() else ["sa copie sous export/ a derive"]


def main():
    books = []
    for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, "examples")):
        dirnames[:] = [d for d in dirnames if d not in ("node_modules", "export")]
        books += [os.path.join(dirpath, f) for f in filenames if f.endswith(".feature")]
    if not books:
        print("::error::aucun cahier sous examples/ -- le perimetre est casse")
        return 1
    bad = 0
    for path in sorted(books):
        for p in problems(path) + stale_copies(path):
            bad += 1
            print("  ECHEC : %s : %s" % (os.path.relpath(path, ROOT), p))
    print("check_example_books : %d cahier(s), %d ecart(s)" % (len(books), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

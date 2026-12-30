#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Selfcheck de check_oracle_library.py : chaque faute injectee dans library.md doit etre vue (#172).

Les trois premieres sont celles que la page portait jusqu'au 2026-12-30.

Run: python eval/tools/selfcheck_oracle_library.py
"""
import contextlib
import io
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_oracle_library as C  # noqa: E402

os.chdir(os.path.dirname(os.path.dirname(HERE)))
PAGE = io.open(C.LIB, encoding="utf-8").read()

# (libelle, avant, apres, ce que le constat doit nommer)
FAULTS = [
    ("un numero tout a zero classe parmi les cles fausses",
     "`0000 0000 0000 0001`", "`0000 0000 0000 0000`", "0000 0000 0000 0000"),
    ("429 rattache a la RFC 9110", "; `429` is RFC 6585)", ")", "RFC 6585"),
    ("UK simplement invalide", "**Invalid:** `ZB`", "**Invalid:** `UK`", "UK"),
    ("XX simplement invalide", "**Invalid:** `ZB`", "**Invalid:** `XX`", "XX"),
    ("un code assigne classe invalide", "**Invalid:** `ZB`", "**Invalid:** `GB`", "GB"),
    ("une cle fausse dans les numeros valides",
     "`4111 1111 1111 1111`", "`4111 1111 1111 1113`", "4111 1111 1111 1113"),
    ("un numero sans reseau dans les numeros valides",
     "`4111 1111 1111 1111`", "`0000 0000 0000 0000`", "0000 0000 0000 0000"),
    ("un numero Visa dit refuse par son prefixe",
     "prefix only:** `0000 0000 0000 0000`", "prefix only:** `4111 1111 1111 1111`",
     "4111 1111 1111 1111"),
    ("la section du prefixe a disparu", "**Luhn-valid, refused by prefix only:**", "", "prefixe"),
]


def verdict(text):
    fd, path = tempfile.mkstemp(suffix=".md")
    os.close(fd)
    out = io.StringIO()
    kept, C.LIB = C.LIB, path
    try:
        io.open(path, "w", encoding="utf-8").write(text)
        with contextlib.redirect_stdout(out):
            code = C.main()
    finally:
        C.LIB = kept
        os.remove(path)
    return code, out.getvalue()


def main():
    faults = []
    code, out = verdict(PAGE)
    if code != 0:
        faults.append("la page livree est accusee a tort :\n" + out)
    for label, before, after, named in FAULTS:
        if before not in PAGE:
            faults.append("motif introuvable dans library.md : " + label)
            continue
        code, out = verdict(PAGE.replace(before, after, 1))
        if code != 1 or named not in out:
            faults.append("passe inapercu : " + label)
    for f in faults:
        print("::error::" + f)
    if not faults:
        print("OK: %d fautes injectees dans library.md, toutes vues ; la page livree passe." % len(FAULTS))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())

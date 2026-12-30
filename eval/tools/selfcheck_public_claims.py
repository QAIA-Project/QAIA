#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exerce `check_public_claims.py` dans les deux sens. Les cas rouges marques « reel » sont les
phrases que les pages publiaient le 2026-12-30.

Run: python eval/tools/selfcheck_public_claims.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_public_claims import done_issues, problems  # noqa: E402

ROADMAP = """1. ~~**#96** — le coût.~~ **Fait** : mesuré.
2. **#97** — la langue de sortie, après un premier pilote.
3. **#111** — la mesure. **Fait le 2026-12-30**, la suite est dans #89.
"""
LINK = '<a href="https://github.com/QAIA-Project/QAIA/issues/96">#96</a>'

# (nom, texte, nombre de constats attendu)
CASES = [
    ("reel-readme", "It costs ~2.9× a direct prompt (measured in July 2026; not yet re-measured —\n"
     "[#96](https://github.com/QAIA-Project/QAIA/issues/96)).", 1),
    ("reel-readme-fr", "les skills fusionnées n'ont pas\nencore été remesurées ([#96](x)).", 1),
    ("reel-accueil", "<li><strong>its cost has not been re-measured yet</strong> (%s).</li>" % LINK, 1),
    ("reel-accueil-facteur", "<p><em>verifiability, at roughly three times the token cost.</em></p>", 1),
    ("reel-comparatif", "<p>Pay the 3× when someone will ask why.</p>", 1),
    ("reel-article", "(measured in July 2026, before the merge; not re-measured since)", 1),
    ("deux-paragraphes", "In July 2026 it was slow.\n\nIt costs 2.9× more.", 1),
    ("issue-ouverte", "The output language is not yet re-measured (#97).", 0),
    ("historique-date", "The July 2026 benchmark had measured ~2.9×.", 0),
    ("mesure-faite", "Re-measured on 2026-12-30 (#96): about 1.6×.", 0),
    ("couleur-css", "<style>a{color:#961}</style><p>One option is still open (#97).</p>", 0),
    ("trois-fois-autre-sens", "The guardrail caught me three times in one week.", 0),
]


def main():
    done = done_issues(ROADMAP)
    bad = [] if done == {"96", "111"} else ["issues faites lues : %s" % sorted(done)]
    for name, text, expected in CASES:
        got = problems(text, done)
        if len(got) != expected:
            bad.append("%s : %d constat(s) attendu(s), %d obtenu(s) %s"
                       % (name, expected, len(got), got))
    for line in bad:
        print("RATE  %s" % line)
    if bad:
        return 1
    print("OK: %d cas, dans les deux sens." % len(CASES))
    return 0


if __name__ == "__main__":
    sys.exit(main())

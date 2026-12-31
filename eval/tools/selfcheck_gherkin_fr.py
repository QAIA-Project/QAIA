#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Eprouve la lecture du Gherkin francais, mot-cle par mot-cle puis sur six cahiers.

Jusqu'au 2026-12-30 un seul cahier francais existait dans le depot, et il n'employait ni `Lorsque`
ni `Étant donné` : les deux etaient ignores sans que rien ne le montre. La liste ci-dessous est
celle de Gherkin (`gherkin-languages.json`, paquet @cucumber/gherkin 43.1.2, langue `fr`).

Les cahiers vivent dans `eval/gherkin-conformance/fr/`. Trois doivent passer, trois etre pris en
defaut : une lecture qui accepte tout serait aussi inutile qu'une lecture qui ignore tout.

Run: python eval/tools/selfcheck_gherkin_fr.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import structural_score as S  # noqa: E402

BOOKS = os.path.join(os.path.dirname(HERE), "gherkin-conformance", "fr")
KEYWORDS = {
    "given": ["Soit ", "Sachant que ", "Sachant qu'", "Sachant ", "Etant donné que ",
              "Etant donné qu'", "Etant donné ", "Etant donnée ", "Etant donnés ",
              "Etant données ", "Étant donné que ", "Étant donné qu'", "Étant donné ",
              "Étant donnée ", "Étant donnés ", "Étant données "],
    "when": ["Quand ", "Lorsque ", "Lorsqu'"],
    "then": ["Alors ", "Donc "],
    "and": ["Et que ", "Et qu'", "Et ", "Mais que ", "Mais qu'", "Mais "],
}
# fichier : scenarios, cas, porte, completude sur 30, penalite de doublon, constat attendu
EXPECTED = {
    "1-complet.feature": (4, 5, "PASS", 30.0, 0, None),
    "2-refus-et-etats.feature": (3, 3, "PASS", 30.0, 0, None),
    "3-flou.feature": (1, 1, "FAIL", 0.0, 0, "vague"),
    "4-sans-resultat.feature": (1, 1, "FAIL", 0.0, 0, "no expected result"),
    "5-copie-conforme.feature": (2, 2, "PASS", 30.0, 6, "duplicate group"),
    "6-variantes.feature": (2, 2, "PASS", 30.0, 0, None),
}
# Un etat constate est un resultat attendu ; un jugement ne l'est pas.
STATES = ["la réservation est refusée", "les comptes ont été créés", "le créneau n'est plus proposé",
          "un message apparaît", "le panier est vide", "l'accès est interdit",
          "le bouton est grisé", "la case est grisée", "les boutons sont grisés",
          "les options sont grisées", "the button is greyed out", "the button is grayed out",
          "the booking is refused", "the slot is no longer offered", "the loan is <status>"]
NOT_STATES = ["l'écran est joli", "tout est correct", "le système fonctionne",
              "la commande refusée", "le bouton grisé", "le ciel est gris", "the page is nice", "the refused order", "the <role> is happy", "I feel <mood>", "the system works for <user>", "the user is happy"]


def main():
    ko = []

    def check(label, got, want):
        if got != want:
            ko.append("%s\n    attendu %r, obtenu %r" % (label, want, got))

    for role, words in KEYWORDS.items():
        for word in words:
            steps = S.parse_scenarios("Scénario: a\n  %sil pleut\n" % word)[0]["steps"]
            check("mot-cle %r lu" % word, [(S.step_role(k), t) for k, t in steps],
                  [(role, "il pleut")])
    for t in STATES:
        check("etat reconnu : " + t, bool(S.ASSERT_RE.search(t)), True)
    for t in NOT_STATES:
        check("pas un etat : " + t, bool(S.ASSERT_RE.search(t)), False)

    check("cahiers presents", sorted(os.listdir(BOOKS)), sorted(EXPECTED))
    for name, (scen, cases, gate, completeness, redundancy, finding) in sorted(EXPECTED.items()):
        r = S.score_feature(os.path.join(BOOKS, name))
        check(name, (r["scenarios"], r["executableCases"], r["gate"], r["completeness"],
                     r["penalties"]["redundancy"]), (scen, cases, gate, completeness, redundancy))
        check(name + " : constat", [f for f in r["findings"] if not finding or finding not in f], [])
        check(name + " : constat present", bool(r["findings"]), bool(finding))

    if ko:
        print("GHERKIN FRANCAIS MAL LU -- %d cas.\n" % len(ko))
        for k in ko:
            print("  " + k)
        return 1
    print("OK: %d mots-cles francais et %d cahiers lus comme prevu."
          % (sum(len(w) for w in KEYWORDS.values()), len(EXPECTED)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

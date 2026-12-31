#!/usr/bin/env python3
"""Prove validate_manifest.py enforces the `design.byLevel` rules of contract 1.1.

## Pourquoi ce fichier existe

`design.byLevel` (contrat 1.1, [ADR 0008](docs/adr/0008-test-level-is-a-design-property.md)) est
optionnel mais tout-ou-rien : cles fermees `e2e` / `api`, somme egale a `design.scenarios.total`.
Un `byLevel` partiel ou incoherent enoncerait une couverture par niveau que personne n'a etablie,
ce qui est pire que son absence.

Ces regles ont ete verifiees le jour de leur ecriture -- **dans une sonde de session, jamais
retenue**. Une campagne mutation du 2026-08-11 a du fabriquer cette sonde a la volee pour pouvoir
muter le validateur, et c'est ce qui a rendu le trou visible : la regle etait appliquee par le
code et prouvee par rien de durable. La regle 4bis du contrat partage dit exactement cela --
*une mesure citee pointe une sortie brute conservee*. Une verification qui ne vit que dans une
transcription de session n'est pas une verification.

Quatre cas, dont deux qui doivent PASSER : un controle qui refuserait tout serait inutilisable.

Run: python eval/tools/selfcheck_manifest_bylevel.py
Exit 0 conforme, 1 le validateur n'applique pas ce que le contrat annonce.
"""
import contextlib
import copy
import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import validate_manifest as V

BASE = {
    "scenarios": {"total": 22, "byPriority": {"P1": 9, "P2": 8, "P3": 5},
                  "negative": 9, "smoke": 1, "outlines": 3},
    "coverage": {"acTotal": 6, "acCovered": 6, "reqNegTotal": 7, "reqNegCovered": 7,
                 "negativeRatio": 0.41},
    "confidence": {"lowConfidence": 3, "openQuestions": 2, "assumptions": 4, "simulated": 1},
    "techniques": [], "oracles": [], "knowledgeApplied": [],
}


def errors_for(by_level):
    design = copy.deepcopy(BASE)
    if by_level is not None:
        design["byLevel"] = by_level
    errors = []
    V.validate_design(design, errors)
    return errors


CASES = [
    # (libelle, byLevel, doit_etre_refuse, fragment attendu dans l'erreur)
    ("manifeste 1.0, sans byLevel", None, False, None),
    ("somme egale a scenarios.total", {"e2e": 14, "api": 8}, False, None),
    ("somme differente de scenarios.total", {"e2e": 14, "api": 7}, True, "sum is"),
    ("byLevel partiel (une seule cle)", {"e2e": 22}, True, "byLevel.api"),
    ("cle hors de la liste fermee", {"e2e": 14, "api": 8, "integration": 0}, True, "closed key set"),
    ("valeur non entiere", {"e2e": 14, "api": "8"}, True, "byLevel.api"),
    ("valeur negative", {"e2e": 24, "api": -2}, True, "byLevel.api"),
]

# La porte `structural` face a ce que `structural_score.py` rend vraiment : une etape tronquee
# plafonne a CONCERNS un cahier note 80 ou plus. Le validateur refusait ce manifeste exact.
GATES = [
    # (note, porte, doit_etre_refuse)
    (97, "PASS", False), (97, "CONCERNS", False), (97, "FAIL", True),
    (70, "CONCERNS", False), (70, "PASS", True), (40, "FAIL", False), (40, "CONCERNS", True),
]


def gate_errors(score, gate):
    errors = []
    V.validate_structural({"score": score, "max": 100, "gate": gate, "forcedStop": False,
                           "scoredBy": "qaia-score/testbook-score", "at": "2026-07-23T10:04:00Z"}, errors)
    return errors


def date_errors():
    """Une heure lue ou la date seule ; jamais une forme bancale (#210)."""
    failures = []
    for at, refused in (("2026-07-23T10:04:00Z", False), ("2026-07-23T10:04:00+02:00", False),
                        ("2026-07-23", False), ("2026-07-23T10:04", True), ("2026-07-23T", True),
                        ("23/07/2026", True), ("", True)):
        errors = []
        V.check_datetime(at, "at", errors)
        if bool(errors) != refused:
            failures.append("date %r : %s" % (at, "acceptee" if refused else "refusee"))
    return failures


def call_errors():
    """Un argument oublie ou un manifeste illisible se dit, sans trace Python (#147)."""
    failures = []
    with tempfile.TemporaryDirectory() as d:
        bad = os.path.join(d, "manifest.json")
        with open(bad, "wb") as fh:
            fh.write(b'{"note": "\xe9"}')
        for argv, code in ((["--help"], 0), (["--batch"], 2), (["--check-paths"], 2), ([bad, bad], 1)):
            out = io.StringIO()
            try:
                with contextlib.redirect_stdout(out):
                    got = V.main(list(argv))
            except Exception as exc:
                got = repr(exc)
            if got != code or (code == 1 and out.getvalue().count("FAIL") != 2):
                failures.append("appel %r : %r au lieu de %d" % (argv[:1], got, code))
    return failures


def main():
    failures = call_errors() + date_errors()
    for score, gate, must_fail in GATES:
        if bool(gate_errors(score, gate)) != must_fail:
            failures.append("structural %d / %s : %s a tort"
                            % (score, gate, "accepte" if must_fail else "refuse"))
    for label, by_level, must_fail, fragment in CASES:
        errors = errors_for(by_level)
        if must_fail and not errors:
            failures.append("%s : accepte alors que le contrat l'interdit" % label)
        elif not must_fail and errors:
            failures.append("%s : refuse alors que le contrat l'autorise -- %r" % (label, errors))
        elif must_fail and fragment and not any(fragment in e for e in errors):
            failures.append("%s : refuse, mais aucun message ne porte %r ; obtenu %r"
                            % (label, fragment, errors))

    if failures:
        print("::error::le validateur n'applique pas les regles de `design.byLevel` ou de `structural`.")
        for line in failures:
            print("  " + line)
        return 1

    print("OK: byLevel absent accepte (1.0 reste valide), somme juste acceptee, et somme fausse, "
          "cle inconnue, bloc partiel, type et signe tous refuses ; porte `structural` coherente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

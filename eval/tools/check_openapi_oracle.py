#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verifie ce que l'oracle OpenAPI affirme, sur un petit contrat ecrit en 3.0 et en 3.1 (#173, #174).

  1. **Ecritures.** Les exemples 3.0 et 3.1 sont LUS dans le tableau de `oracles/openapi.md`, puis
     evalues : les deux doivent refuser la borne et accepter la valeur suivante, ou accepter `null`.
  2. **Cas d'evaluation.** `fixtures/openapi-oracle/` porte le meme contrat dans les deux versions et
     une seule liste de reponses, `expected.json`. Lire le fichier 3.1 avec les regles de la 3.0 doit
     donner une reponse fausse, sinon le cas ne distingue rien.
  3. **Refus sans code declare.** Une seule regle, ecrite dans `api-steps.md` : le refus est teste, le
     code exact reste ouvert. Les autres pages y renvoient, et sa forme n'invente aucun code.

Aucun modele n'est appele : ceci dit que les pages et le cas sont justes, pas qu'un modele les suit.

Run: python eval/tools/check_openapi_oracle.py
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures", "openapi-oracle")
GENERATE = os.path.join(os.path.dirname(os.path.dirname(HERE)),
                        "plugins", "qaia-core", "skills", "generate")
RULE_PAGE = "references/api-steps.md"
POINTERS = ("oracles/openapi.md", "oracles/library.md", "references/01b-ingesting-an-api-spec.md",
            "references/05-grounded-oracles.md")


def page(name):
    return io.open(os.path.join(GENERATE, *name.split("/")), encoding="utf-8").read()


def accepts(schema, value, version):
    """Le sous-ensemble utile de Schema Object : type, null, enum, anyOf/oneOf, bornes."""
    v31 = version.startswith("3.1")
    if "enum" in schema and value not in schema["enum"]:
        return False  # `nullable` et `type` n'ajoutent rien a une liste fermee
    if "anyOf" in schema:
        return any(accepts(s, value, version) for s in schema["anyOf"])
    if "oneOf" in schema:
        return sum(accepts(s, value, version) for s in schema["oneOf"]) == 1
    types = schema.get("type", [])
    types = [types] if isinstance(types, str) else types
    if value is None:
        return "null" in types if v31 else schema.get("nullable") is True
    low, high = schema.get("minimum"), schema.get("maximum")
    xlow, xhigh = schema.get("exclusiveMinimum"), schema.get("exclusiveMaximum")
    if not v31:
        # 3.0 : un booleen qui qualifie la borne voisine. Un nombre n'y a pas de sens, il est ignore.
        xlow, xhigh = (low if xlow is True else None), (high if xhigh is True else None)
    return not ((low is not None and value < low) or (high is not None and value > high)
                or (xlow is not None and value <= xlow) or (xhigh is not None and value >= xhigh))


def cell_schema(row, version):
    """Le schema que la ligne du tableau donne en exemple pour une version."""
    part = row.split("3.0", 1)[-1]
    part = part.split("3.1", 1)[0] if version == "3.0" else part.partition("3.1")[2]
    schema = {}
    for key, raw in re.findall(r"`(\w+): ([^`]+)`", part):
        value = re.sub(r"\bstring\b", '"string"', raw)
        schema.setdefault(key, json.loads(value))
    return schema


def writing_faults(text):
    out = []
    for start, probes in (("| `exclusiveMinimum`", ((5, False), (6, True))),
                          ("| `null` allowed", ((None, True),))):
        row = next((l for l in text.splitlines() if l.startswith(start)), "")
        for version in ("3.0", "3.1"):
            try:
                schema = cell_schema(row, version)
            except ValueError:
                schema = {}
            if not schema:
                out.append("openapi.md : pas d'ecriture %s lisible pour %s" % (version, start))
                continue
            out += ["openapi.md : l'ecriture %s de %s donne une reponse fausse pour %r" % (version, start, v)
                    for v, want in probes if accepts(schema, v, version) is not want]
    return out


def fixture_faults(spec, expected, version=None):
    version = version or spec["openapi"]
    props = spec["components"]["schemas"]["Voucher"]["properties"]
    out = ["%s : %s = %r devrait etre %s" % (version, name, v, key)
           for key, want in (("accepted", True), ("refused", False))
           for name, values in expected[key].items() for v in values
           if accepts(props[name], v, version) is not want]
    silent = [op["operationId"] for ops in spec["paths"].values() for op in ops.values()
              if op.get("security") and not {"401", "403"} & set(op["responses"])]
    if silent != expected["refusal_code_open"]:
        out.append("%s : refus sans code declare %r, attendu %r"
                   % (version, silent, expected["refusal_code_open"]))
    return out


def row_faults(text):
    """Ce que ces lignes doivent nommer, faute de quoi un schema correct est lu a l'envers."""
    needs = (("| `security`", ("inherited from the root", "`{}`")),
             ("| `exclusiveMinimum`", ("Swagger 2.0", "`$schema`")),
             ("| `null` allowed", ("`oneOf`", "`enum` without `null`", "Swagger 2.0", "`[open]`")))
    return ["openapi.md : la ligne %s ne dit rien de %s" % (start, word)
            for start, words in needs for word in words
            if word not in next((l for l in text.splitlines() if l.startswith(start)), "")]


def shape_faults(shape):
    """La forme se copie telle quelle : colonnes, etiquettes, et une seule faute dans la requete."""
    lines = [l for l in shape.splitlines() if l.strip()]
    out = []
    if any(not re.match(r"  [@S]|    \S", l) for l in lines) or not lines[1].startswith("  Scenario: "):
        out.append("la forme n'est pas un scenario aux colonnes 2 et 4")
    if not {"@api", "@negative", "@low-confidence"} <= set(lines[0].split()):
        out.append("la forme a perdu une etiquette")
    if not re.search(r"When .* with \w+ \"", shape):
        out.append("la requete n'est pas valide par ailleurs : un 400 passerait pour le refus")
    if "redirect to sign-in" not in shape:
        out.append("une redirection vers la connexion est aussi un refus, la forme l'accuse")
    return ["api-steps.md : " + f for f in out]


def rule_faults(pages):
    out = ["%s ne renvoie pas a %s" % (n, RULE_PAGE) for n in POINTERS if RULE_PAGE not in pages[n]]
    row = next((l for l in pages["oracles/openapi.md"].splitlines() if l.startswith("| `security`")), "")
    if "declared `401`" not in row:
        out.append("openapi.md : la ligne `security` demande un code sans dire « declared »")
    shapes = [b for b in re.findall(r"```\n(.*?)```", pages[RULE_PAGE], re.S)
              if re.search(r"# contract: \w+ · security", b)]
    if len(shapes) != 1:
        return out + ["api-steps.md : %d forme(s) du refus sans code declare, une attendue" % len(shapes)]
    if "# open: Q" not in shapes[0] or "status is 4xx" not in shapes[0]:
        out.append("api-steps.md : la forme ne teste pas le refus, ou ne pose pas la question")
    if re.search(r"\b4\d\d\b", shapes[0]):
        out.append("api-steps.md : la forme affirme un code non declare")
    return out + shape_faults(shapes[0])


def main():
    pages = {n: page(n) for n in POINTERS + (RULE_PAGE,)}
    table = pages["oracles/openapi.md"]
    load = lambda n: json.load(io.open(os.path.join(FIXTURES, n), encoding="utf-8"))  # noqa: E731
    v30, v31, expected = load("spec-3.0.json"), load("spec-3.1.json"), load("expected.json")

    faults = writing_faults(table) + row_faults(table) + rule_faults(pages)
    faults += fixture_faults(v30, expected) + fixture_faults(v31, expected)

    # Contre-epreuve : chaque regle doit voir la faute qu'elle garde.
    def must_see(label, found):
        if not found:
            faults.append("CONTRE-EPREUVE : %s passerait inapercu" % label)

    def with_page(name, before, after):
        if before not in pages[name]:
            faults.append("CONTRE-EPREUVE : motif introuvable dans %s : %s" % (name, before))
        return dict(pages, **{name: pages[name].replace(before, after)})

    must_see("le fichier 3.1 lu comme du 3.0", fixture_faults(v31, expected, "3.0.3"))
    must_see("le fichier 3.0 lu comme du 3.1", fixture_faults(v30, expected, "3.1.0"))
    must_see("une operation silencieuse oubliee",
             fixture_faults(v31, dict(expected, refusal_code_open=[])))
    for before, after in (("3.1: the bound itself, `exclusiveMinimum: 5`", "3.1: `minimum: 5`"),
                          ("`exclusiveMinimum: true`", "`exclusiveMinimum: false`"),
                          ('`type: [string, "null"]`', "`type: string`"),
                          ("`nullable: true`", "`nullable: false`")):
        must_see("%s devenu %s" % (before, after),
                 writing_faults(with_page("oracles/openapi.md", before, after)["oracles/openapi.md"]))
    for word in ("`{}`", "`oneOf`", "`enum` without `null`", "`$schema`"):
        must_see("%s retire" % word, row_faults(
            with_page("oracles/openapi.md", word, "")["oracles/openapi.md"]))
    for label, before, after in (("une etiquette perdue", " @low-confidence\n", "\n"),
                                 ("une requete invalide", ' with slotId "S1", startTime "09:00" and no', " with no"),
                                 ("une redirection accusee", ", or a redirect to sign-in", ""),
                                 ("une etape un cran trop court", "    When a client", "  When a client")):
        must_see(label, rule_faults(with_page(RULE_PAGE, before, after)))
    for name in POINTERS:
        must_see("%s sans renvoi" % name, rule_faults(with_page(name, RULE_PAGE, "")))
    must_see("un 401 inconditionnel", rule_faults(
        with_page("oracles/openapi.md", "the declared `401`", "`401`")))
    must_see("un code invente dans la forme", rule_faults(
        with_page(RULE_PAGE, "status is 4xx", "status is 401")))
    must_see("un code invente a cote de la classe", rule_faults(
        with_page(RULE_PAGE, "status is 4xx", "status is 4xx (401)")))
    must_see("la question retiree", rule_faults(with_page(RULE_PAGE, "# open: Q4", "# note:")))

    for f in faults:
        print("::error::oracle OpenAPI : " + f)
    if not faults:
        print("OK: ecritures 3.0 et 3.1 justes, un seul traitement du refus sans code declare.")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())

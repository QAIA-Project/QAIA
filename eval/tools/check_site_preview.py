#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Echoue quand `site/try.html` rend un autre verdict que `structural_score.py`.

## Pourquoi ce fichier existe

La page porte cinq exemples dont la note est ecrite en dur sous la mention « Authoritative », et un
petit scoreur en JavaScript pour le texte que le visiteur colle. Rien ne comparait ni l'un ni
l'autre au scoreur. Trouve le 2026-12-30 (#137) : trois cahiers corrects refuses par l'apercu, dont
tout « Plan du scénario », et un exemple affiche 91 PASS que le scoreur notait 70 CONCERNS.

## Ce qui est verifie, en APPELANT le scoreur

1. **Les motifs** de l'apercu sont ceux du scoreur : le bloc `#scorer-rules` est genere d'ici.
2. **Les exemples** : note, porte et points perdus annonces sont ceux que rend le scoreur.
3. **L'apercu** rend la meme porte que le scoreur sur les cahiers temoins ci-dessous.
4. **Un vieux navigateur**, sans `(?<=`, charge la page et lit qu'il n'a pas de verdict.

La LOGIQUE de l'apercu (lecture des scenarios, calcul) reste une seconde ecriture : seuls les
temoins la gardent. Pour mesurer l'ecart sur un corpus, `--corpus DIR`.

Run: python eval/tools/check_site_preview.py [--write | --corpus DIR]
  --write   regenere `#scorer-rules` apres un changement de motif dans le scoreur
Exit 0 conforme, 1 divergence, 2 controle impossible (page illisible, node absent).
"""
import io
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "eval", "tools"))
import structural_score as scorer  # noqa: E402

PAGE = os.path.join(ROOT, "site", "try.html")
RULES_RE = re.compile(r'(<script type="application/json" id="scorer-rules">)(.*?)(</script>)', re.S)

# Assez de points perdus pour que la penalite de copie change la porte.
LOSERS = ("Scenario: t\n  When I leave\n  Then the customer smiles\n"
          "Scenario: u\n  When I come back\n  Then the customer waves\n")

# Des scenarios sans pas, sous un `Background` qui porte tout : ni complets, ni copies (#203).
HOLLOW_BOOK = ("Feature: f\n  Background:\n    Given a shop\n    Then the page shows 5\n"
               "  Scenario: a\n    When I pay\n    Then the total is 5\n"
               "  Scenario: b\n    When I leave\n    Then the total is 6\n")

# (nom, cahier). Les trois premiers sont ceux de #137 ; les autres couvrent une regle chacun.
WITNESSES = [
    ("plan du scénario", """Fonctionnalité: Remise
  Plan du scénario: Remise selon le montant
    Étant donné un panier de <montant> EUR
    Lorsque le client valide
    Alors le total affiché est <remise>
    Exemples:
      | montant | remise |
      | 100     | 10     |
"""),
    ("liste de tâches", """Feature: Todo list
  Scenario: Add a todo
    Given an empty todo list
    When the user adds the todo "Buy milk"
    Then the list contains "Buy milk"
"""),
    ("français sans identifiant", """Fonctionnalité: Connexion
  Scénario: Mot de passe refusé
    Étant donné que le compte "ana" existe
    Lorsqu'elle saisit un mauvais mot de passe
    Alors la connexion est refusée
"""),
    ("aucun scénario", "Feature: vide\n"),
    ("trois scénarios sans pas ne sont pas des copies", HOLLOW_BOOK + "  Scenario: x\n  Scenario: y\n  Scenario: z\n"),
    ("cinq scénarios sans pas sont incomplets",
     HOLLOW_BOOK + "".join("  Scenario: x%d\n" % i for i in range(5))),
    ("langue inconnue", "Funktionalität: X\n  Szenario: Y\n    Angenommen a\n    Dann b ist 5\n"),
    ("sans Then", "Scenario: a\n  Given x is ready\n  When I pay 5\n"),
    ("couverture creuse", "Scenario: a\n  When I open the page\n  Then the layout is as shown in the image\n"),
    ("Then vague", "Scenario: a\n  When I pay\n  Then it works correctly\n"),
    ("Then sans valeur", "Scenario: a\n  When I pay\n  Then the customer smiles\n"),
    ("un Then sur deux sans valeur", "Scenario: a\n  When I pay\n  Then the customer smiles\n"
     "Scenario: b\n  When I pay 5\n  Then the total is 5\n"),
    ("accents en fin de mot", "Scénario: a\n  Quand je valide\n  Alors le compte est créé\n"),
    ("accent en début de mot", "Scénario: a\n  Quand je valide\n  Alors le solde reste égal au panier\n"),
    ("pas tronqué", "Scenario: a\n  Given a user named...\n  When I pay\n  Then the total is 5\n"),
    ("deux marqueurs", "@AC1\nScenario: a\n  Given a user TODO\n  When I pay TBD\n  Then the total is 5\n"),
    ("trois marqueurs", "Scenario: a\n  Given a TODO\n  When I pay TBD\n  Then the total is FIXME 5\n"),
    ("un TODO: compte une fois", "Scenario: a\n  Given a user TODO: name\n  When I pay TODO: amount\n"
     "  Then the total is 5\n"),
    ("devise XXX citée", 'Scenario: a\n  When I pay in "XXX"\n  Then the code is "XXX"\n'),
    ("TODO dans un identifiant", "@QAIA-US-TODO-001\nScenario: a\n  When I pay\n  Then the total is 5\n"),
    ("copies conformes", "".join("Scenario: s%d\n  When I pay\n  Then the total is 5\n" % i
                                 for i in range(5))),
    ("copies et une variante", "".join("Scenario: s%d\n  When I pay %d\n  Then the total is 5\n"
                                       % (i, 6 if i == 5 else 5) for i in range(6))
     + "Scenario: t\n  When I leave\n  Then the customer smiles\n"
     "Scenario: u\n  When I come back\n  Then the customer waves\n"),
    ("traçabilité partielle", "@AC1\nScenario: a\n  When I pay 1\n  Then the total is 1\n"
     "Scenario: b\n  When I pay 2\n  Then the total is 2\n"),
    ("Karate", "Scenario: a\n  * url 'x'\n  * status 200\n"),
    ("docstring", 'Scenario: a\n  Given a file:\n    """\n    Scenario: inner\n      When z\n    """\n'
     "  When I run it\n  Then the exit code is 0\n"),
    ("table sous le Then", "Scenario: a\n  When I list\n  Then the rows are\n    | name | 12 |\n"),
    ("copies au docstring différent", "".join(
        'Scenario: s%d\n  When I send\n    """\n    %d\n    """\n  Then the total is 5\n' % (i, i) for i in range(8))
     + LOSERS),
    ("copies aux Examples différents", "".join(
        "Scenario Outline: s%d\n  When I pay <a>\n  Then the total is <a>\n  Examples:\n    | a |\n    | %d |\n" % (i, i)
        for i in range(8)) + LOSERS),
    ("table sous Background", "Background:\n  Given a list,\n    | a | 12 |\nScenario: a\n  When I pay\n"
     "  Then the total is 5\n"),
    ("Background", "Feature: f\n  Background:\n    Given a user\n  Scenario: a\n    When I pay\n"
     "    Then the total is 5\n"),
]

NODE = r"""
const fs = require("fs");
const { page, books } = JSON.parse(fs.readFileSync(0, "utf8"));
const cut = (a, z) => { const i = page.indexOf(a), j = page.indexOf(z, i);
  if (i < 0 || j < 0) { console.error("repere introuvable dans la page : " + a); process.exit(3); }
  return page.slice(i, j); };
const rules = page.match(/id="scorer-rules">([\s\S]*?)<\/script>/)[1];
const document = { getElementById: () => ({ textContent: rules }) };
const load = new Function("document", "RegExp", cut("const EX = {", "const ORDER")
  + cut("const RULES", "// Le nom du scenario") + "; return { EX, preview };");
const { EX, preview } = load(document, RegExp);
// Safari et iOS avant 16.4 refusent `(?<=` : la page doit s'y charger, et l'apercu le dire.
const OldRegExp = function (src, flags) {
  if (/\(\?<[=!]/.test(src)) throw new SyntaxError("invalid group specifier name");
  return new RegExp(src, flags); };
let old;
try { old = load(document, OldRegExp).preview("Scenario: a\n  When I pay\n  Then the total is 5\n").gate; }
catch (e) { old = String(e); }
process.stdout.write(JSON.stringify({ examples: EX, gates: books.map((b) => preview(b).gate), old }));
"""


def js_pattern(regex):
    """Rend [[source, drapeaux]] pour JavaScript ; `(?-i:...)` y devient un motif a part."""
    flags = "iu" if regex.flags & re.I else "u"
    parts, rest = [], regex.pattern
    local = re.search(r"\(\?-i:((?:[^()]|\([^()]*\))*)\)\|?", rest)
    if local:
        parts.append([local.group(1), "u"])
        rest = rest[:local.start()] + rest[local.end():]
    if "(?-i:" in rest or "(?P<" in rest:
        raise ValueError("motif que la page ne sait pas porter : %s" % rest[:80])
    parts.insert(0, [rest, flags])
    # `\"` et `\'` sont des echappements inutiles que le mode `u` de JavaScript refuse.
    return [[re.sub(r"\\([\"'])", r"\1", src), f] for src, f in parts]


def rules_json():
    rules = {
        "patterns": {
            "marker": js_pattern(scorer.MARKER_RE),
            "quotedData": js_pattern(scorer.QUOTED_XXX_TBD_RE),
            "hollow": js_pattern(scorer.HOLLOW_RE),
            "vague": js_pattern(scorer.VAGUE_RE),
            "assertion": js_pattern(scorer.ASSERT_RE),
            "assertOutsideQuotes": js_pattern(scorer._ASSERT_OUTSIDE_QUOTES_RE),
            "assertNearQuote": js_pattern(scorer._ASSERT_VALUE_NEAR_QUOTE_RE),
            "requirement": js_pattern(scorer.REQ_REF_RE),
        },
        "steps": [[role, pattern] for role, pattern in scorer.STEP_ROLES],
    }
    # `<` echappe : un motif ne doit pas pouvoir fermer la balise qui le porte.
    return json.dumps(rules, ensure_ascii=False, indent=1).replace("<", "\\u003c")


def score(text, **kw):
    fd, path = tempfile.mkstemp(suffix=".feature")
    os.close(fd)
    try:
        io.open(path, "w", encoding="utf-8", newline="\n").write(text)
        return scorer.score_feature(path, **kw)
    finally:
        os.remove(path)


def run_page(page, books):
    try:
        p = subprocess.run(["node", "-e", NODE], capture_output=True, encoding="utf-8",
                           input=json.dumps({"page": page, "books": books}))
    except OSError as exc:
        return None, "node introuvable (%s)" % exc
    if p.returncode:
        return None, "le script de la page ne s'execute pas :\n%s" % p.stderr.strip()[-600:]
    return json.loads(p.stdout), None


def check_examples(examples):
    bad = []
    for key, ex in sorted(examples.items()):
        acs = re.search(r"^# ACs:\s*(\S+)", ex["book"], re.M)
        real = score(ex["book"], declared_acs=acs.group(1).split(",") if acs else None)
        if (ex["score"], ex["gate"]) != (real["score"], real["gate"]):
            bad.append("exemple `%s` : la page affiche %s %s, le scoreur rend %s %s"
                       % (key, ex["score"], ex["gate"], real["score"], real["gate"]))
        for lang in ("en", "fr"):
            told = [int(x) for f in ex["findings"] for x in re.findall("−(\\d+)", f["t"][lang])]
            if sum(told) != sum(real["penalties"].values()):
                bad.append("exemple `%s` (%s) : la page annonce %d point(s) de penalite, le scoreur "
                           "en retire %d" % (key, lang, sum(told), sum(real["penalties"].values())))
    # L'exemple « donnees inventees » promet un FAIL des que la source est fournie.
    if score(examples["fabrication"]["book"], source_text="")["gate"] != "FAIL":
        bad.append("exemple `fabrication` : avec une source, le scoreur ne rend plus FAIL")
    return bad


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    page = io.open(PAGE, encoding="utf-8").read()
    match = RULES_RE.search(page)
    if not match:
        print("BROKEN: bloc `scorer-rules` introuvable dans site/try.html")
        return 2
    wanted = rules_json()
    if "--write" in argv:
        page = page[:match.start(2)] + wanted + page[match.end(2):]
        io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
        print("site/try.html : motifs regeneres.")
        match = RULES_RE.search(page)
    bad = []
    if match.group(2) != wanted:
        bad.append("les motifs de la page ne sont plus ceux du scoreur -- lancer "
                   "`python eval/tools/check_site_preview.py --write`, puis relire le diff")

    books = WITNESSES
    if "--corpus" in argv:
        from score_corpus import walk_features
        books = [(p, io.open(p, encoding="utf-8").read())
                 for p in walk_features(argv[argv.index("--corpus") + 1])]
        if not books:
            print("BROKEN: aucun .feature sous ce dossier -- rien n'a ete compare")
            return 2
    out, err = run_page(page, [text for _n, text in books])
    if err:
        print("BROKEN: %s" % err)
        return 2
    bad += check_examples(out["examples"])
    if out["old"] != "UNSCORED":
        bad.append("navigateur sans `(?<=` : la page devait rendre UNSCORED, elle rend « %s »" % out["old"])
    seen = set()
    for (name, text), got in zip(books, out["gates"]):
        real = score(text)["gate"]
        seen.add(real)
        if got != real:
            bad.append("cahier « %s » : l'apercu rend %s, le scoreur %s" % (name, got, real))
    if books is WITNESSES and seen != {"PASS", "CONCERNS", "FAIL", "UNSCORED"}:
        bad.append("les temoins ne couvrent plus les quatre portes : %s" % sorted(seen))

    if bad:
        print("LA DEMO EN LIGNE CONTREDIT LE SCOREUR -- %d ecart(s).\n" % len(bad))
        for line in bad:
            print("  - %s" % line)
        return 1
    print("OK: %d exemple(s) et %d cahier(s) rendent la meme porte que structural_score.py."
          % (len(out["examples"]), len(books)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

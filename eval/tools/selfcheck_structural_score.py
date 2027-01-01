#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Garde ce que `structural_score.py` lit et ce qu'il dit, dans les deux sens (#143 a #150).

  1. le `Background:` d'une `Rule:` ne vaut que pour ses scenarios (#143) ;
  2. les lignes de tous les blocs `Examples:` s'additionnent, comme dans l'export (#144) ;
  3. un fichier illisible est nomme et non note, les autres le sont (#145) ;
  4. `--batch` descend dans les sous-dossiers et dit ce qu'il laisse de cote (#146) ;
  5. une option sans valeur rend `BROKEN:` et 2, jamais une trace (#147) ;
  6. un point perdu nomme le scenario et le pas en cause (#150) ;
  7. deux scenarios qui ne different que par un docstring, ou par leur table `Examples:`, ne sont
     pas des copies ;
  8. une URL entre guillemets se retrouve dans la source, `--acs` tolere les espaces, et un scenario
     sans pas n'est la copie de personne (#203) ;
  9. un scenario sans action est signale sans rien couter (#149) ;
 10. ce que le scoreur laisse passer par un chiffre ou des guillemets est connu et ecrit (#148).

Run: python eval/tools/selfcheck_structural_score.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_nl_projection as P  # noqa: E402
import structural_score as S  # noqa: E402

TOOL = os.path.join(HERE, "structural_score.py")
failures = []


def check(label, got, want):
    if got != want:
        failures.append("%s\n    obtenu  : %r\n    attendu : %r" % (label, got, want))


def run(files, *args):
    """Ecrit `files` (chemin -> texte ou octets) et lance l'outil depuis leur dossier."""
    d = tempfile.mkdtemp()
    try:
        for name, body in files.items():
            path = os.path.join(d, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(body if isinstance(body, bytes) else body.encode("utf-8"))
        p = subprocess.run([sys.executable, TOOL] + list(args), cwd=d, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
        return p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def score(text, *args):
    code, out, err = run({"a.feature": text}, "a.feature", *args)
    return json.loads(out) if out else {"stderr": err, "code": code}


def rows(files, *args):
    code, out, err = run(files, "--batch", ".", *args)
    return code, {r["file"]: r for r in map(json.loads, out.splitlines())}, err


# --- 1. Background et Rule ------------------------------------------------------------------
RULES = """Feature: r
%s  Rule: A
    Background:
      Given user %s
    @QAIA-1
    Scenario: one
      When I pay
      Then the total is 5
  Rule: B
    Background:
      Given user %s
    @QAIA-2
    Scenario: two
      When I pay
      Then the total is 5
"""


def steps(text):
    return [[t for _k, t in s["steps"]] for s in S.parse_scenarios(text)]


PAY = ["I pay", "the total is 5"]
check("chaque regle garde son Background", steps(RULES % ("", "A", "B")),
      [["user A"] + PAY, ["user B"] + PAY])
check("celui de la Feature vaut partout, et passe avant",
      steps(RULES % ("  Background:\n    Given a shop\n", "A", "B")),
      [["a shop", "user A"] + PAY, ["a shop", "user B"] + PAY])
check("une regle sans Background n'herite pas du precedent",
      steps((RULES % ("", "A", "B")).replace("    Background:\n      Given user B\n", "")),
      [["user A"] + PAY, PAY])
r = score(RULES % ("", "A", "B"))
check("deux regles differentes ne sont pas des doublons", (r["score"], r["findings"]), (100, []))
check("deux regles identiques le sont toujours",
      score(RULES % ("", "A", "A"))["penalties"]["redundancy"], 6)
TABLE = "these users:\n        | %s |"
check("la table d'un Background compte dans ses pas",
      score(RULES % ("", TABLE % "alice", TABLE % "bob"))["penalties"]["redundancy"], 0)

# --- 2. blocs Examples ----------------------------------------------------------------------
OUTLINE = """Feature: o
  @QAIA-O-1
  Scenario Outline: refuse <n>
    Given a report of <n>
    When I send it
    Then "<n>" is refused
%s
  @QAIA-O-2
  Scenario: plain
    When I send it
    Then the total is 5
"""
BLOCK = "    Examples: %s\n      | n |\n"
VALID, REFUSED = BLOCK % "valid" + "      | 1 |\n      | 2 |\n      | 3 |\n", BLOCK % "no" + "      | 9 |\n"
for label, blocks, cases, outlines in (
        ("un bloc", VALID, 4, 1),
        ("deux blocs", VALID + REFUSED, 5, 1),
        ("un bloc plein puis un vide", VALID + BLOCK % "empty", 4, 1),
        ("un bloc vide puis un plein", BLOCK % "empty" + REFUSED, 2, 1),
        ("un seul bloc, vide", BLOCK % "empty", 1, 0)):
    r = score(OUTLINE % blocks)
    check("Examples : " + label, (r["executableCases"], r["outlines"]), (cases, outlines))
    d = tempfile.mkdtemp()
    with open(os.path.join(d, "a.feature"), "w", encoding="utf-8") as fh:
        fh.write(OUTLINE % blocks)
    check("... meme compte que l'export", len(P.parse_feature(os.path.join(d, "a.feature"))), cases)
    shutil.rmtree(d, ignore_errors=True)

# --- 3. encodage ----------------------------------------------------------------------------
GOOD = """Feature: panier
  Scenario: créer
    Given the cart is empty
    When I add the item "milk"
    Then the cart contains "milk"
"""
code, out, err = rows({"bon.feature": GOOD, "vieux.feature": GOOD.encode("latin-1")})
check("latin-1 : sortie 1, sans trace", (code, "Traceback" in err), (1, False))
check("latin-1 : non note, l'autre note", {f: (r["gate"], r["score"]) for f, r in out.items()},
      {"bon.feature": ("PASS", 100), "vieux.feature": ("UNSCORED", None)})
check("latin-1 : la raison est dite",
      "not valid UTF-8 (byte 0xe9" in out.get("vieux.feature", {}).get("gateReason", ""), True)
check("latin-1 : seul aussi", score(GOOD.encode("latin-1")).get("gate"), "UNSCORED")
code, out, err = run({"a.feature": GOOD, "s.md": "é".encode("latin-1")}, "a.feature", "--source", "s.md")
check("--source illisible : BROKEN et 2", (code, err.startswith("BROKEN: --source s.md")), (2, True))
d = tempfile.mkdtemp()
try:
    os.symlink(os.path.join(d, "absent"), os.path.join(d, "lien.feature"))
except (OSError, NotImplementedError):
    pass                                    # Windows sans droit de creer un lien
else:
    r = S.score_in_batch(os.path.join(d, "lien.feature"), d, "universal")
    check("fichier qu'on ne peut pas ouvrir : nomme, non note", (r["file"], r["gate"]),
          ("lien.feature", "UNSCORED"))
shutil.rmtree(d, ignore_errors=True)

# --- 4. sous-dossiers -----------------------------------------------------------------------
OTHER = GOOD.replace("milk", "bread")
code, out, err = rows({"a.feature": GOOD, "sub/a.feature": OTHER, ".qaia/US-1/a.feature": OTHER})
check("sous-dossiers notes, chemins relatifs", sorted(out),
      [".qaia/US-1/a.feature", "a.feature", "sub/a.feature"])
check("rien laisse de cote, rien annonce", err, "")
code, out, err = rows({"a.feature": GOOD, "export/a.feature": GOOD, "node_modules/x/b.feature": GOOD})
check("copie d'export et node_modules non notes", sorted(out), ["a.feature"])
check("... et annonces", ("NOTE: 2 .feature file(s)" in err, "export/a.feature" in err), (True, True))
code, out, err = rows({"a.feature": GOOD, "export/a.feature": OTHER, "export/b.feature": GOOD})
check("un dossier export/ qui n'est pas une copie est note", sorted(out),
      ["a.feature", "export/a.feature", "export/b.feature"])
code, out, err = run({"b/a.feature": GOOD, "b/export/a.feature": GOOD}, "--batch", "b/export")
check("export/ demande directement est note", (code, '"file": "a.feature"' in out, err), (0, True, ""))
scandir = os.scandir
try:
    def refuse(path):
        if str(path).endswith("ferme"):
            raise PermissionError(13, "Permission denied", path)
        return scandir(path)
    d = tempfile.mkdtemp()
    os.mkdir(os.path.join(d, "ferme"))
    os.scandir = refuse
    check("un sous-dossier qu'on ne peut pas lister est nomme", S.find_books(d)[0],
          [os.path.join(d, "ferme")])
    check("... et non note", S.score_in_batch(os.path.join(d, "ferme"), d, "universal")["gate"], "UNSCORED")
finally:
    os.scandir = scandir
    shutil.rmtree(d, ignore_errors=True)
check("aucun cahier reste un echec", run({"a.txt": ""}, "--batch", ".")[0], 2)

# --- 5. options sans valeur -----------------------------------------------------------------
for args in (["a.feature", "--acs"], ["a.feature", "--profile"], ["a.feature", "--source"],
             ["a.feature", "--format"], ["--batch"], ["--batch", "--format", "md"],
             ["a.feature", "--acs", "--source", "s.md"], ["a.feature", "--profile", "autre"],
             ["--format", "md"], ["--profile", "qaia"],
             # Ce que l'outil n'applique pas, il le refuse : une note rendue sans le dire se lisait
             # comme verifiee contre la source, et un second cahier passait pour note.
             ["--batch", ".", "--acs", "AC9"], ["--batch", ".", "--source", "a.feature"],
             ["--acs", "AC9", "--batch", "."], ["a.feature", "a.feature"],
             ["--batch", ".", "a.feature"], ["a.feature", "--strict"]):
    code, out, err = run({"a.feature": GOOD}, *args)
    check("BROKEN et 2 : " + " ".join(args), (code, out, err.startswith("BROKEN: "), err.count("\n")),
          (2, "", True, 1))
check("la valeur absente est dite, pas un fichier au nom vide",
      run({"a.feature": GOOD}, "a.feature", "--source")[2], "BROKEN: --source expects a file\n")
check("--batch se lit a toute place", run({"a.feature": GOOD}, "--profile", "qaia", "--batch", ".")[0], 0)
check("--acs et --source s'appliquent a un cahier seul",
      [run({"a.feature": GOOD.replace('"milk"', '"milk" from http://x.test/1'), "s.md": src}, "a.feature", "--source",
           "s.md")[1].count("fabrication sniffer") for src in ("http://x.test/1", "rien")], [0, 1])
check("les options valides passent", score(GOOD, "--profile", "universal", "--format", "json")["score"], 100)

# --- 6. tout point perdu a sa ligne ---------------------------------------------------------
NICE = GOOD.replace('the cart contains "milk"', "the page looks nice")
TAGGED = GOOD.replace("  Scenario:", "  @JIRA-12 @P1 @ep\n  Scenario:")
HOLLOW = GOOD.replace('the cart contains "milk"', "see the table")
VAGUE = GOOD.replace('the cart contains "milk"', "it works")
LOSSES = [
    ("resultat non concret", NICE, [], ["créer", "the page looks nice", "completeness 0.0/30"]),
    ("resultat creux", HOLLOW, [], ["créer", "see the table"]),
    ("resultat vague", VAGUE, [], ["créer", "it works"]),
    ("pas de resultat", GOOD.replace('    Then the cart contains "milk"\n', ""), [], ["créer"]),
    ("pas tronque", GOOD.replace("is empty", "is empty and..."), [], ["créer", "is empty and..."]),
    ("sans titre", GOOD.replace("créer", ""), [], ["scenario #1 (untitled)", "readability 0.0/25"]),
    ("sans pas", GOOD + "  Scenario: vide\n", [], ["vide", "readability 12.5/25"]),
    ("critere non couvert", GOOD, ["--acs", "AC7"], ["AC7"]),
    ("marqueur", GOOD + "    # TODO: amount\n", [], ["line 6: TODO"]),
    ("dialecte *", "Feature: k\n  Scenario: api\n    * status 200\n", [], ["api"]),
    ("sans reference, profil qaia", GOOD, ["--profile", "qaia"], ["no requirement reference", "créer"]),
    ("sans critere, profil qaia", TAGGED, ["--profile", "qaia"], ["no link to an acceptance", "créer"]),
]
for label, text, args, wanted in LOSSES:
    r = score(text, *args)
    said = " ".join(r["findings"])
    check("perte nommee : %s (score %s)" % (label, r["score"]),
          (r["score"] < 100, [w for w in wanted if w not in said]), (True, []))
check("un cahier a 100 n'a aucun constat", (score(GOOD)["score"], score(GOOD)["findings"]), (100, []))
check("un seul scenario fautif, un seul nomme",
      "créer" in " ".join(score(GOOD + NICE.replace("créer", "autre").split("\n", 1)[1])["findings"]),
      False)
# Le meme contrat sur les cahiers du depot, qu'aucun cas ci-dessus n'a ete ecrit pour satisfaire.
ROOT = os.path.dirname(os.path.dirname(HERE))
mute = judged = 0
for top in ("eval", "examples", "site-qa"):
    for path in S.find_books(os.path.join(ROOT, top))[0]:
        for profile in ("universal", "qaia"):
            r = S.score_feature(path, profile=profile)
            judged += 1
            mute += r["score"] is not None and r["score"] < 100 and not r["findings"]
check("aucun cahier du depot ne perd de points en silence", (mute, judged > 100), (0, True))

# --- 7. docstrings --------------------------------------------------------------------------
SEND = """  Scenario: %s
    When I send
      """ + '"""%s\n%s\n      """' + """
    Then the status is 200
"""


def sent(*docs):
    r = score("Feature: d\n" + "".join(SEND % (("s%d" % i,) + d) for i, d in enumerate(docs)))
    return r["penalties"]["redundancy"], sum("same Given/When shape" in n for n in r["notes"])


check("docstrings differents : signales, non factures", sent(("", "      x"), ("", "      y")), (0, 1))
check("... meme par la casse seule", sent(("", "      x"), ("", "      X")), (0, 1))
check("... ou par l'indentation interne", sent(("", "      a\n        b"), ("", "      a\n      b")), (0, 1))
check("... ou par le type annonce", sent(("json", "      1"), ("xml", "      1")), (0, 1))
check("docstrings identiques : copie facturee", sent(("", "      x"), ("", "      x")), (6, 0))
check("... quelle que soit la marge du bloc",
      score(("Feature: d\n" + SEND % ("a", "", "      x\n        y") + SEND % ("b", "", "      x\n        y"))
            .replace('      """\n      x\n        y\n      """', '  """\n  x\n    y\n  """', 1))
      ["penalties"]["redundancy"], 6)
DOC = 'a page:\n        """\n        %s\n        """'
check("le docstring d'un Background compte dans ses pas",
      [score(RULES % ("", DOC % "alice", DOC % b))["penalties"]["redundancy"] for b in ("bob", "alice")],
      [0, 6])
MOVED = """  Scenario: %s
    Given a file
%s    And a folder
%s    Then the status is 200
"""
BODY = '      """\n      x\n      """\n'
check("le meme docstring sous un autre pas est un autre test",
      score("Feature: d\n" + MOVED % ("a", BODY, "") + MOVED % ("b", "", BODY))["penalties"]["redundancy"], 0)
PLAN = """  Scenario Outline: %s
    When I send <n>
    Then the status is 200
    Examples:
      | n |
      | %s |
"""
check("deux Plans aux memes pas : copie seulement si leurs tables le sont",
      [score("Feature: p\n" + PLAN % ("a", "1") + PLAN % ("b", n))["penalties"]["redundancy"]
       for n in ("2", "1", "  1 ")], [0, 6, 6])
check("un troisieme test different ne blanchit pas deux copies",
      sent(("", "      x"), ("", "      x"), ("", "      y")), (6, 1))

# --- 8. source, criteres, scenarios sans pas (#203) --------------------------------------------
LINKS = """Feature: liens
  Scenario: %s
    When I open %s
    Then the page shows "%s" and the address '%s'.
"""
URL = "https://shop.test/help"


def sniffed(text, source):
    code, out, err = run({"a.feature": text, "s.md": source}, "a.feature", "--source", "s.md")
    r = json.loads(out)
    return r["penalties"]["sniffer"], r["gate"]


QUOTED = LINKS % ("aide", '"%s"' % URL, URL, URL)
check("trois URL citees presentes dans la source : aucune inventee", sniffed(QUOTED, "See %s." % URL), (0, "PASS"))
check("... absentes de la source : trois inventees, FAIL", sniffed(QUOTED, "See the help page."), (15, "FAIL"))
for written in ("(%s)", "<%s>", "%s.", "%s,", "« %s »", "`%s`"):
    check("URL ecrite " + written, sniffed(GOOD.replace('"milk"', '"milk" ' + written % URL), URL)[0], 0)
check("une URL plus longue que celle de la source reste inventee",
      sniffed(GOOD.replace('"milk"', '"milk" "%s/refund"' % URL), "See %s." % URL)[0] > 0, True)
AC2 = "Feature: c\n  @AC1\n  Scenario: a\n    When I pay\n    Then the total is 5\n  @AC2\n  Scenario: b\n    When I leave\n    Then the total is 6\n"
check("--acs accepte une espace apres la virgule", [score(AC2, "--acs", v)["completeness"]
      for v in ("AC1,AC2", "AC1, AC2", "AC1,AC2,")], [30.0] * 3)
check("--acs sans aucun critere : BROKEN et 2", run({"a.feature": AC2}, "a.feature", "--acs", " , ")[0], 2)
EMPTY = "  Scenario: vide un\n  Scenario: vide deux\n"
check("deux scenarios sans pas ne sont pas des copies", score(GOOD + EMPTY)["penalties"]["redundancy"], 0)
check("... meme sous un Background",
      score("Feature: b\n  Background:\n    Given a shop\n" + EMPTY)["penalties"]["redundancy"], 0)
r = score("Feature: b\n  Background:\n    Given a shop\n    Then the page shows \"hi\"\n" + EMPTY)
check("... et restent nommes quand le Background porte tout", (r["readability"], "vide deux" in " ".join(r["findings"])),
      (0.0, True))
check("un identifiant QAIA a plusieurs segments est un lien vers un critere",
      ["no link to an acceptance" in " ".join(score(TAGGED.replace("@JIRA-12", tag), "--profile", "qaia")["findings"])
       for tag in ("@QAIA-US-SITE-001-008", "@QAIA-004-009", "@JIRA-12")], [False, False, True])

# --- 9. scenario sans action (#149) ------------------------------------------------------------
STATE = "Feature: e\n%s  Scenario: etat\n%s    Then the user is redirected\n"


def actionless(text):
    r = score(text)
    return r["score"], sum("no `When` step in 1 scenario(s)" in n and "etat" in n for n in r["notes"])


check("sans action : une note, aucun point perdu", actionless(STATE % ("", "")), (100, 1))
check("... un Given ne suffit pas", actionless(STATE % ("", "    Given a user\n")), (100, 1))
check("une action dans le scenario : aucune note", actionless(STATE % ("", "    When I sign in\n")), (100, 0))
check("... ou dans le Background", actionless(STATE % ("  Background:\n    When I sign in\n", "")), (100, 0))
check("... ou peut-etre dans un pas `*`", actionless(STATE % ("", "    * I sign in\n")), (100, 0))
check("sans resultat attendu : la faute est deja nommee", actionless(STATE.replace("    Then the user is redirected\n", "")
      % ("", "    Given a user\n"))[1], 0)
code, out, err = run({"a.feature": STATE % ("", ""), "b.feature": STATE % ("", "")}, "--batch", ".", "--format", "md")
check("le rapport du lot nomme chaque fichier concerne", [out.count("- `%s`: no `When` step" % f)
      for f in ("a.feature", "b.feature")], [1, 1])

# --- 10. limite connue (#148) --------------------------------------------------------------------
# Aucune regle mesuree ne separe ces trois phrases des vraies (eval/vague-literals-2027-01-01). Le jour
# ou l'une d'elles est refusee, `structural-pass.md` est a corriger aussi.
PAGE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "plugins", "qaia-score", "skills", "judge",
                    "references", "structural-pass.md")
with open(PAGE, encoding="utf-8") as fh:
    page = " ".join(fh.read().split())
for said in ("I like 3 kinds of tea", "step 2 begins", '"the thing" happens nicely'):
    r = score(GOOD.replace('the cart contains "milk"', said))
    check("limite connue, et ecrite : " + said, (r["score"], r["findings"], said in page), (100, [], True))
check("« as expected » est vague", score(GOOD.replace('the cart contains "milk"', "the message is as expected"))["gate"],
      "FAIL")
for said in ('the system refuses with "Report already submitted"', "the outstanding balance increases by 25.00",
             "the API responds 201", "il reste 1 exemplaire", 'le bouton porte le libelle "Remove"'):
    check("resultat legitime : " + said, score(GOOD.replace('the cart contains "milk"', said))["score"], 100)

if failures:
    print("selfcheck_structural_score: %d ECHEC(S)\n" % len(failures))
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print("selfcheck_structural_score: ok")

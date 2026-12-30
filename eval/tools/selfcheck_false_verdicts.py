#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Garde les faux verdicts trouves par l'audit du 2026-12-30, dans les deux sens.

Chaque cas a une moitie qui doit etre REFUSEE et une moitie voisine qui doit rester ACCEPTEE :
un detecteur qui signale tout passerait la premiere et serait inutilisable.

  1. une assertion en commentaire, dans une chaine, avalee, comparee a elle-meme ou sans
     `await` ne prouve rien, et le scoreur la creditait pleinement ;
  2. `structural_score.py` sortait 0 sur un verdict FAIL : une etape CI ne bloquait jamais ;
  3. le nom commun « todo » etait lu comme le marqueur `TODO` ;
  4. `Lorsque` et `Étant donné` n'etaient pas lus comme des pas ;
  5. un test ecrit sur une seule ligne etait declare vide ;
  6. `automation_score.py` executait la suite jugee sans qu'on le lui demande ;
  7. sa piste mutation ecrivait, a travers un lien symbolique, hors de la suite designee.

Run: python eval/tools/selfcheck_false_verdicts.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import automation_score as A  # noqa: E402
import structural_score as S  # noqa: E402

failures = []


def check(label, got, want):
    if got != want:
        failures.append("%s\n    obtenu  : %r\n    attendu : %r" % (label, got, want))


def scratch(name, text):
    d = tempfile.mkdtemp()
    with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
        fh.write(text)
    return d


# --- 1 et 5. suites Playwright --------------------------------------------------------------
HEAD = "import { test, expect } from '@playwright/test';\n"
BODY = HEAD + "test('x', async ({ page }) => {\n%s\n});\n"


def suite(text):
    d = scratch("a.spec.ts", text)
    try:
        specs, _ = A.find_spec_files(d)
        r = A.static_track(specs, [], d, set())
        return (r["counts"]["tests_with_real_assertion"],
                sorted(set(f["kind"] for f in r["findings"] if f["blocking"])))
    finally:
        shutil.rmtree(d, ignore_errors=True)


VISIBLE = "expect(page.getByText('a')).toBeVisible()"
NONE = "test-without-assertion"
REFUSED = [
    ("commentaire de bloc", "  await page.goto('/');\n  /*\n  await %s;\n  */" % VISIBLE, [NONE]),
    ("assertion dans une chaine", "  console.log('expect(page).toBeVisible()');", [NONE]),
    ("avalee par un catch vide", "  try { await %s; } catch (e) {}" % VISIBLE,
     [NONE]),
    ("avalee par un catch qui journalise",
     "  try {\n    await %s;\n  } catch (e) {\n    console.log(e);\n  }" % VISIBLE,
     [NONE]),
    ("avalee par .catch", "  await %s.catch(() => {});" % VISIBLE,
     [NONE]),
    ("comparee a elle-meme", "  const t = await page.title();\n  expect(t).toBe(t);",
     ["tautological-assertion", NONE]),
    ("sans await", "  await page.goto('/');\n  %s;" % VISIBLE, ["missing-await", NONE]),
    ("predicat should...", "  await shouldSkipLogin(page);", [NONE]),
]
for label, body, kinds in REFUSED:
    check("refusee : " + label, suite(BODY % body), (0, sorted(kinds)))

for body in ("  try { await %s; } catch (e) {}", "  await %s.catch(() => {});"):
    d = scratch("a.spec.ts", BODY % (body % VISIBLE))
    r = A.static_track(A.find_spec_files(d)[0], [], d, set())
    check("l'assertion avalee est nommee", "swallowed-assertion" in
          [f["kind"] for f in r["findings"]], True)
    shutil.rmtree(d, ignore_errors=True)

ACCEPTED = [
    ("assertion simple", "  await %s;" % VISIBLE),
    ("URL avec // dans une chaine", "  await page.goto('https://a.b/'); await %s;" % VISIBLE),
    ("regex contenant une apostrophe et //",
     "  await expect(page).toHaveURL(/it's\\/\\/x/);\n  await %s;" % VISIBLE),
    ("gabarit imbrique", "  await page.goto(`/a/${`b/*`}`);\n  await %s;" % VISIBLE),
    ("catch qui relance",
     "  try {\n    await %s;\n  } catch (e) {\n    throw new Error('x');\n  }" % VISIBLE),
    ("try/finally", "  try {\n    await %s;\n  } finally {\n    await page.close();\n  }" % VISIBLE),
    ("nettoyage avale, assertion dehors",
     "  try { await page.click('a'); } catch (e) {}\n  await %s;" % VISIBLE),
    ("deux valeurs differentes", "  const t = 1, u = 2;\n  expect(t).toBe(u);"),
    ("matcher synchrone sans await", "  const n = 3;\n  expect(n).toBe(4);"),
    ("Promise.all", "  await Promise.all([\n    %s,\n    %s,\n  ]);" % (VISIBLE, VISIBLE)),
    ("promesse retournee", "  return %s;" % VISIBLE),
    ("await seul sur sa ligne", "  await\n    %s;" % VISIBLE),
    ("aide shouldBe...", "  await shouldBeVisible(page);"),
]
for label, body in ACCEPTED:
    check("acceptee : " + label, suite(BODY % body), (1, []))

check("test sur une ligne : ni vide ni sans assertion",
      suite(HEAD + "test('x', async ({ page }) => { await %s; });\n" % VISIBLE), (1, []))
check("test sur une ligne, expression directe",
      suite(HEAD + "test('x', ({ page }) => %s);\n" % VISIBLE), (1, []))
check("test vide sur une ligne : toujours signale",
      suite(HEAD + "test('x', async ({ page }) => {});\n"), (0, ["empty-test-body", NONE]))
check("test en commentaire de bloc : pas un test",
      suite(HEAD + "/*\ntest('mort', () => {});\n*/\ntest('x', async ({ page }) => {\n  await %s;\n});\n"
            % VISIBLE), (1, []))

# --- 2, 3 et 4. cahiers Gherkin -------------------------------------------------------------
TOOL = os.path.join(HERE, "structural_score.py")


def book(text, batch=False):
    d = scratch("a.feature", text)
    try:
        args = ["--batch", d] if batch else [os.path.join(d, "a.feature")]
        p = subprocess.run([sys.executable, TOOL] + args, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
        return p.returncode, json.loads(p.stdout.decode("utf-8"))
    finally:
        shutil.rmtree(d, ignore_errors=True)


GOOD = """Feature: panier
  Scenario: ajouter un article
    Given the cart is empty
    When I add the item "milk"
    Then the cart contains "milk"
"""
NO_THEN = "Feature: x\n  Scenario: a\n    When I click\n"
for batch in (False, True):
    check("FAIL sort 1 (batch=%s)" % batch, book(NO_THEN, batch)[0], 1)
    check("PASS sort 0 (batch=%s)" % batch, book(GOOD, batch)[0], 0)
    check("UNSCORED sort 1 (batch=%s)" % batch, book("Feature: vide\n", batch)[0], 1)

TODO_APP = """Feature: todo app
  Scenario: add a todo
    Given my todo list is empty
    When I add the todo "milk"
    Then the todo list contains "milk"
  Scenario: rename a todo
    Given the todo "milk" exists
    When I rename the todo to "bread"
    Then the todo list contains "bread"
"""
check("une appli de taches n'est pas inachevee", book(TODO_APP)[1]["penalties"]["markers"], 0)
# Un identifiant d'exigence qui contient le mot n'est pas un marqueur : parcours TodoMVC du
# 2026-12-30, ou l'US `US-TODO` a fait tomber 7 fichiers sur 8 en STOP force.
for tag in ("@QAIA-US-TODO-001 @AC1", "@TODO-12"):
    check("identifiant, pas marqueur : " + tag,
          book(GOOD.replace("  Scenario:", "  %s\n  Scenario:" % tag))[1]["penalties"]["markers"], 0)
check("le tag @TODO nu reste un marqueur",
      book(GOOD.replace("  Scenario:", "  @TODO\n  Scenario:"))[1]["penalties"]["markers"] > 0, True)
for marker in ("TODO define the amount", "todo: define the amount", "FIXME", "TBD"):
    r = book(GOOD + "    And %s\n" % marker)[1]
    check("marqueur toujours vu : " + marker, r["penalties"]["markers"] > 0, True)

# Un verbe d'etat est un resultat attendu, sans chiffre ni guillemets : `lstrip(r"\\d|")` retirait
# des CARACTERES et non un prefixe, et toute cette moitie de l'expression etait morte.
for then in ("the confirmation page is visible", "the cart displays the total price", "le message est absent"):
    check("resultat attendu reconnu : " + then,
          book(GOOD.replace('the cart contains "milk"', then))[1]["completeness"], 30.0)

FR = """# language: fr
Fonctionnalité: Panier
  Scénario: Ajouter un article
    Étant donné un panier vide
    Lorsque j'ajoute l'article "A"
    Alors le panier contient 1 article
  Scénario: Vider le panier
    Étant donnés 3 articles au panier
    Lorsqu'on vide le panier
    Alors le panier contient 1 article
"""
scen = S.parse_scenarios(FR)
check("pas francais tous lus", [len(s["steps"]) for s in scen], [3, 3])
check("le Alors francais est un resultat attendu", [len(s["then"]) for s in scen], [1, 1])
check("deux scenarios francais differents ne sont pas des doublons",
      book(FR)[1]["penalties"]["redundancy"], 0)
check("Donc et Et que", [len(s["then"]) for s in S.parse_scenarios(
    "Scénario: a\n  Sachant qu'il pleut\n  Quand je sors\n  Donc je vois 1 goutte\n"
    "  Et que je rentre\n")], [2])
check("un pas Étant donné apres un Alors referme le resultat", [len(s["then"]) for s in
      S.parse_scenarios("Scénario: a\n  Alors je vois 1\n  Étant donnée une suite\n  Et 2\n")], [1])

# --- 6. rien ne s'execute sans demande ------------------------------------------------------
d = scratch("a.spec.ts", BODY % ("  await %s;" % VISIBLE))
try:
    witness = os.path.join(d, "temoin")
    runner = os.path.join(d, "runner.py")
    with open(runner, "w", encoding="utf-8") as fh:
        fh.write("import sys\nopen(%r, 'w').close()\nsys.exit(0)\n" % witness)
    bindir = os.path.join(d, "bin")
    os.mkdir(bindir)
    npx = os.path.join(bindir, "npx")
    with open(npx, "w", encoding="utf-8") as fh:
        fh.write("#!/bin/sh\n: > '%s'\n" % witness)
    os.chmod(npx, 0o755)
    env = dict(os.environ, PATH=bindir + os.pathsep + os.environ.get("PATH", ""))
    auto = [sys.executable, os.path.join(HERE, "automation_score.py"), "--tests-dir", d]
    p = subprocess.run(auto, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    check("sans --run-cmd, la suite jugee n'est pas executee", os.path.exists(witness), False)
    check("... et la piste mutation le dit",
          json.loads(p.stdout.decode("utf-8"))["mutation"]["status"], "skipped")
    p = subprocess.run(auto + ["--run-cmd", '"%s" "%s"' % (sys.executable, runner)], env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    check("avec --run-cmd, elle l'est", os.path.exists(witness), True)
    check("... et la mutation tourne",
          json.loads(p.stdout.decode("utf-8"))["mutation"]["status"], "ok")
finally:
    shutil.rmtree(d, ignore_errors=True)

# --- 7. muter ne sort pas de la suite ----------------------------------------------------------
# D'abord sans lien, pour les machines Windows qui n'ont pas le droit d'en creer.
d = scratch("a.spec.ts", BODY % ("  await %s;" % VISIBLE))
ext = scratch("b.spec.ts", BODY % ("  await %s;" % VISIBLE))
try:
    m = A.mutation_track([os.path.join(d, "a.spec.ts"), os.path.join(ext, "b.spec.ts")], d, d,
                         [sys.executable, "-c", ""], 0, 30)
    check("un fichier hors de la suite n'est pas mute", (m["total"], len(m["outside_suite"])), (1, 1))
    commonpath = A.os.path.commonpath
    try:
        A.os.path.commonpath = lambda _p: (_ for _ in ()).throw(ValueError("different drives"))
        check("un autre lecteur Windows est hors de la suite", A.outside(ext, d), True)
    finally:
        A.os.path.commonpath = commonpath
finally:
    shutil.rmtree(d, ignore_errors=True)
    shutil.rmtree(ext, ignore_errors=True)

d = scratch("a.spec.ts", BODY % ("  await %s;" % VISIBLE))
ext = scratch("b.spec.ts", BODY % ("  await %s;" % VISIBLE))
try:
    os.symlink(os.path.join(ext, "b.spec.ts"), os.path.join(d, "b.spec.ts"))
except (OSError, NotImplementedError):
    pass                                    # Windows sans droit de creer un lien
else:
    # Le faux lanceur note l'etat du fichier exterieur a CHAQUE execution : apres coup, la
    # restauration l'aurait deja remis en place et la faute serait invisible.
    seen = os.path.join(ext, "vus")
    with open(os.path.join(ext, "b.spec.ts"), encoding="utf-8") as fh:
        before = fh.read()
    probe = os.path.join(ext, "runner.py")
    with open(probe, "w", encoding="utf-8") as fh:
        fh.write("open(%r, 'a').write(str(open(%r).read() == %r) + '\\n')\n"
                 % (seen, os.path.join(ext, "b.spec.ts"), before))
    m = A.mutation_track(A.find_spec_files(d)[0], d, d, [sys.executable, probe], 0, 30)
    with open(seen, encoding="utf-8") as fh:
        check("le fichier lie hors de la suite n'est jamais mute", set(fh.read().split()), {"True"})
    check("... il est nomme", m["outside_suite"], ["b.spec.ts"])
    check("... et le fichier de la suite l'est toujours", m["total"], 1)
    p = subprocess.run([sys.executable, os.path.join(HERE, "automation_score.py"), "--tests-dir", d,
                        "--run-cmd", '"%s" "%s"' % (sys.executable, probe)],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    check("... et le verdict le dit au lieu d'annoncer zero survivante",
          "symbolic links" in " ".join(json.loads(p.stdout.decode("utf-8"))["blocking"]["reasons"]), True)
finally:
    shutil.rmtree(d, ignore_errors=True)
    shutil.rmtree(ext, ignore_errors=True)

if failures:
    print("selfcheck_false_verdicts: %d ECHEC(S)\n" % len(failures))
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print("selfcheck_false_verdicts: ok")

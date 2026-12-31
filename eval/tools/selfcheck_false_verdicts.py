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
  7. sa piste mutation ecrivait, a travers un lien symbolique, hors de la suite designee ;
  8. elle rendait les fichiers mutes avec d'autres fins de ligne et des caracteres perdus ;
  9. un drapeau d'un cahier francais valait pour tous les scenarios du fichier ;
  10. les fichiers `*.test.*` n'etaient ni lus ni mentionnes ;
  11. `test.only`, et les tests sautes par leur groupe ou dans leur corps, passaient a 100 ;
  12. un identifiant pose par l'option `tag` ne tracait rien ;
  13. le plafond de mutations n'eprouvait que les premiers fichiers ;
  14. une faute d'appel donnait une trace Python ;
  15. un test ecrit dans une boucle, ou au titre calcule, disparaissait sans un mot ;
  16. un test dont toutes les assertions sont sous un `if` n'etait pas signale ;
  17. sous Windows, `--run-cmd` gardait les guillemets et la passe accusait la suite.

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

# --- 8. la passe mutation rend chaque fichier octet pour octet (#153) ---------------------------
AUTO = os.path.join(HERE, "automation_score.py")


def tree(files):
    d = tempfile.mkdtemp()
    for name, content in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, name)), exist_ok=True)
        with open(os.path.join(d, name), "wb") as fh:
            fh.write(content if isinstance(content, bytes) else content.encode("utf-8"))
    return d


def content(path):
    with open(path, "rb") as fh:
        return fh.read()


def auto(*args):
    """(code, resultat JSON ou None, erreurs) d'un lancement du scoreur."""
    p = subprocess.run([sys.executable, AUTO] + list(args), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    out = p.stdout.decode("utf-8")
    return p.returncode, json.loads(out) if out.startswith("{") else None, p.stderr.decode("utf-8")


ACCENTS = (BODY % ("  // été\n  await %s;" % VISIBLE)).replace("\n", "\r\n")
ORIGINALS = {"crlf.spec.ts": ACCENTS.encode("utf-8"), "bom.spec.ts": b"\xef\xbb\xbf" + ACCENTS.encode("utf-8"),
             "latin.spec.ts": ACCENTS.encode("latin-1")}
d = tree(ORIGINALS)
work = tree({"runner.py": "import glob, os, sys\nfor p in glob.glob(os.path.join(sys.argv[1], '*.ts')):\n"
                          "    open(os.path.join(sys.argv[2], 'vus'), 'ab').write(open(p, 'rb').read() + b'|')\n",
             "kill.py": "import glob, os, signal, sys\n"
                        "if any(b'toBeHidden' in open(p, 'rb').read() for p in glob.glob(os.path.join(sys.argv[1], '*.ts'))):\n"
                        "    open(os.path.join(sys.argv[2], 'coupe'), 'w').close()\n"
                        "    os.kill(os.getppid(), getattr(signal, sys.argv[3]))\n"
                        "    import time; time.sleep(20)\n"})
try:
    def command(name, *more):
        return " ".join('"%s"' % a for a in (sys.executable, os.path.join(work, name), d, work) + more)

    code, out, _ = auto("--tests-dir", d, "--run-cmd", command("runner.py"))
    for name, before in ORIGINALS.items():
        check("rendu a l'octet pres : " + name, content(os.path.join(d, name)) == before, True)
    seen = content(os.path.join(work, "vus")).split(b"|")
    check("le mutant garde les fins de ligne et l'accent",
          ORIGINALS["crlf.spec.ts"].replace(b"toBeVisible", b"toBeHidden") in seen, True)
    check("un fichier latin-1 n'est jamais mute",
          [s for s in seen if b"\xe9" in s and s != ORIGINALS["latin.spec.ts"]], [])
    check("... les deux autres le sont", (out["mutation"]["total"], out["mutation"].get("not_utf8")),
          (2, ["latin.spec.ts"]))
    check("... et le verdict le nomme",
          [r for r in out["blocking"]["reasons"] if "not-utf8" in r and "latin.spec.ts" in r] != [], True)
    if os.name != "nt":                     # SIGTERM y tue sans prevenir : rien a rattraper
        for sig in ("SIGTERM", "SIGHUP"):
            auto("--tests-dir", d, "--run-cmd", command("kill.py", sig))
            check("la passe a bien ete coupee sur un mutant : " + sig,
                  os.path.exists(os.path.join(work, "coupe")), True)
            os.remove(os.path.join(work, "coupe"))
            for name, before in ORIGINALS.items():
                check("rendu a l'octet pres apres %s : %s" % (sig, name),
                      content(os.path.join(d, name)) == before, True)
                with open(os.path.join(d, name), "wb") as fh:
                    fh.write(before)
finally:
    shutil.rmtree(d, ignore_errors=True)
    shutil.rmtree(work, ignore_errors=True)

# `open` remplace dans le module : un verrou ou un second signal, au moment choisi.
FAULTY = """import builtins, json, os, signal, sys
sys.path.insert(0, sys.argv[1])
import automation_score as A
d, mode = sys.argv[2:4]
writes = []
def faulty(path, how="r", *a, **k):
    if how == "wb":
        writes.append(path)
        if mode == "lecture seule" or mode == "verrou" and len(writes) == 2 \
                or mode == "verrou durable" and len(writes) > 1:
            raise PermissionError(13, "refuse", path)
        fh = builtins.open(path, how, *a, **k)
        if mode == "deux signaux" and len(writes) in (2, 3):
            os.kill(os.getpid(), signal.SIGINT)
        return fh
    return builtins.open(path, how, *a, **k)
A.open = faulty
m = A.mutation_track(A.find_spec_files(d)[0], d, d, [sys.executable, "-c", ""], 0, 30)
print(json.dumps([m["total"], len(m["errored"]), m.get("not_restored")]))
"""
PAIR = (BODY % ("  await %s;\n  await %s;" % (VISIBLE, VISIBLE))).encode("utf-8")
for mode, want in (("lecture seule", [2, 2, []]), ("verrou", [2, 0, []]),
                   ("verrou durable", [2, 1, ["a.spec.ts"]]), ("deux signaux", None)):
    if mode == "deux signaux" and os.name == "nt":
        continue
    d = tree({"a.spec.ts": PAIR})
    p = subprocess.run([sys.executable, "-c", FAULTY, HERE, d, mode], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    check("ecriture contrariee, %s : le fichier est rendu" % mode, content(os.path.join(d, "a.spec.ts")) == PAIR,
          mode != "verrou durable")
    check("... et le resultat le dit : " + mode, json.loads(p.stdout or "null"), want)
    shutil.rmtree(d, ignore_errors=True)

# Ce que l'utilisateur ecrit pendant la mutation de son fichier est garde, sans l'assertion inversee.
EDITED = """import json, sys
sys.path.insert(0, sys.argv[1])
import automation_score as A
d, edit = sys.argv[2:4]
run = "p = %r; s = open(p, 'rb').read(); s.count(b'toBeVisible') < 2 and open(p, 'wb').write(%s)" % (A.find_spec_files(d)[0][0], edit)
m = A.mutation_track(A.find_spec_files(d)[0], d, d, [sys.executable, "-c", run], 0, 30)
print(json.dumps([m["total"], len(m["errored"]), m["not_restored"]]))
"""
NOTE = b"// my note\r\n"
OTHER = b"// rewritten\n"
for label, edit, before, after, want in (
        ("ligne ajoutee au mutant", "%r + s" % NOTE, PAIR, NOTE + PAIR, [2, 1, []]),
        ("editeur ouvert avant la mutation", repr(NOTE + PAIR), PAIR, NOTE + PAIR, [2, 1, []]),
        ("tout recrit", repr(OTHER), PAIR, OTHER, [2, 1, ["a.spec.ts"]])):
    d = tree({"a.spec.ts": before})
    p = subprocess.run([sys.executable, "-c", EDITED, HERE, d, edit], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    check("modifie pendant sa mutation, %s : rien n'est perdu" % label, content(os.path.join(d, "a.spec.ts")), after)
    check("... et le resultat le dit : " + label, json.loads(p.stdout or "null"), want)
    shutil.rmtree(d, ignore_errors=True)

# --- 9. le meme cahier, en anglais, en francais ou avec les alias, donne le meme verdict (#154) --
BOOK = """Feature: f

  @QAIA-US-1-001 @low-confidence
  %s: one
    Given a

  @QAIA-US-1-002
  %s: two
    Given b
"""
TRACED = HEAD + "".join("test('@QAIA-US-1-00%d t', async ({ page }) => {\n%s  await %s;\n});\n"
                        % (n, note, VISIBLE) for n, note in ((1, "%s"), (2, "")))
for first, second in (("Scenario", "Scenario Outline"), ("Scénario", "Plan du scénario"),
                      ("Example", "Scenario Template"), ("Exemple", "Scénario")):
    d = tree({"a.feature": BOOK % (first, second), "a.spec.ts": TRACED % "  // low-confidence\n",
              "sub/b.spec.ts": TRACED % ""})
    try:
        ids = A.collect_feature_ids(os.path.join(d, "a.feature"))
        check("un drapeau ne vaut que pour son scenario : " + first, ids,
              ({"QAIA-US-1-001", "QAIA-US-1-002"}, {"QAIA-US-1-001"}))
        code, out, _ = auto("--tests-dir", os.path.join(d, "sub"), "--testbook", os.path.join(d, "a.feature"))
        check("... et le scenario marque reste reclame : " + first,
              [(f["kind"], f["line"]) for f in out["static"]["findings"] if f["blocking"]],
              [("flag-dropped", 2)])
        shutil.rmtree(os.path.join(d, "sub"))
        code, out, _ = auto("--tests-dir", d, "--testbook", os.path.join(d, "a.feature"))
        check("... la suite qui porte le drapeau passe : " + first, code, 0)
    finally:
        shutil.rmtree(d, ignore_errors=True)

# --- 10. `*.test.*` est lu, et rien n'est ecarte en silence (#155) --------------------------------
EMPTY = "test('vide', async ({ page }) => {});\n"
d = tree({"a.spec.ts": BODY % ("  await %s;" % VISIBLE), "b.test.ts": HEAD + EMPTY,
          "c.test.mts": "import { test } from './fixtures';\n" + EMPTY,
          "d.test.js": "const { test } = require('../base');\n" + EMPTY,
          "vitest.test.ts": "import { test } from 'vitest';\ntest('x', () => {});\n",
          "globals.test.js": "const row = ({ page }) => page;\ntest('adds', () => { expect(1 + 1).toBe(2); page.locator('#x'); });\n",
          "mocha.test.js": "describe('x', () => {\n  it('y', () => {});\n});\n",
          "flow.e2e.ts": "it('z', () => {});\n",
          "pom.test.ts": "import { test, expect } from '../fixtures/base';\ntest('p', async ({ login }) => {});\n",
          "data.test.ts": "import { users } from './fixtures';\ntest('q', () => { snap(users); });\n",
          "ui.spec.tsx": "import { render } from '@testing-library/react';\ntest('r', () => { render(<A/>); });\n",
          "ct.spec.tsx": "import { test } from '@playwright/experimental-ct-react';\ntest('s', async ({ mount }) => {});\n"})
try:
    code, out, _ = auto("--tests-dir", d)
    check("les tests vides des .test.* sont vus", sorted(
        f["file"] for f in out["static"]["findings"] if f["kind"] == "empty-test-body"),
        ["b.test.ts", "c.test.mts", "ct.spec.tsx", "d.test.js", "pom.test.ts"])
    check("chaque fichier ecarte est nomme", [sorted(n["files"]) for n in out["static"]["notes"]
                                             if n["kind"] == "test-files-not-scored"],
          [["data.test.ts", "flow.e2e.ts", "globals.test.js", "mocha.test.js", "ui.spec.tsx", "vitest.test.ts"]])
    check("... et n'est pas pris pour un objet de page", out["static"]["counts"]["raw_selectors"], 0)
    for name in ("a.spec.ts", "c.test.mts", "d.test.js", "pom.test.ts", "ct.spec.tsx"):
        os.remove(os.path.join(d, name))
    check("un dossier de .test.ts seuls est note", auto("--tests-dir", d)[1] is not None, True)
finally:
    shutil.rmtree(d, ignore_errors=True)
d = tree({"a.spec.ts": BODY % ("  await %s;" % VISIBLE)})
check("rien d'ecarte : aucune note", [n for n in auto("--tests-dir", d)[1]["static"]["notes"]
                                      if n["kind"] == "test-files-not-scored"], [])
shutil.rmtree(d, ignore_errors=True)

# --- 11. ce qui ne tourne pas n'est pas compte comme actif (#156) ---------------------------------
ONE = "test('un', async ({ page }) => {\n  %s\n  await " + VISIBLE + ";\n});\n"
TWO = ONE.replace("'un'", "'deux'") % ""


def shape(text):
    """(actifs, sautes, sautables, lignes focalisees) ; note None si rien ne tourne."""
    d = scratch("a.spec.ts", HEAD + text)
    try:
        r = A.static_track(A.find_spec_files(d)[0], [], d, set())
        c = r["counts"]
        return (c.get("tests_active"), c.get("tests_skipped"), c.get("tests_conditionally_skipped", 0),
                [f["line"] for f in r["findings"] if f["kind"] == "focused-test" and f["blocking"]])
    finally:
        shutil.rmtree(d, ignore_errors=True)


GROUP = "test.describe%s('g', () => {\n%s" + ONE % "" + "});\n" + TWO
for label, text, want in (
    ("rien", ONE % "" + TWO, (2, 0, 0, [])),
    ("test.only", (ONE % "").replace("test(", "test.only(") + TWO, (2, 0, 0, [2])),
    ("describe.only", GROUP % (".only", ""), (2, 0, 0, [2])),
    ("describe.serial.only", GROUP % (".serial.only", ""), (2, 0, 0, [2])),
    ("only en commentaire ou en chaine", "// test.only('x')\nconst s = 'test.only(';\n" + TWO, (1, 0, 0, [])),
    ("describe.skip", GROUP % (".skip", ""), (1, 1, 0, [])),
    ("describe.fixme", GROUP % (".fixme", ""), (1, 1, 0, [])),
    ("describe simple", GROUP % ("", ""), (2, 0, 0, [])),
    ("test.skip declare", (ONE % "").replace("test(", "test.skip(") + TWO, (1, 1, 0, [])),
    ("test.fail tourne", (ONE % "").replace("test(", "test.fail(") + TWO, (2, 0, 0, [])),
    ("skip() dans le corps", ONE % "test.skip();" + TWO, (1, 1, 0, [])),
    ("skip() sans point-virgule", ONE % "await page.goto('/')\n  test.skip()" + TWO, (1, 1, 0, [])),
    ("skip(true, raison)", ONE % "test.skip(true, 'bug 12');" + TWO, (1, 1, 0, [])),
    ("test.info().skip()", ONE % "test.info().skip();" + TWO, (1, 1, 0, [])),
    ("skip(condition, raison)", ONE % "test.skip(isMobile, 'non');" + TWO, (2, 0, 1, [])),
    ("if (x) skip()", ONE % "if (isMobile) test.skip();" + TWO, (2, 0, 1, [])),
    ("if (x) a la ligne", ONE % "if (isMobile)\n    test.skip();" + TWO, (2, 0, 1, [])),
    ("if (x) { skip() }", ONE % "if (isMobile) { test.skip(); }" + TWO, (2, 0, 1, [])),
    ("x && skip()", ONE % "isMobile && test.skip();" + TWO, (2, 0, 1, [])),
    ("skip() dans un groupe", GROUP % ("", "  test.skip();\n"), (1, 1, 0, [])),
    ("skip(condition) dans un groupe", GROUP % ("", "  test.skip(({ browserName }) => browserName === 'x', 'r');\n"),
     (2, 0, 1, [])),
    ("skip() dans un beforeEach de groupe",
     GROUP % ("", "  test.beforeEach(async ({ page }, testInfo) => {\n    testInfo.skip();\n  });\n"),
     (1, 1, 0, [])),
    ("skip(condition) en tete de fichier", "test.skip(!process.env.X, 'r');\n" + ONE % "" + TWO, (2, 0, 2, [])),
    ("skip() dans un afterEach", "test.afterEach(() => { test.skip(); });\n" + TWO, (1, 0, 0, [])),
    ("skip() dans une aide", "function aide() {\n  test.skip();\n}\n" + TWO, (1, 0, 0, [])),
    ("test.fail.only", (ONE % "").replace("test(", "test.fail.only(") + TWO, (2, 0, 0, [2])),
    ("return avant skip()", ONE % "if (!isMobile) { return; }\n  test.skip();" + TWO, (2, 0, 1, [])),
    ("return avant skip(), dans un beforeEach",
     "test.beforeEach(async () => {\n  if (!pret) return;\n  test.skip(true, 'r');\n});\n" + TWO, (1, 0, 1, [])),
    ("return test.skip()", ONE % "return test.skip();" + TWO, (1, 1, 0, [])),
    ("beforeEach en une fleche", GROUP % ("", "  test.beforeEach(() => test.skip());\n"), (1, 1, 0, [])),
    ("aide en une fleche, dans le corps", ONE % "const fin = () => test.skip();\n  if (isMobile) fin();" + TWO,
     (2, 0, 1, [])),
    ("aide en une fleche, en tete de fichier", "const fin = () => test.skip();\n" + TWO, (1, 0, 1, [])),
    ("tout saute", ONE % "test.skip();", (0, 1, 0, []))):
    check("actifs, sautes, sautables, focalises : " + label, shape(text), want)

for swap in ("await page.waitForTimeout(9)", "await page.waitForTimeout(9); await " + VISIBLE):
    d = tree({"a.spec.ts": HEAD + (GROUP % (".skip", "")).replace("await " + VISIBLE, swap, 1)})
    code, out, _ = auto("--tests-dir", d)
    check("un test saute n'est ni credite ni reproche", (code, out["static"]["score"]), (0, 100.0))
    shutil.rmtree(d, ignore_errors=True)
HOOK = "test.beforeEach(async ({ page }) => {\n  await page.waitForTimeout(9);\n});\n"
for label, text, want in (
        ("un hook ecrit apres un test saute touche les autres", (ONE % "").replace("test(", "test.skip(") + HOOK + TWO, 1),
        ("un hook de groupe saute ne touche personne", GROUP % (".skip", HOOK), 0),
        ("... ni celui d'un groupe saute par skip()", GROUP % ("", "  test.skip();\n" + HOOK), 0),
        ("un hook de groupe actif touche le fichier", GROUP % ("", HOOK), 2)):
    d = tree({"a.spec.ts": HEAD + text})
    check(label, auto("--tests-dir", d)[1]["static"]["counts"]["tests_with_forbidden_wait"], want)
    shutil.rmtree(d, ignore_errors=True)
d = tree({"a.spec.ts": HEAD + GROUP % (".skip", "")})
code, out, _ = auto("--tests-dir", d)
check("... et la note dit combien ne tournent pas",
      [n["detail"][:14] for n in out["static"]["notes"] if n["kind"] == "skipped-tests"], ["1 of 2 test(s)"])
m = A.mutation_track(A.find_spec_files(d)[0], d, d, [sys.executable, "-c", ""], 0, 30)
check("une assertion jamais lancee n'est pas une survivante", m["total"], 1)
shutil.rmtree(d, ignore_errors=True)
d = tree({"a.spec.ts": HEAD + ONE % "test.skip();"})
code, out, _ = auto("--tests-dir", d)
check("rien ne tourne : pas de note, et pas de vert", (code, out["static"]["score"]), (1, None))
shutil.rmtree(d, ignore_errors=True)

# --- 12. l'option `tag` de Playwright trace un test (#159) ----------------------------------------
END = "async ({ page }) => {\n  await " + VISIBLE + ";\n});\n"
for label, text, want in (
    ("chaine", "test('a', { tag: '@QAIA-US-1-001' }, " + END, ["QAIA-US-1-001"]),
    ("tableau", "test('a', { tag: ['@smoke', '@QAIA-US-1-001', \"@QAIA-US-1-002\"] }, " + END,
     ["QAIA-US-1-001", "QAIA-US-1-002"]),
    ("chaine, plusieurs lignes", "test('a', {\n  tag: '@QAIA-US-1-001',\n}, " + END, ["QAIA-US-1-001"]),
    ("tableau, plusieurs lignes, titre a la ligne",
     "test(\n  'a',\n  {\n    tag: [\n      '@QAIA-US-1-001',\n      '@smoke',\n    ],\n  },\n  " + END, ["QAIA-US-1-001"]),
    ("groupe", "test.describe('g', { tag: '@QAIA-US-1-001' }, () => {\ntest('a', " + END + "});\n", ["QAIA-US-1-001"]),
    ("groupe, plusieurs lignes",
     "test.describe('g', {\n  tag: [\n    '@QAIA-US-1-001',\n  ],\n}, () => {\ntest('a', " + END + "});\n",
     ["QAIA-US-1-001"]),
    ("groupe voisin", "test.describe('g', { tag: '@QAIA-US-1-001' }, () => {});\ntest('a', " + END, []),
    ("annotation, pas etiquette", "test('a', { annotation: { type: 'x', description: '@QAIA-US-1-001' } }, " + END, []),
    ("etiquette commentee", "test('a', { /* tag: '@QAIA-US-1-001' */ }, " + END, []),
):
    d = scratch("a.spec.ts", HEAD + text)
    r = A.static_track(A.find_spec_files(d)[0], [], d, {"QAIA-US-1-001", "QAIA-US-1-002"}, profile="qaia")
    missing = {f["detail"] for f in r["findings"] if f["kind"] == "scenario-without-test"}
    check("etiquette lue : " + label, (sorted({"QAIA-US-1-001", "QAIA-US-1-002"} - missing), r["counts"]["tests"]),
          (want, 1))
    check("... et le test est trace ou non : " + label,
          "untraceable-test" in [f["kind"] for f in r["findings"]], not want)
    shutil.rmtree(d, ignore_errors=True)
for tags, want in (("'@low-confidence', '@QAIA-US-1-001'", []), ("'@QAIA-US-1-001'", ["flag-dropped"])):
    d = scratch("a.spec.ts", HEAD + "test.describe('g', { tag: [%s] }, () => {\ntest('a', %s});\n" % (tags, END))
    r = A.static_track(A.find_spec_files(d)[0], [], d, {"QAIA-US-1-001"}, {"QAIA-US-1-001"})
    check("drapeau herite du groupe : " + tags, [f["kind"] for f in r["findings"] if f["blocking"]], want)
    shutil.rmtree(d, ignore_errors=True)
check("des options sur plusieurs lignes ne remplissent pas un test vide",
      suite(HEAD + "test('a', {\n  tag: '@smoke',\n}, async ({ page }) => {\n});\n"), (0, ["empty-test-body", NONE]))

# --- 13. le plafond de mutations se repartit, et le resultat dit ce qu'il laisse (#160) -----------
MANY = HEAD + "test('x', async ({ page }) => {\n" + "  await %s;\n" % VISIBLE * 10 + "});\n"
d = tree({"a.spec.ts": MANY, "b.spec.ts": MANY, "z/c.spec.ts": BODY % ("  await %s;" % VISIBLE)})
try:
    specs = A.find_spec_files(d)[0]
    probe = os.path.join(d, "probe.py")
    with open(probe, "w", encoding="utf-8") as fh:
        fh.write("import glob, sys\nfor p in glob.glob(sys.argv[1] + '/**/*.ts', recursive=True):\n"
                 "    for i, ln in enumerate(open(p)):\n        if 'toBeHidden' in ln:\n"
                 "            open(sys.argv[1] + '/vus', 'a').write('%s:%d ' % (p[-9:-8] + p[-9:], i))\n")

    def tested(cap):
        open(os.path.join(d, "vus"), "w").close()
        m = A.mutation_track(specs, d, d, [sys.executable, probe, d], cap, 30)
        with open(os.path.join(d, "vus")) as fh:
            return m, fh.read().split()

    m, seen = tested(5)
    check("cinq mutations sur trois fichiers : 2, 2, 1",
          [sum(name in s for s in seen) for name in ("a.spec", "b.spec", "c.spec")], [2, 2, 1])
    check("... pas seulement le debut du fichier", [s.split(":")[1] for s in seen if "a.spec" in s], ["2", "7"])
    check("... les memes a la passe suivante", tested(5)[1], seen)
    check("... la note compte les assertions laissees", [n["detail"][:49] for n in m.get("notes", [])],
          ["16 of 21 mutable assertion(s) were NOT tested, an"])
    m, seen = tested(2)
    check("moins de mutations que de fichiers : le fichier oublie est nomme",
          (m["total"], "1 of 3 file(s) were not touched at all: " in str(m.get("notes"))), (2, True))
    m, seen = tested(0)
    check("sans plafond : tout, et aucune note", (len(seen), m.get("notes")), (21, []))
finally:
    shutil.rmtree(d, ignore_errors=True)

# --- 14. une faute d'appel est une ligne `BROKEN:`, jamais une trace (#147) -----------------------
d = tree({"a.spec.ts": BODY % ("  await %s;" % VISIBLE)})
for args in (["--testbook"], ["--tests-dir"], ["--profile"], ["--out"], ["--run-cmd"], ["--run-cwd"],
             ["--max-mutations"], ["--timeout"], ["--profile", "x"], ["--max-mutations", "-1"],
             ["--testbook", os.path.join(d, "absent")], ["--out", os.path.join(d, "absent", "r.json")],
             ["--run-cmd", 'npx "playwright']):
    code, out, err = auto("--tests-dir", d, *args)
    check("faute d'appel : " + " ".join(args[:2]).replace(d, ""),
          (code, out, err.startswith("BROKEN: "), len(err.splitlines())), (2, None, True, 1))
code, out, err = auto()
check("aucun argument", (code, err.startswith("BROKEN: ")), (2, True))
check("--help sort en 0", auto("--help")[0], 0)
check("un appel correct passe toujours", auto("--tests-dir", d)[0], 0)
shutil.rmtree(d, ignore_errors=True)

# --- 15. chaque declaration est lue, ou annoncee comme non lue (#158) -----------------------------
RUN = "async ({ page }) => {\n  await " + VISIBLE + ";\n});\n"


def declared(text):
    """(titres, lignes) des tests lus, lignes des `test(` non lus."""
    tests, unread = A.read_tests(*A.mask_js(text))
    return [(t["title"], t["line"]) for t in tests], unread


for label, text, want in (
    ("boucle, titre variable", "for (const c of cases) test(c.name, " + RUN, ([("<variable title: c.name>", 1)], [])),
    ("boucle, titre a la ligne", "for (const c of cases) {\n  test(\n    c.name,\n    " + RUN + "}\n",
     ([("<variable title: c.name>", 2)], [])),
    ("forEach en une ligne", "cases.forEach(c => test(c.name, " + RUN, ([("<variable title: c.name>", 1)], [])),
    ("titre litteral a la ligne", "test(\n  'un titre long',\n  " + RUN, ([("un titre long", 1)], [])),
    ("titre concatene", "test('cas ' + c.id, " + RUN, ([("<variable title: 'cas ' + c.id>", 1)], [])),
    ("titre appele avec une virgule", "test(name(a, 'b'), " + RUN, ([("<variable title: name(a, 'b')>", 1)], [])),
    ("rappel nomme", "test(c.name, runCase);\n", ([("<variable title: c.name>", 1)], [])),
    ("test.only variable", "test.only(c.name, " + RUN, ([("<variable title: c.name>", 1)], [])),
    ("test.skip variable, declare", "test.skip(c.name, " + RUN, ([("<variable title: c.name>", 1)], [])),
    ("test.skip(condition) : un saut, pas un test", "test.skip(isMobile, 'non');\n", ([], [])),
    ("regex.test, methode et fonction : pas des tests",
     "/x/.test(a, b);\nconst o = re.test(s, 1);\nfunction test(a, b) {}\n", ([], [])),
    ("groupe et etape : pas des tests", "test.describe(g, () => {});\ntest.step(s, () => {});\n", ([], [])),
    ("commentaire et chaine", "// test(a, b)\nconst s = 'test(a, b)';\n", ([], [])),
    ("methode nommee test : pas un test", "class P {\n  async test(a, b) {\n  }\n  test(a: string, b): void {\n  }\n}\n",
     ([], [])),
    ("modificateur inconnu : non lu", "test.sequential('a', () => {});\n", ([], [1])),
    ("arguments etales : non lu", "test(...args);\n", ([], [1])),
    ("sans titre : non lu", "test(async ({ page }) => {});\n", ([], [1])),
    ("deux sur une ligne : le second est annonce", "test('a', () => {}); test('b', () => {});\n", ([("a", 1)], [1])),
):
    check("declaration lue : " + label, declared(text), want)

d = tree({"a.spec.ts": HEAD + "test('fixe', " + RUN + "for (const c of cases) test(c.name, " + RUN
                       + "test(`cas ${c.id}`, " + RUN + "test(...args);\n"})
try:
    code, out, _ = auto("--tests-dir", d, "--profile", "qaia")
    counts, notes = out["static"]["counts"], {n["kind"]: n["detail"] for n in out["static"]["notes"]}
    check("les tests de boucle sont comptes, l'appel non lu aussi",
          (counts["tests"], counts["tests_with_real_assertion"], counts["tests_unread"]), (3, 3, 1))
    check("... l'appel non lu est nomme", "a.spec.ts:11" in notes.get("unread-test-calls", ""), True)
    check("... et les titres calcules aussi", notes.get("variable-titles", "")[:16], "2 of 3 test(s) h")
    check("un titre calcule sans reference n'est pas reproche",
          [f["line"] for f in out["static"]["findings"] if f["kind"] == "untraceable-test"], [2])
    # Le faux lanceur note ses arguments : filtrer sur un titre calcule ne selectionnerait rien.
    probe = os.path.join(d, "probe.py")
    with open(probe, "w", encoding="utf-8") as fh:
        fh.write("import sys\nopen(%r, 'a').write(' '.join(sys.argv[1:]) + '|')\n" % os.path.join(d, "vus"))
    A.mutation_track(A.find_spec_files(d)[0], d, d, [sys.executable, probe], 0, 30)
    with open(os.path.join(d, "vus")) as fh:
        check("seul un titre litteral filtre la mutation", fh.read().split("|")[:-1], ["", "--grep fixe", "", ""])
finally:
    shutil.rmtree(d, ignore_errors=True)
d = tree({"a.spec.ts": HEAD + "test(...args);\n"})
code, out, _ = auto("--tests-dir", d)
check("rien de lu : pas de note, et l'appel est nomme", (out["static"]["score"], "unread-test-calls" in
      [n["kind"] for n in out["static"]["notes"]]), (None, True))
shutil.rmtree(d, ignore_errors=True)
d = tree({"a.spec.ts": HEAD + "test(c.name, " + RUN})
code, out, _ = auto("--tests-dir", d, "--profile", "qaia")
check("tous les titres calcules : la tracabilite n'est pas evaluee, jamais zero",
      ("traceability" in out["static"]["budget"], "traceability" in out["static"]["scoreScope"]["excluded"]), (False, True))
shutil.rmtree(d, ignore_errors=True)

d = tree({"a.spec.ts": HEAD + "test('JIRA-12 lu', " + RUN + "for (const c of cases) test(c.name, runCase);\n"
                       "async function runCase({ page }) {\n  " + "await " + VISIBLE + ";\n}\n"})
code, out, _ = auto("--tests-dir", d)
check("un corps passe par son nom n'est ni credite ni reproche",
      (code, out["static"]["score"], [n["detail"][:16] for n in out["static"]["notes"] if n["kind"] == "bodies-not-read"]),
      (0, 100.0, ["1 of 2 test(s) p"]))
shutil.rmtree(d, ignore_errors=True)
d = tree({"a.spec.ts": HEAD + "import { a } from './x';\ntest('a', a);\n"})
code, out, _ = auto("--tests-dir", d)
check("aucun corps lu : pas de note, jamais 100", (code, out["static"]["score"], [n["kind"] for n in out["static"]["notes"]]),
      (1, None, ["bodies-not-read"]))
shutil.rmtree(d, ignore_errors=True)
for title, want in (("TC1.title", False), ("`${TC1.id} x`", False), ("'TC-12 ' + c.name", True), ("`TC-12 ${c.name}`", True)):
    d = tree({"a.spec.ts": HEAD + "test('y', " + RUN + "test(" + title + ", " + RUN})
    check("reference dans un titre calcule : " + title,
          "traceability" in auto("--tests-dir", d)[1]["static"]["budget"], want)
    shutil.rmtree(d, ignore_errors=True)
# Sans filtre, un rouge venu d'ailleurs n'est pas une mutation tuee.
FLAKY = ("import os, sys\np = %r\nn = os.path.exists(p)\nopen(p, 'w').close()\n"
         "red = 'toBeHidden' in open(%r).read()\n%s\n")
for label, ending, want in (("suite rouge des la seconde passe", "sys.exit(1 if n else 0)", (0, 1)),
                            ("rouge du seul mutant", "sys.exit(1 if red else 0)", (1, 0)),
                            ("rouge d'ailleurs, dans un rapport qui nomme la ligne", "print('ok a.spec.ts:3:9'); sys.exit(1 if n else 0)", (0, 1))):
    d = tree({"a.spec.ts": HEAD + "test(c.name, " + RUN})
    probe = os.path.join(d, "probe.py")
    with open(probe, "w", encoding="utf-8") as fh:
        fh.write(FLAKY % (os.path.join(d, "deja"), os.path.join(d, "a.spec.ts"), ending))
    m = A.mutation_track(A.find_spec_files(d)[0], d, d, [sys.executable, probe], 0, 30)
    check("mutation sans filtre, " + label, (m["killed"], len(m["errored"])), want)
    shutil.rmtree(d, ignore_errors=True)

# --- 16. toutes les assertions sous condition (#157) ----------------------------------------------
SEEN = "await " + VISIBLE + ";"
for label, body, want in (
    ("if", "if (await x.isVisible()) { %s }", True),
    ("if sans accolades", "if (await x.isVisible())\n    %s", True),
    ("if puis action", "if (a) { %s }\n  await page.click('b');", True),
    ("if / else if sans else", "if (a) { %s } else if (b) { %s }", True),
    ("else muet", "if (a) { %s } else { console.log('absent'); }", True),
    ("if imbriques", "if (a) { if (b) { %s } else { %s } }", True),
    ("a && expect", "a && (%s);", True),
    ("assertion dehors aussi", "if (a) { %s }\n  %s", False),
    ("if / else complet", "if (a) { %s } else { %s }", False),
    ("else qui echoue", "if (a) { %s } else { throw new Error('absent'); }", False),
    ("else qui saute le test", "if (a) { %s } else { test.skip(); }", False),
    ("condition verifiee par throw", "if (!a) throw new Error('non');\n  if (b) { %s }", False),
    ("if imbriques complets", "if (a) { if (b) { %s } else { %s } } else { %s }", False),
    ("if sans assertion", "if (a) { await page.click('b'); }\n  %s", False),
    ("boucle : hors de portee", "for (const l of links) { %s }", False),
    ("attente qui leve, dans la condition", "if ((await page.waitForResponse('/x')).ok()) { %s }", False),
    ("attente avalee, dans la condition", "if (await page.waitForSelector('#x').catch(() => null)) { %s }", True),
    ("sonde booleenne dans la condition", "if (await checkVisible(page)) { %s }", True),
    ("aide qui verifie", "if (a) { %s }\n  await expectHeading(page);", False),
):
    d = scratch("a.spec.ts", BODY % ("  " + body.replace("%s", SEEN if "&&" not in body else SEEN[:-1])))
    r = A.static_track(A.find_spec_files(d)[0], [], d, set())
    check("sous condition : " + label, [(f["line"], f["blocking"]) for f in r["findings"]
                                        if f["kind"] == "conditional-assertion"], [(2, False)] if want else [])
    shutil.rmtree(d, ignore_errors=True)

# --- 17. `--run-cmd` se decoupe pareil des deux cotes, sauf l'antislash (#207) ---------------------
for text, windows, want in (
    ('python "dossier été/runner.py"', True, ["python", "dossier été/runner.py"]),
    ('"C:\\Program Files\\node\\npx.cmd" playwright test', True,
     ["C:\\Program Files\\node\\npx.cmd", "playwright", "test"]),
    ('python runner.py --grep "deux mots"', True, ["python", "runner.py", "--grep", "deux mots"]),
    ("C:\\outils\\py.exe a#b", True, ["C:\\outils\\py.exe", "a#b"]),
    ('python "deux mots" a\\ b', False, ["python", "deux mots", "a b"]),
    ("", True, []), ("", False, []),
):
    check("--run-cmd %r, windows=%s" % (text, windows), A.split_command(text, windows), want)

if failures:
    print("selfcheck_false_verdicts: %d ECHEC(S)\n" % len(failures))
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print("selfcheck_false_verdicts: ok")

#!/usr/bin/env python3
"""Self-check for spec_suite_drift.py, on fixtures built in a temporary directory.

Two directions, because a detector that fires on everything discriminates nothing:

  DRIFTING  -- a specification and a suite that disagree in the three ways the tool names.
               Each rule must fire, exactly once, on the planted line.
  CLEAN     -- a specification and a suite that agree. Nothing may fire.

The founding case is `realworld-apps/realworld` (2026-08-09): the spec promises 409 on
`POST /users`, the suite mocks that exact case as 400, and no test exercises 409. Both halves
look self-consistent from inside, which is why only a cross-comparison finds it.

Run: python eval/tools/selfcheck_spec_suite_drift.py
Exits non-zero on the first failure.
"""
import io
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_suite_drift as D  # noqa: E402

failures = []


def check(label, got, want):
    if got != want:
        failures.append("%s\n    got:  %r\n    want: %r" % (label, got, want))


SPEC = """
openapi: 3.0.0
info: {title: fixture, version: '1'}
paths:
  /users:
    post:
      responses:
        '201': {description: created}
        '409': {description: conflict}
  /articles/{slug}:
    get:
      responses:
        '200': {description: ok}
        '404': {description: missing}
"""

DRIFTING = """
import { test, expect } from '@playwright/test';

test('registration rejects a duplicate email', async ({ page }) => {
  await page.goto('/register');
  await mockApiError(page, '/users', 400, { errors: { email: ['is already taken'] } });
  await page.click('button[type="submit"]');
});

test('an unknown article shows a message', async ({ page }) => {
  await page.route('/api/articles/some-slug', r => r.fulfill({ status: 404 }));
  await expect(page.locator('.msg')).toBeVisible();
});

test('the newsletter endpoint is reachable', async ({ page }) => {
  await page.route('/api/newsletter', r => r.fulfill({ status: 200 }));
});
"""

CLEAN = """
import { test, expect } from '@playwright/test';

test('registration rejects a duplicate email', async ({ page }) => {
  await mockApiError(page, '/users', 409, { errors: { email: ['is already taken'] } });
  await expect(page.locator('.msg')).toBeVisible();
});

test('an unknown article shows a message', async ({ page }) => {
  await page.route('/api/articles/some-slug', r => r.fulfill({ status: 404 }));
  await expect(page.locator('.msg')).toBeVisible();
});
"""


def run(suite_src):
    tmp = tempfile.mkdtemp(prefix="qaia-drift-")
    try:
        spec = os.path.join(tmp, "openapi.yml")
        io.open(spec, "w", encoding="utf-8", newline="\n").write(SPEC)
        tests = os.path.join(tmp, "tests")
        os.makedirs(tests)
        io.open(os.path.join(tests, "a.spec.ts"), "w", encoding="utf-8", newline="\n").write(suite_src)
        declared = D.load_spec(spec)
        if declared is None:
            # Sans PyYAML, `load_spec` rend None et le documente par un BROKEN sur stderr.
            # `compare(None, ...)` faisait alors `path in None` -> TypeError : le selfcheck
            # mourait sur une trace au lieu du code 2 qu'il est cense rapporter.
            print("BROKEN: PyYAML absent -- selfcheck non concluant (pip install pyyaml)",
                  file=sys.stderr)
            sys.exit(2)
        pairs, seen, all_status, files_read, files_skipped, _unread = D.scan_suite(tests)
        run.last_counts = (files_read, files_skipped, len(all_status))
        return D.compare(declared, pairs, seen, all_status)[0]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# --- 1. path normalisation ------------------------------------------------------------------
check("an /api prefix is stripped", D.norm("/api/users"), "/users")
check("a template parameter collapses", D.norm("/api/articles/{slug}"), "/articles/{}")
check("a JS interpolation collapses", D.norm("/articles/${slug}"), "/articles/{}")
# A wildcard is a SEGMENT, not its absence: shaving `/profiles/*` to `/profiles` matched no
# template and produced a false `path-not-in-spec` on the founding target.
check("a wildcard segment becomes a parameter", D.norm("/api/profiles/*"), "/profiles/{}")
check("a query string is dropped", D.norm("/articles?limit=5"), "/articles")

# --- 2. concrete paths resolve to their template --------------------------------------------
declared = {"/articles/{}": {"200"}, "/users": {"201"}}
check("a concrete segment resolves", D.resolve("/articles/some-slug", declared), "/articles/{}")
check("an exact path resolves to itself", D.resolve("/users", declared), "/users")
check("a different arity does not resolve", D.resolve("/articles/a/b", declared), None)
check("an unknown path resolves to nothing", D.resolve("/newsletter", declared), None)

# --- 3. the drifting pair: each rule fires, exactly once -------------------------------------
found = run(DRIFTING)
by_rule = {}
for f in found:
    by_rule.setdefault(f["rule"], []).append(f)

check("the undeclared status is reported once", len(by_rule.get("undeclared-status", [])), 1)
if by_rule.get("undeclared-status"):
    f = by_rule["undeclared-status"][0]
    check("...on /users", f["path"], "/users")
    check("...for the 400 the suite mocks", f["status"], "400")

check("the unexercised status is reported once", len(by_rule.get("unexercised-status", [])), 1)
if by_rule.get("unexercised-status"):
    check("...and it is the 409 the spec promises", by_rule["unexercised-status"][0]["status"], "409")

check("the path absent from the spec is reported once", len(by_rule.get("path-not-in-spec", [])), 1)
if by_rule.get("path-not-in-spec"):
    check("...and it is /newsletter", by_rule["path-not-in-spec"][0]["path"], "/newsletter")

# `page.goto('/register')` is a page route, not an endpoint. Counting it made the block cite two
# paths, which the conservative pairing then skipped -- silencing the very finding above.
check("a navigation route is never reported as an endpoint",
      [f for f in found if f["path"] == "/register"], [])

# --- 4. the clean pair: nothing fires ---------------------------------------------------------
check("an agreeing spec and suite produce no finding", run(CLEAN), [])

# --- 5. un parse vide ne produit JAMAIS de verdict --------------------------------------------
#
# Trouve le 2026-08-24 en pointant cet outil sur du logiciel tiers. Un repertoire ne contenant
# AUCUN fichier de test lisible rendait trois `unexercised-status` affirmatifs : la regle est
# vraie et vide, l'outil ne mesure plus la suite mais sa propre cecite. Sur quatre projets
# etrangers, 11 constats sur 11 etaient de cette espece.
#
# Le refus vit dans `main()`, donc il se teste par la ligne de commande : le tester au niveau
# des fonctions aurait valide la logique de comparaison sans jamais toucher la garde.
import json as _json          # noqa: E402
import subprocess as _sp      # noqa: E402

_tmp5 = tempfile.mkdtemp()
try:
    _spec = os.path.join(_tmp5, "openapi.yml")
    io.open(_spec, "w", encoding="utf-8", newline="\n").write(SPEC)

    def _run_cli(tests_dir):
        p = _sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                  "spec_suite_drift.py"),
                     "--spec", _spec, "--tests-dir", tests_dir],
                    capture_output=True, text=True)
        data = _json.loads(p.stdout) if p.stdout.strip().startswith("{") else None
        return p.returncode, data

    # (a) repertoire sans le moindre fichier de test
    _empty = os.path.join(_tmp5, "empty")
    os.makedirs(_empty)
    io.open(os.path.join(_empty, "README.md"), "w", encoding="utf-8").write("rien")
    code, data = _run_cli(_empty)
    check("un repertoire sans test rend UNCOMPARABLE", data and data["verdict"], "UNCOMPARABLE")
    check("...et AUCUN constat", data and data["findings"], [])
    check("...et un code de sortie distinct du vert comme du rouge", code, 3)
    # Le MOTIF, pas seulement le verdict. Les deux conditions du refus se recouvrent -- zero
    # fichier lu implique zero code reconnu -- si bien qu'une mutation neutralisant la premiere
    # survivait : la seconde rattrapait le cas et rendait le meme verdict sous un motif faux.
    # « Il n'y a pas de suite » et « la suite parle une langue que je ne lis pas » appellent deux
    # actions differentes chez le lecteur ; les confondre vide le refus de son utilite.
    check("...et le motif dit qu'il n'y avait AUCUN fichier lisible",
          bool(data and "no test file this tool can read" in (data["uncomparableReason"] or "")),
          True)

    # (b) des fichiers de test que ce lecteur ne sait pas lire (Go, Python)
    _foreign = os.path.join(_tmp5, "foreign")
    os.makedirs(_foreign)
    io.open(os.path.join(_foreign, "api_test.go"), "w", encoding="utf-8").write(
        "package main\nfunc TestBan(t *testing.T) { assertStatus(t, resp, 400) }\n")
    code, data = _run_cli(_foreign)
    check("des tests dans un langage non lu rendent UNCOMPARABLE",
          data and data["verdict"], "UNCOMPARABLE")
    check("...et ils sont COMPTES comme ignores, pas passes sous silence",
          bool(data and data["counts"]["suite_files_skipped_unreadable"]), True)

    # (c) des fichiers lus mais dont aucune facon d'affirmer un statut n'est reconnue
    _idiom = os.path.join(_tmp5, "idiom")
    os.makedirs(_idiom)
    io.open(os.path.join(_idiom, "a.spec.ts"), "w", encoding="utf-8").write(
        "test('ban a user', async () => {\n"
        "  const res = await api.post('/v1/ban');\n"
        "  assertOk(res);\n"
        "});\n")
    code, data = _run_cli(_idiom)
    check("un fichier lu sans aucun code HTTP reconnu rend UNCOMPARABLE",
          data and data["verdict"], "UNCOMPARABLE")
    check("...et le compte de fichiers LUS le prouve",
          bool(data and data["counts"]["suite_files_read"]), True)
    check("...et le motif dit que c'est la FACON D'AFFIRMER qui n'est pas reconnue",
          bool(data and "NO HTTP code recognised" in (data["uncomparableReason"] or "")), True)

    # (d) contre-epreuve : une suite lisible doit toujours etre comparee, sinon la garde a
    # simplement eteint l'outil au lieu de le rendre honnete.
    _ok = os.path.join(_tmp5, "ok")
    os.makedirs(_ok)
    io.open(os.path.join(_ok, "a.spec.ts"), "w", encoding="utf-8", newline="\n").write(DRIFTING)
    code, data = _run_cli(_ok)
    check("une suite lisible est bel et bien comparee", data and data["verdict"], "compared")
    check("...et rend ses ecarts", bool(data and data["findings"]), True)
finally:
    shutil.rmtree(_tmp5, ignore_errors=True)

# --- 6. ce que la specification declare autrement qu'en toutes lettres (#161, #162, #163, #147) --
#
# Par `main()`, comme la section 5 : c'est le code de sortie et le JSON que lit l'appelant. Dans
# le meme processus, parce que `mutate_guards.py` rejoue ce fichier a chaque mutation. Chaque cas
# corrige a sa contre-epreuve, sinon « ne plus accuser » s'obtiendrait en eteignant la regle.
import contextlib             # noqa: E402


def main_of(*argv):
    """(code de sortie, stdout, stderr) de l'outil lance avec `argv`."""
    out, err, saved = io.StringIO(), io.StringIO(), sys.argv
    sys.argv = ["spec_suite_drift.py"] + list(argv)
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = D.main()
            except SystemExit as exc:
                code = exc.code
    finally:
        sys.argv = saved
    return code, out.getvalue(), err.getvalue()


def cli(files, *calls):
    """Ecrit `files` (chemin relatif -> texte) et une suite d'un test par (chemin, code)."""
    tmp = tempfile.mkdtemp(prefix="qaia-drift-")
    try:
        suite = "".join("test('t%d', async ({ page }) => {\n  await mockApi(page, '%s', %d);\n});\n"
                        % (i, path, status) for i, (path, status) in enumerate(calls))
        for rel, text in dict(files, **{"specs/tests/a.spec.ts": suite}).items():
            full = os.path.join(tmp, *rel.split("/"))
            if not os.path.isdir(os.path.dirname(full)):
                os.makedirs(os.path.dirname(full))
            io.open(full, "w", encoding="utf-8", newline="\n").write(text)
        code, stdout, stderr = main_of("--spec", os.path.join(tmp, "specs", "openapi.yml"),
                                       "--tests-dir", os.path.join(tmp, "specs", "tests"))
        data = _json.loads(stdout) if stdout.startswith("{") else {}
        data["exit"], data["stderr"] = code, stderr
        data["found"] = [(f["rule"], f["path"], f["status"]) for f in data.get("findings", [])]
        data["excluded"] = [e["path"] for e in data.get("excludedPaths", [])]
        return data
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def spec(paths, head=""):
    return {"specs/openapi.yml": "openapi: 3.0.0\n%spaths:\n%s" % (head, paths)}


def item(path, *codes):
    return "  %s:\n    get:\n      responses:\n%s" % (
        path, "".join("        '%s': {description: x}\n" % c for c in codes))


# 6a. plages et `default` (#161)
r = cli(spec(item("/users", "200", "4XX")), ("/users", 409))
check("4XX covers a 409", (r["exit"], r["found"]), (0, []))
r = cli(spec(item("/users", "200", "4xx")), ("/users", 409))
check("...in lower case too", (r["exit"], r["found"]), (0, []))
r = cli(spec(item("/users", "200", "4XX")), ("/users", 409), ("/users", 302))
check("4XX does not cover a 302", r["found"], [("undeclared-status", "/users", "302")])
r = cli(spec(item("/users", "200", "4XX")), ("/users", 200))
check("a range no test exercises is reported", r["found"], [("unexercised-status", "/users", "4XX")])
r = cli(spec(item("/users", "200", "default")), ("/users", 404))
check("default covers a 404", (r["exit"], r["found"]), (0, []))
check("...and says the link is less precise",
      [(n["path"], n["status"]) for n in r.get("notes", [])], [("/users", "404")])
r = cli(spec(item("/users", "200", "404", "default")), ("/users", 404))
check("no note when the code itself is declared", r.get("notes"), [])

# 6b. prefixe declare par `servers` ou `basePath` (#162)
V1 = "servers: [{url: 'https://api.example.com/v1'}]\n"
ITEMS = item("/items", "200", "404")
r = cli(spec(ITEMS, V1), ("/v1/items", 404))
check("a declared server prefix is removed", (r["exit"], r["found"]), (0, []))
r = cli(spec(ITEMS, V1), ("/items", 404))
check("...and a suite that omits it still matches", (r["exit"], r["found"]), (0, []))
r = cli(spec(ITEMS, V1), ("/v1/items", 409), ("/v1/items", 404))
check("...without hiding an undeclared status", r["found"], [("undeclared-status", "/items", "409")])
r = cli(spec(ITEMS, V1), ("/v2/items", 404))
check("an undeclared prefix stays reported", r["found"], [("path-not-in-spec", "/v2/items", "")])
r = cli(spec(ITEMS, V1), ("/v1items", 404))
check("...and the prefix stops at a segment", r["found"], [("path-not-in-spec", "/v1items", "")])
r = cli(spec(ITEMS), ("/v1/items", 404))
check("...nor is it removed when no server declares it",
      r["found"], [("path-not-in-spec", "/v1/items", "")])
r = cli({"specs/openapi.yml": "swagger: '2.0'\nbasePath: /v1\npaths:\n" + ITEMS}, ("/v1/items", 404))
check("Swagger 2 basePath is removed", (r["exit"], r["found"]), (0, []))
VARS = ("servers:\n  - url: '{scheme}://{host}/{version}'\n    variables:\n"
        "      scheme: {default: https}\n      host: {default: a.example.com}\n"
        "      version: {default: v1, enum: [v1, v2]}\n")
r = cli(spec(ITEMS, VARS), ("/v2/items", 404))
check("server variables take their declared values", (r["exit"], r["found"]), (0, []))
r = cli(spec(ITEMS, VARS), ("/v3/items", 404))
check("...and no other", r["found"], [("path-not-in-spec", "/v3/items", "")])
r = cli(spec(item("/{tenant}/items", "200", "409") + ITEMS, V1), ("/v1/items", 404), ("/x/items", 409))
check("the prefix is not mistaken for a path parameter", (r["exit"], r["found"]), (0, []))

# Trouves en relisant #162 : un prefixe declare restait signale.
for url, path in (("https://api.example.com/api/v1", "/api/v1/items"), ("/api/v1", "/api/v1/items"),
                  ("./v1", "/v1/items"), ("../v1", "/v1/items"), ("v1/", "/v1/items"),
                  ("https://api.example.com/apiary", "/apiary/items")):
    r = cli(spec(ITEMS, "servers: [{url: '%s'}]\n" % url), (path, 404))
    check("server %s is removed from %s" % (url, path), (r["exit"], r["found"]), (0, []))
r = cli({"specs/openapi.yml": "swagger: '2.0'\nbasePath: /api/v1\npaths:\n" + ITEMS}, ("/api/v1/items", 404))
check("basePath /api/v1 is removed", (r["exit"], r["found"]), (0, []))
r = cli(spec(item("/", "200", "404"), V1), ("/v1", 404))
check("the prefix alone is the path `/`", (r["exit"], r["found"]), (0, []))
r = cli(spec(ITEMS, V1), ("/v1", 404), ("/items", 404))
check("...only when the specification declares `/`", r["found"], [("path-not-in-spec", "/v1", "")])
# Une valeur de variable est un scalaire et n'est jamais relue : sans cela, quelques lignes de YAML
# (alias imbriques, variables qui se citent) remplissaient la memoire. Tailles bornees ici expres.
r = cli(spec(ITEMS, "servers:\n  - url: 'https://a/{v}'\n    variables: {v: {default: [v1]}}\n"),
        ("/items", 404))
check("a variable that is not a scalar is ignored", (r["exit"], r["found"]), (0, []))
check("...and never written out", D.server_bases(
    {"servers": [{"url": "/{v}", "variables": {"v": {"default": ["x"]}}}]}), {"/{}"})
check("a variable quoting another is not expanded again", D.server_bases(
    {"servers": [{"url": "/{a}", "variables": {"a": {"default": "{b}{b}"}, "b": {"default": "z"}}}]}),
    {"/{}{}"})

# Une variable sans valeur connue laisse un segment libre, essaye en dernier (#203).
FREE = "servers: [{url: 'https://a/{env}/v1', variables: {env: {description: x}}}]\n"
r = cli(spec(ITEMS, FREE), ("/staging/v1/items", 404))
check("a server variable without a value still removes its prefix", (r["exit"], r["found"]), (0, []))
r = cli(spec(ITEMS, FREE), ("/staging/v2/items", 404), ("/items", 404))
check("...but not a prefix that differs elsewhere", r["found"], [("path-not-in-spec", "/staging/v2/items", "")])
r = cli(spec(ITEMS + item("/shop/v1/items", "200", "409"), FREE), ("/shop/v1/items", 409), ("/items", 404))
check("...and a path the specification declares in full wins", (r["exit"], r["found"]), (0, []))

_both = {"declared": {"/items": {"404"}, "/{}/items": {"409"}}, "excluded": {}}
check("...and the longest free prefix wins, whatever the order", [D.locate("/staging/v1/items", dict(_both, bases=b))
      for b in (["/{}", "/{}/v1"], ["/{}/v1", "/{}"])], ["/items"] * 2)

# 6c. chemins decrits par `$ref` (#163)
OK = item("/ok", "200", "404")
GET = "get:\n  responses:\n    '200': {description: x}\n    '404': {description: x}\n"


def ref(path, target):
    return "  %s: {$ref: '%s'}\n" % (path, target)


r = cli(dict(spec(ref("/items", "./paths/items.yml")), **{"specs/paths/items.yml": GET}), ("/items", 404))
check("a neighbouring file is read", (r["exit"], r["found"]), (0, []))
r = cli(dict(spec(ref("/items", "./paths/items.yml")), **{"specs/paths/items.yml": GET}),
        ("/items", 409), ("/items", 404))
check("...and its codes are compared", r["found"], [("undeclared-status", "/items", "409")])
r = cli(spec(ref("/items", "#/components/pathItems/a~1b%7Bc%7D"),
             "components:\n  pathItems:\n    'a/b{c}':\n      get: {responses: {'404': {description: x}}}\n"),
        ("/items", 404))
check("an internal pointer is followed, escapes included", (r["exit"], r["found"]), (0, []))
r = cli(dict(spec(ref("/items", "a/one.yml#/x")),
             **{"specs/a/one.yml": "x: {$ref: '../b/two.yml'}\n", "specs/b/two.yml": GET}), ("/items", 404))
check("a chain resolves from the file that holds it", (r["exit"], r["found"]), (0, []))
r = cli(dict(spec("  /items:\n    get: {$ref: op.yml}\n"),
             **{"specs/op.yml": "responses: {'404': {description: x}}\n"}), ("/items", 404))
check("an operation held by $ref is read", (r["exit"], r["found"]), (0, []))
r = cli(dict(spec("  /items:\n    get:\n      responses: {$ref: r.yml, 404: {description: x}}\n"),
             **{"specs/r.yml": "200: {description: x}\n"}), ("/items", 404))
check("codes written beside a $ref, as YAML integers, are kept", (r["exit"], r["found"]), (0, []))
r = cli({"specs/openapi.yml": "openapi: 3.0.0\npaths: {$ref: all.yml}\n", "specs/all.yml":
         "/items:\n  get: {responses: {'404': {description: x}}}\n"}, ("/items", 404))
check("a `paths` block held by $ref is read", (r["exit"], r["found"]), (0, []))

for label, target, why in (
        ("remote", "https://example.invalid/items.yml", "remote reference"),
        ("remote without a scheme", "//example.invalid/items.yml", "remote reference"),
        ("file: URL", "file:///etc/hostname", "remote reference"),
        ("missing file", "./nowhere.yml", "not found"),
        ("missing pointer", "#/components/pathItems/none", "not found"),
        ("parent folder", "../outside.yml", "outside the folder"),
        ("parent folder, escaped", "%2e%2e/outside.yml", "outside the folder"),
        ("circular", "#/paths/~1items", "circular reference")):
    r = cli(dict(spec(ref("/items", target) + OK), **{"outside.yml": GET}), ("/items", 409), ("/ok", 404))
    check("%s reference: excluded, not reported absent" % label,
          (r["exit"], r["found"], r["excluded"]), (0, [], ["/items"]))
    check("...and announced on both outputs, with its reason",
          (why in str(r.get("excludedPaths")), "/items" in r["stderr"]), (True, True))
r = cli(spec(ref("/items", "https://example.invalid/i.yml") + OK), ("/nope", 404), ("/ok", 404))
check("an exclusion does not hide a truly absent path", r["found"], [("path-not-in-spec", "/nope", "")])
r = cli(spec(ref("/items", "https://example.invalid/i.yml") + OK), ("/items", 404))
check("a suite that only touches excluded paths is not declared in agreement",
      (r["exit"], r.get("verdict")), (3, "UNCOMPARABLE"))

if hasattr(os, "symlink"):
    _tmp6 = tempfile.mkdtemp(prefix="qaia-drift-")
    try:
        os.makedirs(os.path.join(_tmp6, "s"))
        io.open(os.path.join(_tmp6, "out.yml"), "w", encoding="utf-8").write(GET)
        io.open(os.path.join(_tmp6, "s", "o.yml"), "w", encoding="utf-8").write(
            "openapi: 3.0.0\npaths:\n" + ref("/items", "link.yml"))
        try:
            os.symlink(os.path.join(_tmp6, "out.yml"), os.path.join(_tmp6, "s", "link.yml"))
        except OSError:
            pass        # Windows sans le droit de creer un lien : le cas n'existe pas ici.
        else:
            got = D.load_spec(os.path.join(_tmp6, "s", "o.yml"))
            check("a link leaving the folder is not followed",
                  "outside the folder" in got.get("excluded", {}).get("/items", ""), True)
        # Une specification passee par un lien, et qui se cite par son nom, reste elle-meme (#203).
        os.makedirs(os.path.join(_tmp6, "l"))
        io.open(os.path.join(_tmp6, "real.yml"), "w", encoding="utf-8").write(
            "openapi: 3.0.0\npaths:\n" + ref("/items", "o.yml#/x") + "x:\n  " + GET.replace("\n", "\n  ").rstrip() + "\n")
        try:
            os.symlink(os.path.join(_tmp6, "real.yml"), os.path.join(_tmp6, "l", "o.yml"))
        except OSError:
            pass
        else:
            got = D.load_spec(os.path.join(_tmp6, "l", "o.yml"))
            check("a linked specification can cite itself by name",
                  (got["excluded"], sorted(got["declared"].get("/items", ()))), ({}, ["200", "404"]))
    finally:
        shutil.rmtree(_tmp6, ignore_errors=True)

# 6d. un fichier de test qu'on n'a pas pu ouvrir est dit, jamais compte comme lu. Un lien casse
# echoue pour tout le monde, y compris `root`, que des droits retires n'arretent pas.
if hasattr(os, "symlink"):
    for others in (True, False):
        _tmp7 = tempfile.mkdtemp(prefix="qaia-drift-")
        try:
            io.open(os.path.join(_tmp7, "o.yml"), "w", encoding="utf-8").write(
                "openapi: 3.0.0\npaths:\n" + ITEMS)
            os.mkdir(os.path.join(_tmp7, "t"))
            if others:
                io.open(os.path.join(_tmp7, "t", "a.spec.ts"), "w", encoding="utf-8").write(
                    "test('t', async ({ page }) => {\n  await mockApi(page, '/items', 404);\n});\n")
            try:
                os.symlink(os.path.join(_tmp7, "gone"), os.path.join(_tmp7, "t", "b.spec.ts"))
            except OSError:
                break
            code, stdout, stderr = main_of("--spec", os.path.join(_tmp7, "o.yml"),
                                           "--tests-dir", os.path.join(_tmp7, "t"))
            data = _json.loads(stdout)
            check("an unopened test file is announced on both outputs (others=%s)" % others,
                  ([u["path"] for u in data.get("unreadableFiles", [])], "b.spec.ts" in stderr),
                  (["b.spec.ts"], True))
            check("...and not counted as read", (code, data["counts"]["suite_files_read"]),
                  (0, 1) if others else (3, 0))
        finally:
            shutil.rmtree(_tmp7, ignore_errors=True)
r = cli(spec(ITEMS), ("/items", 404))
check("no unopened file, no announcement", (r.get("unreadableFiles"), "NOT READ" in r["stderr"]), ([], False))

# 6e. un test dans une boucle ou au titre a la ligne ouvre son propre bloc (#158)
for label, text, want in (
    ("boucle", "for (const c of cases) test(c.name, async () => {\n});\n", ["<variable title: c.name>"]),
    ("titre a la ligne", "test(\n  'long',\n  async () => {\n});\n", ["long"]),
    ("it, et modificateur de Jest", "it('a', () => {});\nit.concurrent('b', () => {});\n"
     "it.sequential('c', () => {});\ntest.fails('d', () => {});\n", ["a", "b", "c", "d"]),
    ("groupe", "test.describe('g', () => {\n  test('a', () => {});\n});\n", ["<group>", "a"]),
    ("en commentaire", "/*\ntest('a', () => {});\n*/\n", []),
):
    check("block read: " + label, [t for t, _a, _b in D.collect_blocks(text)[0]], want)
LOOPED = ("import { test } from '@playwright/test';\n"
          "test('one', async ({ page }) => {\n  await mockApi(page, '/users', 422);\n});\n"
          "for (const c of cases) test(c.name, async ({ page }) => {\n  await mockApi(page, '/articles/{slug}', 418);\n});\n")
check("a looped test no longer makes its neighbour ambiguous",
      sorted((f["status"], f["line"]) for f in run(LOOPED) if f["rule"] == "undeclared-status"), [("418", 6), ("422", 3)])
check("an unread call is reported", D.collect_blocks("test(...args);\n"), ([], [1]))

# 6f. une option sans valeur (#147)
for argv in (["--spec"], ["--spec", "x.yml", "--tests-dir"], [], ["--nope"]):
    code, _, stderr = main_of(*argv)
    check("%r gives one BROKEN line and exit 2" % argv,
          (code, stderr.startswith("BROKEN: "), stderr.count("\n")), (2, True, 1))

if failures:
    print("selfcheck_spec_suite_drift: %d FAILURE(S)\n" % len(failures))
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print("selfcheck_spec_suite_drift: ok")

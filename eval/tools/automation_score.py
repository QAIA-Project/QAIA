#!/usr/bin/env python3
"""Deterministic quality score for QAIA-generated Playwright test code.

Companion to `structural_score.py`, which does the same job for the Gherkin test book.
This tool judges the *generated automation* — the layer that, until now, was only ever
reviewed by its own producer (`automate` SKILL.md step 4), in violation of the project's
own rule 3 ("a producer plugin never grades its own output",
`plugins/qaia-score/README.md:26`).

It carries the two tracks that can be made mechanical and reproducible:

  STATIC    — reads the test files without running them: hollow assertions, fragile
              selectors, POM-as-fixtures compliance, forbidden waits, tag traceability
              back to the test book.

  MUTATION  — inverts the expectation of each assertion, re-runs the owning test, and
              requires it to go RED. An assertion that survives its own inversion is
              decorative: it cannot fail, so it tests nothing. Survivors are BLOCKING,
              in the same spirit as `structural_score.py`'s C1/C2 detectors.

              The mutation is applied to the TEST, never to the system under test — so the
              track works against any target, including public sites we do not own, and the
              score stays comparable from run to run. Honest limit, stated here rather than
              buried: this proves an assertion is sensitive to its own expected value; it
              does NOT prove it asserts the *right* thing. That second question is the LLM
              judge's job (`eval/AUTOMATION-RUBRIC.md`), and the two are never merged.

What this tool deliberately does NOT do: judge intent, business fidelity, or whether the
test matches the scenario's `Then`. Those are not mechanical. The LLM rubric owns them, and
its number is reported separately — never summed with this one. That separation is the
lesson of case US 676266 (100/100 machine vs 58/100 human), see `eval/RUBRIC.md`.

Parsing is regex-based, not a real JS parser. This is a deliberate trade-off (no Node
dependency for the static track) and it means unusual formatting can be missed. Every
finding therefore carries its file and line so a human can check it; a MISSED defect is
possible, a FABRICATED one is not.

Usage:
  python eval/tools/automation_score.py --tests-dir <dir> [--testbook <dir-or-file>]
      [--run-cwd <dir>] [--run-cmd "npx playwright test"] [--max-mutations N]
      [--skip-mutation] [--out result.json]
"""

import argparse
import json
import os
import re
import shutil
import atexit
import shlex
import signal
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True     # `judge` annonce une lecture seule : pas de `__pycache__` ici
# Le dossier de ce fichier, que `python -I` retire du chemin d'import.
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import structural_score  # noqa: E402  (livre a cote, dans eval/tools/ comme dans le plugin)
from js_source import (STRING_LITERAL, TEST_CALL, argument_end, closing, code_of,  # noqa: E402,F401
                       mask_js, read_tests, unescape_js)

# Le `testMatch` par defaut de Playwright. `.spec.*` seul laissait un `b.test.ts` hors du compte,
# sans un mot, sous une note qui paraissait complete (#155).
SPEC_GLOB = re.compile(r"\.(?:spec|test)\.[cm]?[jt]sx?$")
# Ce qui se nomme comme un test, y compris ce que Playwright ne lance pas de lui-meme.
TEST_FILE = re.compile(r"\.(?:spec|test|e2e)\.[cm]?[jt]sx?$")

# --------------------------------------------------------------------------- static track

FORBIDDEN_WAITS = [
    (re.compile(r"waitForTimeout\s*\("), "waitForTimeout"),
    (re.compile(r"networkidle"), "networkidle"),
    (re.compile(r"waitForLoadState\s*\(\s*['\"]networkidle"), "waitForLoadState(networkidle)"),
]

# Assertions that can never fail, whatever the app does. Blocking.
# Une assertion dont le SUJET est un litteral -- `expect(true)`, `expect(3)`, `expect('abc')`,
# ou une propriete d'un litteral comme `expect('1234567890'.length)` -- ne peut pas echouer :
# sa valeur est connue a l'ecriture et le SUT n'y participe pas. Trouve le 2026-08-09 en
# prouvant une autre correction : la revue « developpeur » avait releve une telle assertion a
# la main dans la suite vitrine (`expect(comment.length).toBe(10)` sur le litteral defini deux
# lignes plus haut), et cet outil, qui existe pour les attraper, la classait « faible ».
TAUTOLOGICAL = re.compile(
    r"\bexpect\s*\(\s*(?:true|false|null|undefined|-?\d+(?:\.\d+)?|"
    r"(['\"`])(?:\\.|(?!\1).)*\1)\s*(?:\.\s*\w+\s*)?\)")

HOLLOW_ASSERTIONS = [
    (re.compile(r"expect\s*\(\s*true\s*\)\s*\.\s*toBe\s*\(\s*true\s*\)"), "expect(true).toBe(true)"),
    (re.compile(r"expect\s*\(\s*1\s*\)\s*\.\s*toBe\s*\(\s*1\s*\)"), "expect(1).toBe(1)"),
    (re.compile(r"expect\s*\(\s*\)\s*\."), "expect() with no subject"),
    # `toBeDefined()` is hollow ONLY on a locator: `page.locator('x')` returns a handle whether or
    # not the element exists, so the assertion cannot fail. On any other value it is a real check
    # — `expect(await getNodeRef(...)).toBeDefined()` fails when the lookup returns undefined, and
    # the code right after it uses `node?.`, which is the author saying so.
    # The unqualified rule fired on `valhalla/web-app` (7 times, all wrong) and on
    # `Jokimbe/ComfyUI-DrawThings-gRPC` (17 times, all wrong) before this was narrowed on
    # 2026-08-09. A hollow-assertion finding is BLOCKING, so a false one is expensive.
    (re.compile(r"(?:page\s*\.\s*locator|\.\s*locator\s*\(|getBy(?:Role|TestId|Label|Text|"
                r"Placeholder|Title|AltText))[^;]*\.\s*toBeDefined\s*\(\s*\)"),
     "toBeDefined() on a locator (the handle always exists, so this cannot fail)"),
]

# Assertions that CAN fail but carry little information. Reported, never blocking — the
# distinction matters: `expect(cart.items.some(i => i.id === x)).toBeTruthy()` is a real
# check on real data, and blocking on it wrongly failed US-EVAL-002 in this tool's own
# first run. Weak is not hollow.
WEAK_ASSERTIONS = [
    (re.compile(r"\.\s*toBeTruthy\s*\(\s*\)"), "toBeTruthy() — asserts existence, not a value"),
    (re.compile(r"\.\s*toBeFalsy\s*\(\s*\)"), "toBeFalsy() — asserts absence, not a value"),
    (re.compile(r"\.\s*not\s*\.\s*toBeNull\s*\(\s*\)"), "not.toBeNull() — asserts existence, not a value"),
]

# Single-sided refusal evidence. Added 2026-08-08 after four blank-context judge runs, three of
# which found the same shape: a negative test whose ONLY assertion is "not the success value".
# `expect(alertText.length).toBeGreaterThan(0)` for a scenario whose Then demands a specific alert
# AND the absence of "Product added." passes when the app shows "Product added" -- that string is
# 13 characters long. `not.toBe(200)` passes against an app that refused for an unrelated reason,
# and against one that did the forbidden thing and answered 201.
#
# Reported, never blocking, and the boundary is deliberate: the rubric states that the tool judges
# assertion *shape* while the judge judges *vacuity against the specification*. Whether a
# single-sided assertion is vacuous depends on what its scenario claimed, which this tool cannot
# read. What it can say is "this test's whole evidence is one-sided" -- a fact, handed to the judge.
SINGLE_SIDED = [
    (re.compile(r"\.\s*length\s*\)\s*\.\s*toBeGreaterThan\s*\(\s*0\s*\)"),
     "length > 0 -- satisfied by the forbidden value as readily as the expected one"),
    (re.compile(r"\.\s*not\s*\.\s*toBe\s*\("), "not.toBe(...) -- asserts what it is not, not what it is"),
    (re.compile(r"\.\s*not\s*\.\s*toContain\s*\("), "not.toContain(...) -- one-sided"),
    (re.compile(r"\.\s*not\s*\.\s*toEqual\s*\("), "not.toEqual(...) -- one-sided"),
]

# A scenario the test book flagged as resting on an open question, whose generated test carries no
# trace of the flag. Blocking, and the severity comes from the failure mode rather than the code:
# when such a test goes red, the reader cannot tell "the open question just got answered" from
# "the product regressed", and the cheapest resolution is to edit the expected value to match the
# app -- silently converting a finding into a specification. Found on two of the four suites judged.
FLAG_IN_CODE = re.compile(r"low[-_]confidence|open:\s*Q\d|unconfirmed|human arbitration|test\.(fixme|fail)", re.I)
FEATURE_FLAGGED_SCENARIO = re.compile(r"@low-confidence|#\s*open:\s*Q\d", re.I)

# A comment or report citing a file that does not exist. Added 2026-08-08 from the fifth judge
# run: `pages/api-helpers.js` carried "a real finding, see automation/NOTES.md" and no NOTES.md
# was ever written. The rubric already makes a false claim in the *run report* chargeable; this is
# the same failure mode -- evidence offered that cannot be inspected -- one file over. Cheap to
# check, impossible to argue with, and it decays silently: the citation looks authoritative
# precisely because nobody follows it.
# The path must contain a separator. `see app.js` in prose refers to a file the reader is
# expected to know, not to a location this tool can resolve -- flagging it was a false positive
# on this project's own showcase suite, found by running the check against it rather than
# trusting it. `see automation/NOTES.md` is a location, and still fires.
CITATION = re.compile(r"see\s+([A-Za-z0-9_.-]+/[A-Za-z0-9_./-]*\.(?:md|json|txt|ya?ml|js|ts))\b", re.I)

# Raw CSS/XPath selectors: the automate skill mandates getByRole/getByTestId/getByLabel.
RAW_SELECTOR = re.compile(r"\.\s*(locator|\$\$?|querySelector)\s*\(\s*['\"`]")
XPATH_SELECTOR = re.compile(r"['\"`]\s*(//|xpath=)")
ROLE_SELECTOR = re.compile(r"\.\s*(getByRole|getByTestId|getByLabel|getByPlaceholder|getByText|getByTitle|getByAltText)\s*\(")

NL = chr(10)
EXPECT_CALL = re.compile(r"\bexpect\s*[(.]")

# `expect.poll()` and `expect.soft()` are mainstream Playwright, and both are habitually written
# as a chain broken over several lines:
#
#     await expect
#       .poll(() => page.evaluate(...), { timeout: 15_000 })
#       .toMatch(/^blob:/);
#
# The detector reads one line at a time, so `expect` sat alone on its line and matched nothing:
# the test was reported as having NO assertion at all. Found on 2026-08-09 across
# `openplayerjs/openplayerjs` and `mxfng/drumhaus` — 12 tests declared assertion-less while every
# one of them asserted. `test-without-assertion` is BLOCKING in default mode, so this would have
# failed a QAIA-generated suite for using a documented Playwright idiom.
#
# Rejoining the chain before analysis fixes the count *and* keeps the one-sided check honest,
# which reading the pieces separately could not.
CHAIN_HEAD = re.compile(r"\bexpect\s*$")
CHAIN_TAIL = re.compile(r"^\s*\.")

# Closing punctuation and nothing else: the tail of the test declaration, not a statement.
EMPTY_BODY_NOISE = re.compile(r"^\s*[})\];,]*\s*$")

# Verification that is real but carries no literal `expect`. Both forms FAIL the test when the
# condition does not hold, which is the only thing `test-without-assertion` is entitled to claim.
#
#   - `page.waitForURL(/login/)`, `waitForSelector`, `waitForResponse` — throw on timeout.
#   - `await loginPage.expectVisible()` — a page object holding the assertion.
#
# The second one matters most: POM-as-fixtures is what `automate` SKILL.md MANDATES, so the
# unqualified rule penalised the exact pattern this project requires. Found 2026-08-09 on
# `antdigital-ai/agentic-ui` (8 tests, all delegating to a page object) and
# `th3cyb3rhub/TheCyberHub` (11, mostly `waitForURL`). `test-without-assertion` is blocking.
# The helper is as often a free function as a method — `expectHeading(page, /audit/i)` and
# `openAndAssertHeading(page, ...)`, both found on 2026-08-09 in `labsai/EDDI-Manager` (17 tests)
# and `chicio/chicio-blog` (5). Requiring a dot in front missed every one of them, which is the
# same defect as the page-object case one shape over.
#
# Two forms are accepted, and both demand a capital so that `checkbox(` and `should(` do not
# qualify: a name that STARTS with the intent (`expectHeading`), and one that CONTAINS it in
# camelCase (`openAndAssertHeading`).
INDIRECT_ASSERTION = re.compile(
    r"\.\s*waitFor(?:URL|Selector|Response|Request|Event|Function|LoadState)\s*\(|"
    r"\b(?:expect|assert|verify|check)[A-Z_]\w*\s*\(|"
    # `should` seul nomme aussi bien un predicat (`shouldSkipLogin(page)`) qu'une verification :
    # il lui faut un verbe d'etat derriere (audit du 2026-12-30).
    r"\bshould_?(?:Not_?)?(?:Be|Have|Contain|Show|See|Display|Match|Equal|Exist|Include)\w*\s*\(|"
    r"\b\w+(?:Assert|Expect|Verify)[A-Z_]?\w*\s*\(")


def join_chains(body):
    """Merge `expect` chains split across lines, keeping one entry per original line.

    The merged text lands on the line where the chain STARTS, and each continuation line is
    replaced by an empty placeholder so that reported line numbers stay true. The anchor is
    tracked by index rather than by `out[-1]`: a first version appended the placeholder and then
    tried to extend it, so a three-line chain kept only its first two parts and the selfcheck
    caught it.
    """
    out = []
    anchor = None
    for raw in body.split(NL):
        # `code_of` sur les DEUX bouts : une chaine coupee en fin de ligne est du code, et
        # un commentaire qui finit par le mot « expect » n'en est pas (B11).
        cont = anchor is not None and (CHAIN_TAIL.match(code_of(raw))
                                       or CHAIN_HEAD.search(code_of(out[anchor])))
        if cont:
            out[anchor] = out[anchor].rstrip() + " " + raw.strip()
            out.append("")
            continue
        out.append(raw)
        # A chain may start either as `await expect` (head) or `expect(x)` continued by `.not`.
        anchor = len(out) - 1 if EXPECT_CALL.search(raw) or CHAIN_HEAD.search(raw) else None
    return out
# `test.fixme('x', () => {})` and `test.skip(...)` are DECLARED placeholders: Playwright reports
# them as skipped, not passed, which is exactly the remedy `empty-test-body` recommends. Firing on
# them would have had this project file an issue against `solidcouch/solidcouch` for doing the
# right thing — 10 of its 16 flagged bodies were `test.fixme`, found 2026-08-09 by reading the
# source before filing rather than after.
DECLARED_PLACEHOLDER = ("skip", "fixme", "fail")
# `test.fail` attend un echec mais TOURNE : lui seul des trois reste un test actif.
NEVER_RUN = ("skip", "fixme")
QAIA_TAG = re.compile(r"@?\bQAIA[-A-Za-z0-9_]*-\d+\b")
FEATURE_TAG = re.compile(r"@(QAIA[-A-Za-z0-9_]*-\d+)\b")
# Une reference d'exigence, dans N'IMPORTE QUELLE convention -- pas seulement la notre.
#
# `QAIA_TAG` seul faisait qu'une suite tierce IMPECCABLEMENT tracee par ses propres
# identifiants (`JIRA-1234`, `REQ-77`, `PROJ-12`) etait comptee comme non tracee. Exclure la
# dimension, comme le fait desormais le budget conditionnel, evite de la punir -- mais ne lui
# rend toujours pas ce qu'elle merite. Les deux corrections sont necessaires : l'une ne
# penalise plus, l'autre credite.
#
# Le separateur est OBLIGATOIRE avant les chiffres, ce qui ecarte `HTML5`, `CSS3`, `OAuth2` --
# des mots de titre, pas des references. Il autorise les segments intermediaires, pour que
# `QAIA-US-004-009` corresponde comme `JIRA-1234`.
#
# Deux formes, identiques a `REQ_REF_RE` de `structural_score.py` -- et l'identite n'est pas
# laissee a la bonne volonte : `check_universal_default.py` fait passer aux deux motifs la MEME
# table de cas et echoue s'ils divergent. Ils divergeaient : `@AC1` et `@TC2` etaient reconnus
# d'un cote et pas de l'autre, pour la meme notion, dans deux outils du meme noyau.
REQ_REF = re.compile(r"@?\b(?:[A-Z]{2,}(?:[-_][A-Za-z0-9]+)*[-_]\d+"
                     r"|(?:AC|US|REQ|TC|FR|NFR|PBI|STORY|EPIC|BUG|ISSUE)\d+)\b")


# Les matchers « web-first » de Playwright rendent une promesse. Sans `await`, le test se termine
# avant le verdict : l'assertion existe et ne peut pas le faire echouer.
ASYNC_MATCHER = re.compile(
    r"\s*(?:\.\s*not\s*)?\.\s*(?:toBe(?:Attached|Checked|Disabled|Editable|Empty|Enabled|Focused|"
    r"Hidden|InViewport|Visible|OK)|toContain(?:Text|Class)|toHave(?:Accessible\w+|Attribute|"
    r"Class|Count|CSS|Id|JSProperty|Role|Screenshot|Text|Values?|Title|URL)|"
    r"toMatchAriaSnapshot|toPass)\s*\(")
EXPECT_OPEN = re.compile(r"\bexpect\s*(?:\.\s*soft\s*)?\(")
HANDLED_BY = re.compile(r"\b(?:await|return|void|yield)$")
SELF_COMPARED = re.compile(
    r"\bexpect\s*\(\s*([A-Za-z_$][\w$.]*)\s*\)\s*\.\s*(?:toBe|toEqual|toStrictEqual)"
    r"\s*\(\s*\1\s*\)")
SILENT_CATCH = re.compile(
    r"\.\s*catch\s*\(\s*(?:async\s*)?(?:\([^()]*\)|\w+)\s*=>\s*\{\s*\}\s*\)")
CONSOLE_CALL = re.compile(r"\bconsole\s*\.\s*\w+\s*\([^;{}]*\)\s*;?")


def powerless_assertions(code, bare):
    """(findings, bare') : les assertions qui ne peuvent pas faire echouer leur test, et le texte
    ou elles sont effacees pour ne plus etre creditees."""
    out, buf = [], list(bare)

    def erase(a, b):
        for k in range(a, b):
            if buf[k] != "\n":
                buf[k] = " "

    def add(kind, pos, detail, blocking):
        out.append({"kind": kind, "line": bare.count("\n", 0, pos) + 1, "detail": detail,
                    "blocking": blocking})

    for m in SELF_COMPARED.finditer(code):
        if bare.startswith("expect", m.start()):
            erase(m.start(), m.end())
            add("tautological-assertion", m.start(),
                "cette valeur est comparee a elle-meme : l'assertion ne peut pas echouer", True)

    # Non bloquant en soi : un `try` autour d'un bandeau facultatif est un usage legitime. Ce qui
    # bloque, c'est le test qui n'a RIEN d'autre (`test-without-assertion`).
    swallowed = "l'echec de cette assertion est avale : elle ne peut pas faire echouer le test"
    for m in re.finditer(r"\btry\s*\{", bare):
        end = closing(bare, m.end() - 1)
        c = end and re.compile(r"\s*catch\s*(?:\([^()]*\))?\s*\{").match(bare, end)
        cend = c and closing(bare, c.end() - 1)
        if not cend or CONSOLE_CALL.sub("", bare[c.end():cend - 1]).strip(" \t\r\n;"):
            continue
        for e in EXPECT_CALL.finditer(bare, m.end(), end):
            add("swallowed-assertion", e.start(), swallowed, False)
        erase(m.end(), end - 1)

    for m in EXPECT_OPEN.finditer(bare):
        if buf[m.start()] == " ":
            continue
        end = closing(bare, m.end() - 1)
        am = end and ASYNC_MATCHER.match(bare, end)
        if not am:
            continue
        stop = closing(bare, am.end() - 1) or am.end()
        if SILENT_CATCH.match(bare, stop):
            erase(m.start(), stop)
            add("swallowed-assertion", m.start(), swallowed, False)
            continue
        before = bare[:m.start()].rstrip()
        if HANDLED_BY.search(before[-12:]) or before[-1:] in tuple("([,=>?:&|"):
            continue
        # Une instruction, donc precedee d'une fin d'instruction ou d'un saut de ligne.
        if before[-1:] in (";", "{", "}") or "\n" in bare[len(before):m.start()]:
            erase(m.start(), stop)
            add("missing-await", m.start(),
                "matcher asynchrone sans `await` : le test se termine avant son verdict", True)
    return out, "".join(buf)


# --- ce que Playwright lance vraiment, et sous quelles etiquettes ----------------------------------
SKIP_CALL = re.compile(r"(?<![\w$.])(?:test\s*\.\s*info\s*\(\s*\)|testInfo|test)"
                       r"\s*\.\s*(?:skip|fixme)\s*\(")
CALLBACK_OPEN = re.compile(r"=>\s*\{?|\bfunction\b[^{]*\{")


def options_span(code, bare, opening):
    """L'objet d'options `{ tag: ... }` de l'appel ouvert en `opening`, ou None."""
    m = re.compile(r",\s*\{").match(bare, argument_end(bare, opening + 1))
    end = m and closing(bare, m.end() - 1)
    return (m.end() - 1, end) if end else None


def option_tags(code, bare, span):
    """Les etiquettes de `tag: '@x'` ou `tag: ['@x', '@y']`."""
    key = span and re.compile(r"\btag\s*:\s*").search(bare, *span)
    if not key:
        return []
    if code[key.end()] == "[":
        return [m.group(2) for m in STRING_LITERAL.finditer(
            code, key.end(), closing(bare, key.end()) or span[1])]
    m = STRING_LITERAL.match(code, key.end())
    return [m.group(2)] if m else []


def guarded(bare, pos, callback):
    """Vrai si l'instruction en `pos` depend d'un `if`, d'un `else` ou d'un operateur. Une fleche
    n'en dispense que si elle est le rappel lui-meme (`callback`) : `const f = () => test.skip()`
    definit une aide, et ne saute rien."""
    before = re.sub(r"\b(?:await|return|void)$", "", bare[:pos].rstrip()).rstrip()
    if before.endswith("=>"):
        return not callback
    if not before or before[-1] in ";{}":
        return False
    if re.search(r"\belse$", before):
        return True
    if before[-1] == ")":
        depth, k = 0, len(before)
        while k:
            k -= 1
            depth += {")": 1, "(": -1}.get(before[k], 0)
            if depth == 0:
                break
        if re.search(r"\b(?:if|while|for)$", before[:k].rstrip()):
            return True
    return before[-1] in "&|?:,=(" or "\n" not in bare[len(before):pos]


def suite_shape(code, bare):
    """Ce que la declaration des tests dit d'eux, par ligne de declaration.

    `skipped` et `conditional` : les tests qu'un saut touche, dans leur corps, leur groupe ou un
    `beforeEach`. Un saut n'est dit sans condition que s'il est une instruction directe du rappel,
    avec zero argument ou `true` ; tout le reste depend de l'execution et le test reste actif.
    `focused` : les `.only`. `tags` : les etiquettes propres et heritees. `body` : la
    ligne et la colonne ou commence le corps. `dead` : les lignes des tests et des groupes sautes.
    `elsewhere` : les tests dont le rappel est passe par son nom, `test(c.name, runCase)`.
    `checked` : faux si toutes les assertions du test sont sous condition.
    `declared`, `unread` : ce que rend `read_tests`, le premier par ligne.
    """
    def line_of(pos):
        return bare.count("\n", 0, pos) + 1

    calls, groups, tests, focused = {}, [], {}, []
    for m in TEST_CALL.finditer(bare):
        members = re.findall(r"\w+", m.group(1))
        opening = m.end() - 1
        if members[:1] == ["describe"] and members[-1] != "configure":
            kind = "group"
            groups.append((opening, closing(bare, opening) or len(bare), members,
                           option_tags(code, bare, options_span(code, bare, opening))))
        elif members == ["fail", "only"] or len(members) < 2 and (members or ["only"])[0] in ("only", "slow") + DECLARED_PLACEHOLDER:
            kind = "test"
        elif members in (["beforeEach"], ["beforeAll"]):
            kind = "hook"
        elif members in (["afterEach"], ["afterAll"]):
            kind = "after"          # trop tard pour sauter quoi que ce soit
        else:
            kind = "other"
        calls[opening] = (kind, line_of(m.start()))
        if kind in ("group", "test") and members[-1:] == ["only"]:
            focused.append((line_of(m.start()), "test." + ".".join(members)))

    tags, body, elsewhere = {}, {}, set()
    declared, unread = read_tests(code, bare)
    for t in declared:
        opening, ln = t["opening"], t["line"]
        tests[ln] = opening
        span = options_span(code, bare, opening)
        tags[ln] = option_tags(code, bare, span) + [
            t for a, b, _members, own in groups if a < opening < b for t in own]
        cb = CALLBACK_OPEN.search(bare, span[1] if span else t["title_end"], closing(bare, opening) or len(bare))
        if not cb and bare[t["title_end"]:t["title_end"] + 1] == ",":
            elsewhere.add(ln)
        body[ln] = cb and (line_of(cb.end()), cb.end() - bare.rfind("\n", 0, cb.end()) - 1)

    def inside(a, b):
        return {ln for ln, pos in tests.items() if a <= pos < b}

    skipped = {t["line"] for t in declared if t["modifier"] in NEVER_RUN}
    conditional, dead = set(), []
    for a, b, members, _own in groups:
        if members[-1] in NEVER_RUN:
            skipped |= inside(a, b)
            dead.append((a, b))

    jumps = {m.end() - 1: m.start() for m in SKIP_CALL.finditer(bare)}
    stack = []
    for m in re.finditer(r"[(){}\[\]]", bare) if jumps else ():
        pos, c = m.start(), m.group()
        if c in ")}]":
            if stack:
                stack.pop()
            continue
        if pos in jumps:
            args = bare[pos + 1:(closing(bare, pos) or pos + 2) - 1].strip()
            # `test.skip('titre', ...)` declare un test ; ce n'est pas un saut.
            declares = args[:1] in tuple("'\"`") or pos in tests.values()
            at = next((k for k in range(len(stack) - 1, -1, -1)
                       if calls.get(stack[k], ("other",))[0] != "other"), None)
            if not declares and (at is not None or not stack):
                kind, ln = calls[stack[at]] if at is not None else ("file", 0)
                if kind == "after":
                    reach = set()
                elif kind == "test":
                    reach = {ln} & set(tests)
                else:
                    around = [g for g in groups if g[0] in stack]
                    reach = inside(*around[-1][:2]) if around else set(tests)
                direct = at is None or len(stack) - at <= 2
                plain = re.fullmatch(r"(?:true\s*(?:,.*)?)?", args, re.S)
                # Un `return` place avant le saut peut l'eviter.
                left = at is not None and kind != "group" and re.search(
                    r"\b(?:return|throw)\b(?!\s*$)", bare[stack[at]:jumps[pos]])
                if direct and plain and not left and not guarded(
                        bare, jumps[pos], at is not None and at == len(stack) - 1):
                    skipped |= reach
                    if kind == "group":
                        dead.append(around[-1][:2])
                else:
                    conditional |= reach
        stack.append(pos)
    dead += [(tests[ln], closing(bare, tests[ln]) or len(bare)) for ln in skipped]
    # Sans aucune assertion a lui, un test n'est pas « sous condition » : c'est une autre regle.
    checked = {}
    for ln, pos in tests.items():
        end = closing(bare, pos) or len(bare)
        checked[ln] = always_checks(bare, pos, end) or not (
            EXPECT_CALL.search(bare, pos, end) or INDIRECT_ASSERTION.search(bare, pos, end))
    return {"skipped": skipped, "checked": checked, "conditional": conditional - skipped, "focused": focused,
            "tags": tags, "body": body, "elsewhere": elsewhere, "unread": unread, "declared": {t["line"]: t for t in declared},
            "dead": [(line_of(a), line_of(b)) for a, b in dead]}


IF_OPEN = re.compile(r"(?<![\w$.])if\s*\(")
ELSE_NEXT = re.compile(r"\s*else\b\s*")
# Ce qui, dans une branche, empeche un vert muet : une erreur levee, ou un saut declare.
LOUD_EXIT = re.compile(r"(?<![\w$.])throw\b|" + SKIP_CALL.pattern)


THROWING_WAIT = re.compile(r"\.\s*waitFor(?:URL|Selector|Response|Request|Event|Function)\s*\(")


def branch_end(bare, start, stop):
    """Fin de la branche commencee en `start` : son bloc, ou sa seule instruction."""
    if bare[start:start + 1] == "{":
        return closing(bare, start) or stop
    k = start
    while k < stop:
        if bare[k] in "([{":
            k = closing(bare, k) or stop
            continue
        if bare[k] in ";}" or bare[k] == "\n" and not re.match(r"\s*[.?&|]", bare[k:stop]):
            break
        k += 1
    return min(k + 1, stop)


def always_checks(bare, start, stop):
    """Vrai si une verification a lieu entre `start` et `stop` quelle que soit la branche prise.

    `if (await x.isVisible()) { await expect(x)... }` reste vert quand l'element n'apparait jamais
    (#157). Un `if` / `else` dont chaque branche verifie, leve ou saute n'est pas en cause. Une
    boucle, un `return` avant l'assertion et un ternaire ne sont pas lus : le test passe pour sain.
    """
    outside, k = [], start
    for m in IF_OPEN.finditer(bare, start, stop):
        if m.start() < k:
            continue
        outside.append(bare[k:m.start()])
        # La premiere condition est evaluee sur tous les chemins, mais elle ne verifie que si elle peut
        # lever : `checkVisible(page)` y rend un booleen, et `.catch(() => null)` avale le delai.
        condition = bare[m.end():closing(bare, m.end() - 1) or stop]
        if not re.search(r"\.\s*catch\s*\(", condition) and (
                EXPECT_CALL.search(condition) or THROWING_WAIT.search(condition)):
            return True
        branches, complete, k = [], False, m.start()
        while True:
            nested = IF_OPEN.match(bare, k)
            if nested:
                k = closing(bare, nested.end() - 1) or stop
            first = re.compile(r"\s*").match(bare, k).end()
            k = branch_end(bare, first, stop)
            branches.append((first, k))
            complete = not nested
            other = ELSE_NEXT.match(bare, k, stop)
            if complete or not other:
                break
            k = other.end()
        # `if (!pret) throw ...` verifie la condition elle-meme.
        if any(re.search(r"(?<![\w$.])throw\b", bare[a:b]) for a, b in branches) or complete and all(
                LOUD_EXIT.search(bare, a, b) or always_checks(bare, a, b) for a, b in branches):
            return True
    outside.append(bare[k:stop])
    # `visible && (await expect(x)...)` : la meme condition, sans `if`.
    text = re.sub(r"&&\s*\(?\s*(?:await\s+)?expect\b", " ", " ".join(outside))
    return bool(EXPECT_CALL.search(text) or INDIRECT_ASSERTION.search(text))


def first_match(rules, line):
    """Only the first matching rule fires. `waitForLoadState('networkidle')` matches two
    patterns and was reported twice before this (found by running the tool, not reading it)."""
    for rx, label in rules:
        if rx.search(line):
            return label
    return None


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


SOURCE_GLOB = re.compile(r"\.(js|ts|mjs|cjs)$")


def _walk(tests_dir):
    for root, dirs, files in os.walk(tests_dir):
        # Tries : l'echantillon de la passe mutation doit etre le meme d'une machine a l'autre.
        dirs[:] = sorted(d for d in dirs
                         if d not in ("node_modules", "test-results", "playwright-report", ".git"))
        for f in sorted(files):
            yield os.path.join(root, f)


# `.spec.ts` is not a Playwright marker: Vitest and Jest claim the same suffix. Every rule in this
# tool is Playwright-specific — "toBeDefined() (a locator handle always exists)" is sound about a
# locator and plain wrong about an object, where `toBeDefined()` genuinely checks a key exists.
# Found on 2026-08-09: `valhalla/web-app` was scored with 13 of its 15 `.spec.ts` files being
# Vitest unit tests, producing 7 hollow-assertion findings that were all false.
FOREIGN_RUNNER = re.compile(r"""from\s+['"](vitest|@jest/globals|jest|mocha|node:test)['"]|"""
                            r"""require\(\s*['"](vitest|jest|mocha|node:test)['"]""")
PLAYWRIGHT_IMPORT = re.compile(r"""['"]@playwright/(?:test|experimental-ct-\w+)['"]""")

# Angular and Karma specs declare nothing: `describe`/`it` are globals injected by Jasmine, so
# there is no import to recognise and the "no runner found, judge it anyway" branch let them in.
# `scaljeri/oh-my-mock` was scored on `src/app/app.component.spec.ts` this way (2026-08-09).
# Playwright's block is `test(`, never `it(` — a file built from `it(` with no Playwright import
# is somebody else's runner. Files that import a local fixtures module keep passing: they use
# `test(`, which this does not match.
JASMINE_STYLE = re.compile(r"^\s*(?:it|fit|xit)\s*\(", re.M)


# `.test.ts` is first of all the default name of Jest and Vitest, whose `test(` is often a global:
# no import to recognise, and `test(` is what Playwright writes too. A `.test.*` file with no
# runner import is therefore read only if it shows Playwright: a built-in fixture taken by an
# async callback, or `test` itself taken from a fixtures module (plain data also lives in files
# called `fixtures`). Same proof asked of `.spec.tsx` and the like, where component tests live.
PLAYWRIGHT_SIGN = re.compile(
    r"\basync\s*\(\s*\{[^{}()]*\b(?:page|request|context|browser)\b[^{}()]*\}\s*(?:,\s*\w+\s*)?\)\s*=>|"
    r"""(?:\{[^{}]*\btest\b[^{}]*\}|\btest)\s*(?:from\s+|=\s*require\(\s*)['"][^'"]*fixtures?\b[^'"]*['"]""",
    re.I)
NAMED_AS_PLAYWRIGHT = re.compile(r"\.spec\.(?:js|ts|mjs|cjs)$")


def find_spec_files(tests_dir):
    """Playwright tests only: (read, set aside). A file set aside is never scored, always named."""
    out, skipped = [], []
    for p in _walk(tests_dir):
        if not SPEC_GLOB.search(os.path.basename(p)):
            if TEST_FILE.search(p):
                skipped.append(p)
            continue
        # Lu une seule fois : `read(p)` etait appele deux fois par fichier candidat, la seconde
        # dans la ligne juste en dessous (B19). Sans consequence sur le resultat, mais un fichier
        # qui change entre les deux lectures se scanne dans deux etats differents.
        body = read(p)
        head = body[:4000]
        if PLAYWRIGHT_IMPORT.search(head):
            out.append(p)
        elif FOREIGN_RUNNER.search(head) or JASMINE_STYLE.search(body):
            skipped.append(p)
        elif not NAMED_AS_PLAYWRIGHT.search(p) and not PLAYWRIGHT_SIGN.search(body):
            skipped.append(p)
        else:
            out.append(p)     # no runner signal either way: judged, as before
    return out, skipped


def find_support_files(tests_dir, spec_files):
    """Page objects and fixtures. Under POM-as-fixtures — which `automate` mandates — the
    selectors live here, not in the specs. Scoring selector quality on the specs alone
    reported 0 role selectors and 0 raw selectors for a suite that is entirely POM-based
    (found by running the tool on US-EVAL-001)."""
    specs = set(spec_files)
    return [p for p in _walk(tests_dir)
            if p not in specs
            and not TEST_FILE.search(os.path.basename(p))     # ecarte : ni juge, ni objet de page
            and SOURCE_GLOB.search(os.path.basename(p))
            and not os.path.basename(p).startswith("playwright.config")]


def split_tests(code, bare=None):
    """Return [(title, start_line, end_line)] — 1-indexed, end exclusive.

    A test block ends where the next test declaration begins (or at EOF). Coarse but
    sufficient: we only need to attribute a line to its owning test.
    """
    if bare is None:
        code, bare = mask_js(code)
    tests = read_tests(code, bare)[0]
    ends = [t["line"] for t in tests[1:]] + [code.count("\n") + 2]
    return [(t["title"], t["line"], end) for t, end in zip(tests, ends)]


class SuiteTally:
    """Les compteurs et constats d'une suite, remplis fichier par fichier."""

    def __init__(self):
        self.findings = []
        self.tests_total = 0
        self.skipped = []           # "fichier:ligne" des tests que Playwright ne lance jamais
        self.conditional = []       # ... et de ceux qu'une condition peut faire sauter
        self.tests_with_real_assertion = 0
        self.tests_with_forbidden_wait = 0
        self.selector_role = 0
        self.selector_raw = 0
        # Les constats qui n'existent que parce que la suite n'a pas adopte NOS conventions sont mis
        # de cote pendant le balayage, puis reintegres seulement si la dimension correspondante
        # s'avere applicable (ou si le profil `qaia` est demande). Ils ne peuvent pas etre filtres au
        # fil du balayage : l'applicabilite de la tracabilite ne se connait qu'a la fin.
        self.convention_findings = {"selector": [], "traceability": [], "pom": []}
        self.tagged_tests = 0
        self.unread = []            # "fichier:ligne" des appels `test(` ou aucun test n'est reconnu
        self.dynamic = []           # ... et des tests dont le titre est calcule
        self.elsewhere = []         # ... et des tests dont le corps est une fonction nommee
        self.untitled = 0           # parmi eux, ceux ou rien de lisible ne porte de reference
        self.ids_per_test = []
        self.seen_ids = set()


def pct(num, den):
    return 0.0 if den == 0 else num / den


def find_page_objects(tests_dir):
    """Rend (pages/ present, chemin des fixtures, pages/ porte des localisateurs)."""
    # A suite is laid out either as `tests/{pages,fixtures.js,*.spec.js}` or as
    # `automation/{tests/*.spec.js, pages/, fixtures.js}`. Looking only under tests_dir reported
    # `pom-missing` on suites whose pages/ sat one level up -- a false finding that appeared in
    # several campaign JSONs and that two independent judges flagged as a probable tool bug before
    # anyone checked. Look in both places, and remember which one won so support files and
    # citations resolve there too.
    pom_roots = [tests_dir, os.path.dirname(tests_dir.rstrip(os.sep))]
    pom_root = next((r for r in pom_roots if os.path.isdir(os.path.join(r, "pages"))), None)
    has_pages_dir = pom_root is not None
    fixtures_path = None
    for root in pom_roots:
        for cand in ("fixtures.js", "fixtures.ts", "fixtures.mjs"):
            p = os.path.join(root, cand)
            if os.path.isfile(p):
                fixtures_path = p
                break
        if fixtures_path:
            break

    # Un `pages/` peut exister et ne rien contenir : la dimension `pom_as_fixtures` creditait
    # l'existence de deux chemins, donc 20 points qu'aucune suite ne pouvait perdre. On regarde
    # ce qu'il y a dedans -- au moins un localisateur dans au moins un objet de page (B12).
    pom_has_locators = False
    if pom_root:
        pages_dir = os.path.join(pom_root, "pages")
        for dirpath, _dirs, files in os.walk(pages_dir):
            for name in files:
                if not name.endswith((".js", ".ts", ".mjs", ".cjs")):
                    continue
                body = read(os.path.join(dirpath, name))
                if ROLE_SELECTOR.search(body) or RAW_SELECTOR.search(body):
                    pom_has_locators = True
                    break
            if pom_has_locators:
                break
    return has_pages_dir, fixtures_path, pom_has_locators


def scan_line(tally, rel, i, raw_line, line, tests_dir):
    """Ce qui se cherche a l'identique dans un test et dans un objet de page. Rend vrai si la
    ligne porte une attente interdite. `raw_line` garde les commentaires, `line` peut les avoir
    perdus."""
    for cm in CITATION.finditer(raw_line):
        target = cm.group(1)
        # resolved against the tests dir and against its parent (a suite root), the two
        # places a relative citation in a spec can plausibly mean
        if not any(os.path.exists(os.path.join(base, target))
                   for base in (tests_dir, os.path.dirname(tests_dir.rstrip(os.sep)))):
            tally.findings.append({"kind": "dead-citation", "file": rel, "line": i,
                                   "detail": "cites " + target + ", which does not exist: "
                                             "evidence offered that cannot be inspected",
                                   "blocking": False})
    # Le code seul, jamais la ligne brute : du code mis en commentaire etait signale comme
    # attente interdite ou comme selecteur (B16/B17).
    code = code_of(line)
    wait = first_match(FORBIDDEN_WAITS, code)
    if wait:
        tally.findings.append({"kind": "forbidden-wait", "file": rel, "line": i,
                               "detail": wait, "blocking": False})
    if RAW_SELECTOR.search(code) or XPATH_SELECTOR.search(code):
        tally.selector_raw += 1
        tally.convention_findings["selector"].append(
            {"kind": "fragile-selector", "file": rel, "line": i,
             "detail": line.strip()[:160], "blocking": False})
    if ROLE_SELECTOR.search(code):
        tally.selector_role += 1
    return bool(wait)


def scan_test(tally, rel, block, raw_lines, lines, bare_lines, flagged_ids, shape):
    """Juge UN test : corps vide, assertions reelles, preuve a sens unique, tracabilite."""
    title, start, end = block
    tally.tests_total += 1
    skipped = start in shape["skipped"]
    if skipped:
        tally.skipped.append("%s:%d" % (rel, start))
    elif start in shape["conditional"]:
        tally.conditional.append("%s:%d" % (rel, start))
    body = "\n".join(raw_lines[start - 1:end - 1])
    body_lines = join_chains("\n".join(lines[start - 1:end - 1]))
    bare_body = join_chains("\n".join(bare_lines[start - 1:end - 1]))

    # A test whose body holds no executable statement at all — empty braces, or nothing
    # but comments describing what someone meant to write. It runs, does nothing, and
    # reports PASS, so a dashboard shows green for a feature with no coverage. Playwright
    # has `test.fixme()` for exactly this, and it reports as skipped instead.
    # Found 2026-08-09 on `Jokimbe/ComfyUI-DrawThings-gRPC`: nine such tests, no
    # `test.fixme`/`test.skip` anywhere in the repository. Blocking — a green that means
    # nothing is worse than a red.
    decl = shape["declared"][start]
    declared_placeholder = skipped or decl["modifier"] in DECLARED_PLACEHOLDER
    # Le corps commence apres l'ouverture du rappel, ou qu'elle soit : ni les options ni les
    # parametres ecrits sur plusieurs lignes ne sont des instructions.
    first, col = shape["body"].get(start) or (start + 1, 0)
    inner = [ln[col if k == 0 else 0:] for k, ln in enumerate(lines[first - 1:end - 1])]
    # `test(c.name, runCase)` : le corps est ailleurs, ce qui suit la declaration n'est pas a lui.
    elsewhere = start in shape["elsewhere"] and not skipped
    if elsewhere:
        tally.elsewhere.append("%s:%d" % (rel, start))
    if not declared_placeholder and not elsewhere and not [
            ln for ln in inner if code_of(ln).strip() and not EMPTY_BODY_NOISE.match(code_of(ln))]:
        tally.findings.append({"kind": "empty-test-body", "file": rel, "line": start,
                         "detail": "no executable statement: " + title[:120],
                         "blocking": True})
    real_assertions = len([
        1 for ln, seen in zip(body_lines, bare_body)
        # Les tautologiques sortent du compte au meme titre que les creuses : elles
        # etaient signalees comme bloquantes ET creditees au budget, ce qui revenait a
        # payer pour une assertion qu'on venait de declarer sans valeur.
        if EXPECT_CALL.search(seen)
        and not any(rx.search(code_of(ln)) for rx, _ in HOLLOW_ASSERTIONS)
        and not TAUTOLOGICAL.search(code_of(ln))
    ])
    # Verification held by a throwing wait or by a page object counts: it fails the test.
    real_assertions += len([1 for ln in bare_body if INDIRECT_ASSERTION.search(ln)])
    # Essaye et RETIRE le 2026-11-23 (#112) : ne pas crediter un test dont toutes les
    # assertions sont faibles (`toBeTruthy()`...). Mesure sur les six suites etrangeres :
    # un seul cas, et c'est un faux positif -- `expect(response.ok()).toBeTruthy()` vaut
    # `toBe(true)` sur un booleen. Une regle lexicale qui punit un idiome n'entre pas.
    if elsewhere:
        pass
    elif real_assertions and not skipped:
        tally.tests_with_real_assertion += 1
        if not shape["checked"][start]:
            tally.findings.append({"kind": "conditional-assertion", "file": rel, "line": start,
                             "detail": "every assertion of this test sits under a condition: if the "
                                       "condition is false, the test passes without checking "
                                       "anything: " + title[:120],
                             "blocking": False})
    elif declared_placeholder:
        # `test.fixme(...)` reports as SKIPPED, not passed. It has no assertion by
        # design and reproaching it is reproaching the remedy.
        #
        # This exemption was added to `empty-test-body` and NOT to its twin, which kept
        # firing on the same repositories, the same lines, for the same reason — 24
        # findings across `solidcouch/solidcouch` and `Studio-Saelix/sencho`, still live
        # a batch after the campaign reported the defect as fixed.
        #
        # "Fixed for the case in front of me rather than for the class": batch 3 named
        # the pattern, batch 4 committed it again, and nobody re-ran the earlier batches
        # to notice. Found by an adversarial triage pass that did re-run them.
        pass
    else:
        tally.findings.append({"kind": "test-without-assertion", "file": rel, "line": start,
                         "detail": title[:160], "blocking": True})
    # Whole-evidence check: fires only when EVERY assertion in the test is one-sided.
    # A test that asserts `not.toBe(200)` and then reads the error body is fine.
    assertion_lines = [ln for ln in body_lines if EXPECT_CALL.search(code_of(ln))]
    if assertion_lines and not elsewhere and all(first_match(SINGLE_SIDED, ln) for ln in assertion_lines):
        tally.findings.append({"kind": "single-sided-evidence", "file": rel, "line": start,
                         "detail": "every assertion in this test is one-sided ("
                                   + first_match(SINGLE_SIDED, assertion_lines[0])
                                   + "): it cannot distinguish the refusal under test from "
                                     "any other refusal, nor from the forbidden behaviour "
                                     "returning a different value",
                         "blocking": False})

    # La tracabilite se compte sur TOUTE reference d'exigence ; le recoupement avec le
    # cahier de tests, lui, ne vaut que pour NOS identifiants. Un `JIRA-1234` compte
    # donc comme trace, mais n'est jamais declare « pendant » faute de figurer dans un
    # cahier QAIA -- sans cette separation, noter une suite tierce en fournissant un
    # cahier aurait signale chacun de ses identifiants comme invente.
    # L'option `tag` de Playwright vaut le titre : `--grep` y trouve l'identifiant aussi (#159).
    labels = [decl["label"]] + shape["tags"].get(start, [])
    tag = [m.group(0).lstrip("@") for m in map(QAIA_TAG.search, labels) if m]
    ref = tag or any(REQ_REF.search(label) for label in labels)
    if ref:
        tally.tagged_tests += 1
    if tag:
        # Une entree par TEST : `seen_ids` est un ensemble et perd la multiplicite,
        # dont la penalite de tracabilite a besoin (B14).
        tally.ids_per_test.append(tag)
    for sid in sorted(set(tag)):
        tally.seen_ids.add(sid)
        if sid in flagged_ids and not FLAG_IN_CODE.search("\n".join([body] + labels[1:])):
            tally.findings.append({"kind": "flag-dropped", "file": rel, "line": start,
                             "detail": sid + " rests on an open question in the test book "
                                       "(@low-confidence / # open: Q) and the generated test "
                                       "carries no trace of it: a red here is "
                                       "indistinguishable from a regression",
                             "blocking": True})
    if decl["dynamic"]:
        tally.dynamic.append("%s:%d" % (rel, start))
    if decl["dynamic"] and not ref:
        # La reference est peut-etre dans les donnees du titre : ni creditee, ni reprochee.
        tally.untitled += 1
    elif not ref:
        # `else:` ici se serait raccroche a `if tag:` et aurait declare non tracable un
        # test parfaitement trace par une convention etrangere. La condition est donc
        # ecrite en toutes lettres plutot que deduite de la branche precedente.
        tally.convention_findings["traceability"].append(
            {"kind": "untraceable-test", "file": rel, "line": start,
             "detail": "no requirement reference in the test title or tags: " + title[:120],
             "blocking": False})


def scan_spec(tally, path, tests_dir, flagged_ids, check_pom):
    """Parcourt un fichier de tests : ses lignes, puis chacun de ses tests."""
    text = read(path)
    # `raw_lines` pour ce qui se lit dans les commentaires (citations, drapeaux) ; `lines`
    # pour tout le reste, commentaires blanchis.
    raw_lines = text.split("\n")
    code, bare = mask_js(text)
    powerless, bare = powerless_assertions(code, bare)
    lines, bare_lines = code.split("\n"), bare.split("\n")
    rel = os.path.relpath(path, tests_dir)
    blocks = split_tests(code, bare)
    shape = suite_shape(code, bare)
    for ln, name in shape["focused"]:
        tally.findings.append({"kind": "focused-test", "file": rel, "line": ln,
                         "detail": name + ": every test that is not focused is left out of the run, "
                                          "and the report stays green",
                         "blocking": True})
    tally.unread.extend("%s:%d" % (rel, ln) for ln in shape["unread"])
    wait_lines = []
    tally.findings.extend(dict(f, file=rel) for f in powerless)

    for i, line in enumerate(lines, start=1):
        if scan_line(tally, rel, i, raw_lines[i - 1], line, tests_dir):
            wait_lines.append(i)
        if TAUTOLOGICAL.search(code_of(line)):
            tally.findings.append({"kind": "tautological-assertion", "file": rel, "line": i,
                             "detail": "le sujet de cette assertion est un litteral : sa "
                                       "valeur est connue a l'ecriture et le SUT n'y "
                                       "participe pas -- elle ne peut pas echouer",
                             "blocking": True})
        hollow = first_match(HOLLOW_ASSERTIONS, code_of(line))
        if hollow:
            tally.findings.append({"kind": "hollow-assertion", "file": rel, "line": i,
                             "detail": hollow, "blocking": True})
        weak = first_match(WEAK_ASSERTIONS, code_of(line))
        if weak:
            tally.findings.append({"kind": "weak-assertion", "file": rel, "line": i,
                             "detail": weak, "blocking": False})

    # Discipline temporelle (#112) : une attente fixe hors de tout test -- dans un hook
    # `beforeEach` ou un helper du fichier -- touche chacun des tests du fichier.
    # Une attente d'un test ou d'un groupe saute ne coute rien ; celle d'un hook ecrit APRES un test
    # saute coute a tous, alors que le decoupage l'attribue a ce test.
    wait_lines = [w for w in wait_lines if not any(a <= w <= b for a, b in shape["dead"])]
    active = [b for b in blocks if b[1] not in shape["skipped"]]
    wait_outside = any(not any(s <= w < e for _t, s, e in active) for w in wait_lines)
    for title, start, end in active:
        if wait_outside or any(start <= w < end for w in wait_lines):
            tally.tests_with_forbidden_wait += 1

    for block in blocks:
        scan_test(tally, rel, block, raw_lines, lines, bare_lines, flagged_ids, shape)

    if check_pom:
        uses_fixtures = re.search(r"require\s*\(\s*['\"].*fixtures|from\s+['\"].*fixtures", text)
        if not uses_fixtures:
            tally.convention_findings["pom"].append(
                {"kind": "pom-bypassed", "file": rel, "line": 1,
                 "detail": "pages/ and fixtures exist but this spec does not import the fixtures",
                 "blocking": False})


def cross_check_book(tally, feature_ids):
    """Rapproche les identifiants des tests et ceux du cahier, dans les deux sens."""
    # Scenarios present in the test book but with no test carrying their ID.
    # L'autre sens, et c'est celui qui manquait. La tracabilite ne verifiait que
    # cahier -> test : « le titre porte-t-il un tag ? ». Un test etiquete
    # `@QAIA-US-004-043` alors qu'aucun scenario 043 n'existe marquait donc 25/25 -- alors que
    # les deux ensembles etaient deja en main. **Un tag qui ne resout rien est pire que pas de
    # tag : il ressemble a de la tracabilite.** Sept cas dans la vitrine du projet
    # (`US-004-039` a `-045`), trouves en la relisant, jamais par l'outil.
    # Bloquant : un lecteur ne peut pas distinguer un scenario supprime d'un identifiant invente.
    # ... mais UNIQUEMENT dans l'espace de noms du cahier. Une suite porte legitimement des
    # tags d'autres familles -- `@QAIA-VIS-001`, `@QAIA-A11Y-...`, `@QAIA-CP-...` -- pour des
    # tests visuels, d'accessibilite ou de contrat qui n'ont aucun scenario Gherkin et n'en
    # attendent pas. La premiere version signalait 18 cas la ou 7 sont reels : elle reprochait
    # a la suite d'avoir des espaces de noms separes, ce qui est le bon choix.
    # Encore « la regle est-elle applicable ? » -- la meme faute que les 279 selecteurs.
    def namespace(sid):
        parts = sid.rsplit("-", 1)
        return parts[0] if len(parts) == 2 and parts[1].isdigit() else sid

    book_namespaces = {namespace(s) for s in feature_ids}
    dangling = sorted(s for s in (tally.seen_ids - feature_ids)
                      if namespace(s) in book_namespaces) if feature_ids else []
    # Combien de TESTS portent un de ces identifiants -- pas combien d'identifiants distincts
    # sont pendants. Dix tests partageant un meme identifiant pendant n'etaient penalises
    # qu'une fois, parce que `seen_ids` est un ensemble et perd la multiplicite (B14).
    _dangling = set(dangling)
    tests_with_dangling_id = sum(1 for ids in tally.ids_per_test if _dangling & set(ids))
    for sid in dangling:
        tally.findings.append({"kind": "test-without-scenario", "file": "<suite>", "line": 0,
                         "detail": sid + " — aucun scenario de ce nom dans le cahier de test",
                         "blocking": True})

    orphan_scenarios = sorted(feature_ids - tally.seen_ids) if feature_ids else []
    for sid in orphan_scenarios:
        tally.findings.append({"kind": "scenario-without-test", "file": "<testbook>", "line": 0,
                         "detail": sid, "blocking": False})
    return orphan_scenarios, tests_with_dangling_id


def suite_budget(tally, profile, has_pages_dir, fixtures_path, pom_has_locators,
                 tests_with_dangling_id):
    """Rend (dimensions notees, dimensions ecartees avec leur raison, points par dimension)."""
    selectors_total = tally.selector_role + tally.selector_raw
    selectors_applicable = selectors_total > 0
    if selectors_total == 0:
        # Ni punir ni recompenser : la dimension sort du budget et le reste est renormalise
        # (meme traitement que le mode tiers, cinquante lignes plus bas). Elle valait 25 points
        # pleins, si bien qu'une suite sans aucun localisateur encaissait la note maximale sur
        # une dimension qu'elle n'exerce pas -- « non applicable » note comme « parfait » (B13).
        robust_selectors = 0.0
        tally.findings.append({"kind": "no-selector-detected", "file": ".", "line": 0,
                         "detail": "no locator call found in specs or page objects; the selector "
                                   "dimension is not applicable and was not penalised",
                         "blocking": False})
    else:
        robust_selectors = round(25 * pct(tally.selector_role, selectors_total), 1)

    # --- budget CONDITIONNEL : une dimension se note quand la suite la montre ------------
    #
    # L'ancien code avait deux budgets figes -- le notre, et un budget « tiers » reduit a une
    # seule ligne qu'il fallait demander par un drapeau. Les deux se trompaient : le premier
    # notait l'allegeance a nos conventions, le second jetait trois dimensions meme quand la
    # suite les satisfaisait parfaitement. Une suite tierce impeccablement tracee par ses
    # propres identifiants n'en tirait aucun credit.
    #
    # Desormais chaque ligne porte sa condition d'applicabilite, et le budget se remet a
    # l'echelle sur celles qui s'appliquent. Une dimension exclue est NOMMEE, jamais notee zero.
    WEIGHTS = {"substantive_assertions": 30.0, "robust_selectors": 25.0,
               "pom_as_fixtures": 20.0, "traceability": 25.0,
               "timing_discipline": 15.0}

    # `timing_discipline` est, avec `substantive_assertions`, la seconde dimension TOUJOURS
    # applicable : une attente fixe (`waitForTimeout`, `networkidle`) est une fragilite chez tout
    # le monde, independamment de toute convention de ce projet -- la documentation de Playwright
    # la deconseille elle-meme. Avant elle, `realworld` obtenait 100,0 avec ses attentes fixes au
    # compteur : une seule dimension notee, parfaite, lue comme une suite parfaite (#112).
    applicable = {"substantive_assertions": True, "timing_discipline": True}
    excluded = {}

    # Selecteurs : notes seulement si la suite emploie des localisateurs par role QUELQUE PART.
    # Une suite qui n'en emploie aucun n'est PAS notee a la baisse : on ne peut pas distinguer
    # « a choisi CSS deliberement » de « ne connait pas mieux ». La difference est reelle --
    # `realworld-apps/realworld` PUBLIE un contrat de selecteurs CSS (`specs/e2e/SELECTORS.md`)
    # que toute implementation doit honorer, et l'ancien defaut a produit 279 constats contre
    # un contrat documente. 279 sur 428 constats, pour une seule ligne de barème.
    # `selectors_applicable` (au moins un localisateur quelque part) est une precondition DURE,
    # dans les deux profils. En la court-circuitant sous `qaia`, la dimension devenait applicable
    # avec une valeur brute de 0 : une suite Playwright PUREMENT API -- le cas normal d'une suite
    # generee sur une US d'API, qui n'a aucun localisateur -- passait de 73,3 a 55,0. Une
    # regression de note sur la production propre du projet, et le constat `no-selector-detected`
    # continuait d'affirmer « was not penalised » dans le rapport ou elle venait d'etre notee
    # zero. Releve par une relecture developpeur en contexte vierge.
    if selectors_applicable and (profile == "qaia" or tally.selector_role > 0):
        applicable["robust_selectors"] = True
    else:
        excluded["robust_selectors"] = (
            "no role-based locator anywhere in this suite: we cannot tell a deliberate CSS "
            "contract from an uninformed choice, so the dimension is NOT ASSESSED rather than "
            "graded down" if selectors_applicable else
            "no locator call found at all: the dimension does not apply")

    # Objets de page : notes seulement si la suite montre une structure d'objets de page. POM
    # est une architecture parmi d'autres ; l'exiger, c'est noter un choix de conception.
    if profile == "qaia" or has_pages_dir or fixtures_path:
        applicable["pom_as_fixtures"] = True
    else:
        excluded["pom_as_fixtures"] = ("this suite shows no page-object structure: POM is one "
                                       "architecture among several, NOT ASSESSED")

    # Tracabilite : notee seulement si au moins un test porte une reference d'exigence. Meme
    # regle qu'un etage plus bas -- une suite qui ne trace pas n'est pas notee zero, elle est
    # declaree non evaluee. 128 des 428 constats de `realworld` reprochaient a ses tests de
    # n'etre pas traces vers un cahier de tests QUI N'EXISTE PAS.
    titled = tally.tests_total - tally.untitled
    if titled and (profile == "qaia" or tally.tagged_tests > 0):
        applicable["traceability"] = True
    else:
        excluded["traceability"] = (
            "every title is computed at run time and shows no reference in the code, NOT ASSESSED"
            if not titled else "no test carries a requirement reference: this suite has no "
                                    "traceability convention to measure, NOT ASSESSED")

    # Un test saute n'est ni credite ni reproche : ses assertions ne s'executent pas (#156). La
    # tracabilite, elle, est une propriete du code ecrit et garde tous les tests.
    active = tally.tests_total - len(tally.skipped)
    raw_values = {
        "substantive_assertions": pct(tally.tests_with_real_assertion, active - len(tally.elsewhere)),
        # `robust_selectors` est deja une note sur 25 : on la ramene en fraction.
        "robust_selectors": (robust_selectors / 25.0) if selectors_applicable else 0.0,
        # Credite sur le CONTENU, pas sur l'existence de deux chemins : un `pages/` vide et un
        # `fixtures.js` vide encaissaient les 20 points pleins. Moitie pour la structure
        # presente, moitie pour des objets de page qui portent effectivement des localisateurs
        # -- c'est ce que la dimension pretend mesurer (B12).
        "pom_as_fixtures": (0.5 if (has_pages_dir and fixtures_path) else 0.0)
                           + (0.5 if pom_has_locators else 0.0),
        # Un test dont le tag ne resout aucun scenario ne compte plus comme trace.
        # `tagged_tests` compte des TESTS, `dangling` comptait des IDENTIFIANTS distincts :
        # dix tests partageant un meme identifiant pendant n'etaient penalises qu'une fois.
        # On penalise les tests concernes (B14).
        "traceability": pct(max(0, tally.tagged_tests - tests_with_dangling_id), titled),
        # Part des tests qu'aucune attente fixe ne touche, ni dans leur corps ni dans un hook.
        "timing_discipline": 1.0 - pct(tally.tests_with_forbidden_wait, active),
    }

    total_weight = sum(WEIGHTS[k] for k in applicable) or 1.0
    budget = dict((k, round(raw_values[k] * WEIGHTS[k] * 100.0 / total_weight, 1))
                  for k in applicable)
    return applicable, excluded, budget


def static_track(spec_files, support_files, tests_dir, feature_ids, flagged_ids=frozenset(),
                 profile="universal", third_party=None):
    """Scores a Playwright suite. The UNIVERSAL budget is the default path.

    Inverted on 2026-08-24, one floor above the same fix applied to `structural_score.py`.
    Three of the four budget lines encode QAIA's own conventions, and applying them to a suite
    that never adopted them measures allegiance, not quality. The old design made that the
    default and put the exception behind `--third-party`; a tool whose job is to judge cannot
    have "this is not mine" wired into its default path.

    Each budget line is now CONDITIONAL on the suite showing the convention it measures:

      - `traceability` is scored only if at least one test carries a requirement reference.
      - `pom_as_fixtures` is scored only if the suite shows a page-object structure at all.
      - `robust_selectors` is scored only if the suite uses role-based locators somewhere. A
        suite that uses none is NOT graded down: we cannot distinguish "deliberately chose CSS"
        from "does not know better", and the difference is real -- see below.

    The applicable lines are rescaled onto 100 and the excluded ones are NAMED, never zeroed.

    `profile="qaia"` restores the convention lines as mandatory, for suites this project
    generated -- where they ARE the contract.

    `third_party` is kept as a DEPRECATED alias: True -> universal (now the default),
    False -> qaia (the old default).

    The original note, kept because it is the evidence:

    Three of the four budget lines encode QAIA's own conventions: POM-as-fixtures and tag
    traceability are mandated by `automate` SKILL.md, and the selector rule assumes CSS
    locators are incidental. A mature third-party suite fails all three for reasons that are
    not defects. Measured on `realworld-apps/realworld` (2026-08-09): 428 findings, of which 279
    flagged selectors that the project *publishes as a contract* every implementation must
    provide (`specs/e2e/SELECTORS.md`), 128 flagged tests as untraceable to a test book that
    does not exist, and 1 demanded a `pages/` directory. One finding out of 428 was real.

    So the score was 30.0/100 for a suite that had earned 30.0 out of the 30 points it could
    possibly earn. A number that low says "this is not QAIA-shaped", not "this is bad", and
    reporting it as a quality score would be a straightforward lie about someone else's work.

    This mode rescales the budget onto the dimensions that transfer, and demotes the three
    convention rules to advisory — same idiom already used below when no selector is found:
    not applicable, not penalised, and *said out loud* rather than silently dropped.
    """
    if third_party is not None:
        profile = "universal" if third_party else "qaia"
    tally = SuiteTally()
    has_pages_dir, fixtures_path, pom_has_locators = find_page_objects(tests_dir)

    for path in spec_files:
        scan_spec(tally, path, tests_dir, flagged_ids, has_pages_dir and fixtures_path)

    # Page objects / fixtures: selectors, waits and citations count here too -- the fifth judge
    # found a dead citation in a page object rather than in a spec.
    for path in support_files:
        rel = os.path.relpath(path, tests_dir)
        for i, line in enumerate(read(path).split("\n"), start=1):
            scan_line(tally, rel, i, line, line, tests_dir)

    if not has_pages_dir or not fixtures_path:
        tally.convention_findings["pom"].append({"kind": "pom-missing", "file": ".", "line": 0,
                         "detail": "automate SKILL.md mandates POM-as-fixtures (pages/ + fixtures.js); "
                                   + ("pages/ missing" if not has_pages_dir else "fixtures file missing"),
                         "blocking": False})

    orphan_scenarios, tests_with_dangling_id = cross_check_book(tally, feature_ids)

    # --- refus de rendre un verdict sur un parse vide -----------------------------------------
    #
    # `pct()` rend 0,0 quand le denominateur est nul, si bien qu'un `--tests-dir` mal pointe
    # rendait « score 0,0 » -- un verdict affirmatif sur un repertoire ou l'outil n'a rien lu.
    # `structural_score.py` refuse deja cela (UNSCORED, #105) et `spec_suite_drift.py` depuis
    # ce matin (UNCOMPARABLE) ; l'outil frere du meme diff ne le faisait pas. Troisieme etage
    # du meme escalier, corrige au troisieme passage.
    unread = [{"kind": "unread-test-calls", "file": ".", "line": 0,
               "detail": "%d `test(` call(s) could not be read as a test and are NOT counted: %s"
                         % (len(tally.unread), ", ".join(tally.unread))}] if tally.unread else []
    if tally.tests_total == 0:
        why = ("no test found: %d spec file(s) scanned" % len(spec_files) if spec_files
               else "no Playwright spec file found under this directory")
        return {
            "score": None, "gate": "UNSCORED", "budget": {},
            "counts": {"spec_files": len(spec_files), "tests": 0, "tests_unread": len(tally.unread)},
            "findings": [], "notes": [{"kind": "suite-unreadable", "file": ".", "line": 0,
                                       "detail": why + " -- no score is emitted, a number here "
                                                 "would measure this tool's blindness, not the "
                                                 "suite"}] + unread,
            "profile": profile,
            "scoreScope": {"assessed": [], "excluded": [], "narrow": True,
                           "comparableWith": None},
        }

    # Meme refus quand tout est saute, ou que chaque corps est passe par son nom : rien n'est lu de ce
    # qui tourne, donc rien n'est note.
    if tally.tests_total == len(tally.skipped) + len(tally.elsewhere):
        return {
            "score": None, "gate": "UNSCORED", "budget": {},
            "counts": {"spec_files": len(spec_files), "tests": tally.tests_total,
                       "tests_active": len(tally.elsewhere), "tests_skipped": len(tally.skipped),
                       "tests_unread": len(tally.unread)},
            "findings": tally.findings,
            "notes": [{"kind": "bodies-not-read", "file": ".", "line": 0,
                       "detail": "no test body could be read: each is passed as a named function, so no "
                                 "score is emitted: " + ", ".join(tally.elsewhere)}
                      if tally.elsewhere else
                      {"kind": "suite-skipped", "file": ".", "line": 0,
                       "detail": "every test of this suite is skipped: nothing runs, so no score "
                                 "is emitted"}] + unread,
            "profile": profile,
            "scoreScope": {"assessed": [], "excluded": [], "narrow": True,
                           "comparableWith": None},
        }

    applicable, excluded, budget = suite_budget(
        tally, profile, has_pages_dir, fixtures_path, pom_has_locators, tests_with_dangling_id)

    # Les constats de convention ne remontent que pour les dimensions effectivement notees.
    # Sans cette porte, une suite dont on a decide de ne pas juger les selecteurs recevait
    # quand meme un constat par selecteur CSS : le score se taisait et les constats criaient.
    for key, dim in (("selector", "robust_selectors"), ("traceability", "traceability"),
                     ("pom", "pom_as_fixtures")):
        if dim in applicable:
            tally.findings.extend(tally.convention_findings[key])

    # Une dimension non evaluee est un ETAT, pas un defaut : elle va dans `notes`. Mise dans
    # `findings`, elle rendait « nombre de constats » inutilisable comme mesure -- exactement la
    # faute commise puis corrigee le meme jour un etage plus bas, dans `structural_score.py`.
    notes = list(unread)
    for dim, why in sorted(excluded.items()):
        notes.append({"kind": "dimension-not-assessed", "file": ".", "line": 0,
                      "detail": "%s EXCLUDED from the budget, not scored zero -- %s. The "
                                "remaining dimensions were rescaled to 100." % (dim, why)})

    # Le signal reste dit, sans etre affirme comme un defaut. Ne rien dire du tout serait
    # l'exces inverse : une suite entierement en selecteurs CSS PEUT etre fragile, on ignore
    # simplement si c'est un choix. On rapporte le fait ; le lecteur tranche.
    if "robust_selectors" in excluded and tally.selector_raw:
        notes.append({"kind": "raw-selectors-observed", "file": ".", "line": 0,
                      "detail": "%d raw CSS/XPath locator(s) observed and NOT counted against "
                                "this suite. If they are not a deliberate published contract, "
                                "they are a known fragility -- a judgement only the suite's "
                                "owner can make." % tally.selector_raw})

    for kind, where, what in (
            ("skipped-tests", tally.skipped, "never run (skipped by their declaration, their group "
             "or their body) and are left out of the assertion and timing ratios"),
            ("conditionally-skipped-tests", tally.conditional, "can be skipped by a condition this "
             "tool cannot evaluate, and are counted as active"),
            ("bodies-not-read", tally.elsewhere, "pass their body as a named function: its assertions are "
             "not read, and the test is left out of the assertion ratio"),
            ("variable-titles", tally.dynamic, "have a title computed at run time: a reference held in "
             "its data is not read, and is neither credited nor reproached")):
        if where:
            notes.append({"kind": kind, "file": ".", "line": 0,
                          "detail": "%d of %d test(s) %s: %s" % (len(where), tally.tests_total,
                                                                 what, ", ".join(where))})

    score = round(sum(budget.values()), 1)

    return {
        "score": score,
        "budget": budget,
        "counts": {
            "spec_files": len(spec_files),
            "tests": tally.tests_total,
            "tests_active": tally.tests_total - len(tally.skipped),
            "tests_skipped": len(tally.skipped),
            "tests_conditionally_skipped": len(tally.conditional),
            "tests_unread": len(tally.unread),
            "tests_with_real_assertion": tally.tests_with_real_assertion,
            "tests_with_forbidden_wait": tally.tests_with_forbidden_wait,
            "role_selectors": tally.selector_role,
            "raw_selectors": tally.selector_raw,
            "tagged_tests": tally.tagged_tests,
            "testbook_scenarios": len(feature_ids),
            "scenarios_without_test": len(orphan_scenarios),
        },
        "findings": tally.findings,
        "notes": notes,
        "profile": profile,
        # Un nombre « sur 100 » doit dire ce qu'il couvre. Quand une seule dimension s'applique,
        # 100,0 signifie « parfait sur la substance des assertions », pas « suite parfaite » --
        # et `realworld` obtient exactement cela avec huit attentes interdites au compteur. Le
        # score n'est pas faux, il est ETROIT ; le taire serait la meme faute qu'un verdict
        # fabrique sur un parse vide.
        "scoreScope": {
            "assessed": sorted(applicable),
            "excluded": sorted(excluded),
            # Comparable a un autre score seulement si les memes dimensions y sont evaluees.
            "comparableWith": "profile=%s + dimensions=%s" % (profile, "+".join(sorted(applicable))),
            "narrow": len(applicable) < 3,
        },
    }


# ------------------------------------------------------------------------- mutation track

def _bump_number(txt):
    try:
        if "." in txt:
            return str(float(txt) + 1)
        return str(int(txt) + 1)
    except ValueError:
        return None


MUTANT_MARK = "__QAIA_MUT__"

# Playwright prints this and exits 1 when the filters select zero tests. Exit 1 also means "a test
# failed", so the two must be told apart by the output or every unselected mutation reads as killed.
NO_TESTS_FOUND = re.compile(r"No tests found", re.I)


def mutate_line(line):
    """Return (mutated_line, description) or (None, None) if nothing mutable here.

    Every mutation makes the expectation FALSE for an app that behaves as the original
    asserted. A correct, load-bearing assertion must therefore turn red.
    """
    # `.not.X(...)` -> `X(...)`: dropping the negation flips the expectation.
    m = re.search(r"\.\s*not\s*\.", line)
    if m:
        return line[:m.start()] + "." + line[m.end():], "drop .not."

    pairs = [("toBeVisible", "toBeHidden"), ("toBeHidden", "toBeVisible"),
             ("toBeEnabled", "toBeDisabled"), ("toBeDisabled", "toBeEnabled"),
             ("toBeChecked", "toBeHidden")]
    for src, dst in pairs:
        m = re.search(r"\.\s*" + src + r"\s*\(", line)
        if m:
            return line[:m.start()] + "." + dst + "(" + line[m.end():], "%s -> %s" % (src, dst)

    # Numeric matchers: shift the expected value so the real one no longer satisfies it.
    for name in ("toHaveCount", "toHaveLength", "toBeLessThan", "toBeLessThanOrEqual"):
        m = re.search(r"\.\s*" + name + r"\s*\(\s*(-?\d+(?:\.\d+)?)\s*\)", line)
        if m:
            if name.startswith("toBeLess"):
                new = "-1"
            else:
                new = _bump_number(m.group(1))
            if new is not None:
                return line[:m.start(1)] + new + line[m.end(1):], "%s(%s) -> %s(%s)" % (name, m.group(1), name, new)
    for name in ("toBeGreaterThan", "toBeGreaterThanOrEqual"):
        m = re.search(r"\.\s*" + name + r"\s*\(\s*(-?\d+(?:\.\d+)?)\s*\)", line)
        if m:
            return line[:m.start(1)] + "999999999" + line[m.end(1):], "%s(%s) -> %s(999999999)" % (name, m.group(1), name)

    # String matchers: append a marker no real UI text can contain.
    for name in ("toHaveText", "toContainText", "toHaveValue", "toHaveAttribute", "toContain", "toHaveTitle"):
        m = re.search(r"\.\s*" + name + r"\s*\(\s*(['\"])((?:\\.|(?!\1).)*)\1", line)
        if m:
            return (line[:m.end(2)] + MUTANT_MARK + line[m.end(2):],
                    "%s('%s') -> '...%s'" % (name, m.group(2)[:40], MUTANT_MARK))

    # Regex matchers (toHaveURL(/x/)): replace with a pattern that cannot match.
    m = re.search(r"\.\s*(toHaveURL|toHaveText|toContainText)\s*\(\s*/((?:\\.|[^/])*)/", line)
    if m:
        return (line[:m.start(2)] + "qaia_mut_never_matches" + line[m.end(2):],
                "%s(/%s/) -> /qaia_mut_never_matches/" % (m.group(1), m.group(2)[:40]))

    # `toEqual([])` / `toEqual({})` -- "nothing was found". The whole a11y idiom is
    # `expect(violations).toEqual([])`, and no operator above touches it: the two a11y assertions of
    # the showcase suite were simply absent from the mutation corpus, silently, which is the same
    # class of gap as counting an unrun mutation as a kill. Requiring a non-empty collection makes
    # the expectation false for an application that really has no violations.
    m = re.search(r"\.\s*(toEqual|toStrictEqual)\s*\(\s*\[\s*\]\s*\)", line)
    if m:
        return (line[:m.start()] + "." + m.group(1) + "(['" + MUTANT_MARK + "'])" + line[m.end():],
                "%s([]) -> %s(['%s'])" % (m.group(1), m.group(1), MUTANT_MARK))
    m = re.search(r"\.\s*(toEqual|toStrictEqual)\s*\(\s*\{\s*\}\s*\)", line)
    if m:
        return (line[:m.start()] + "." + m.group(1) + "({ " + MUTANT_MARK + ": true })" + line[m.end():],
                "%s({}) -> %s({%s: true})" % (m.group(1), m.group(1), MUTANT_MARK))

    # Generic equality on a literal.
    m = re.search(r"\.\s*(toBe|toEqual|toStrictEqual)\s*\(\s*(-?\d+(?:\.\d+)?)\s*\)", line)
    if m:
        new = _bump_number(m.group(2))
        if new is not None:
            return line[:m.start(2)] + new + line[m.end(2):], "%s(%s) -> %s(%s)" % (m.group(1), m.group(2), m.group(1), new)
    m = re.search(r"\.\s*(toBe|toEqual)\s*\(\s*(true|false)\s*\)", line)
    if m:
        flip = "false" if m.group(2) == "true" else "true"
        return line[:m.start(2)] + flip + line[m.end(2):], "%s(%s) -> %s(%s)" % (m.group(1), m.group(2), m.group(1), flip)
    m = re.search(r"\.\s*(toBe|toEqual)\s*\(\s*(['\"])((?:\\.|(?!\2).)*)\2", line)
    if m:
        return (line[:m.end(3)] + MUTANT_MARK + line[m.end(3):],
                "%s('%s') -> '...%s'" % (m.group(1), m.group(3)[:40], MUTANT_MARK))

    return None, None


def split_command(text, windows=os.name == "nt"):
    """`--run-cmd` en liste argv. Sous Windows l'antislash separe des dossiers et n'echappe rien ;
    `posix=False`, employe pour cela, laissait les guillemets DANS les arguments : un chemin avec une
    espace etait introuvable, et le verdict accusait la suite (#207)."""
    lexer = shlex.shlex(text, posix=True, punctuation_chars=False)
    lexer.whitespace_split, lexer.commenters = True, ""
    if windows:
        lexer.escape = ""
    return list(lexer)


def run_cmd(cmd, cwd, timeout):
    """`cmd` est une LISTE argv, jamais une chaine, et jamais interpretee par un shell.

    Voir la faille B8 : un titre de test lu dans le depot scanne s'executait. Le selfcheck
    verifie cette propriete en relisant le source de cette fonction -- il cherche donc
    litteralement le mot-cle interdit, raison pour laquelle il ne peut pas etre ecrit ici.
    """
    # Sur Windows, `npx` est `npx.CMD` et CreateProcess ne resout pas PATHEXT : la commande par
    # defaut echouait en `OSError: [WinError 2]` AVANT la moindre mutation. La passe mutation --
    # la seule preuve mecanique qu'une assertion porte quelque chose -- n'avait donc jamais pu
    # tourner sur la machine ou ce depot est ecrit (constate le 2026-08-10 en la lancant).
    # `shutil.which` resout l'executable sans reintroduire de shell : `shell=False` reste entier,
    # et avec lui la propriete de la faille B8 que le selfcheck verifie en relisant ce source.
    exe = shutil.which(cmd[0])
    if exe:
        cmd = [exe] + list(cmd[1:])
    try:
        p = subprocess.run(cmd, cwd=cwd, shell=False, timeout=timeout,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return p.returncode, p.stdout.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return None, "TIMEOUT after %ss" % timeout
    except OSError as exc:
        return None, "OSError: %s" % exc


def baseline(run_cwd, base_cmd, timeout):
    """Which tests pass before any mutation? Only those are meaningful mutation targets."""
    code, out = run_cmd(base_cmd, run_cwd, timeout)
    if code is None:
        return None, out
    return code, out


def grep_pattern(title):
    """Le titre devient un motif litteral. Il est passe en ARGUMENT (argv), pas dans une chaine
    de shell : les metacaracteres de regex sont donc les seuls a neutraliser ici. Cette fonction
    s'appelait `escape_grep` et etait utilisee comme un echappement de shell alors qu'elle n'en
    est pas un -- c'etait la faille B8."""
    return re.sub(r"([.^$*+?()\[\]{}|\\/])", r"\\\1", title)


# Fichiers actuellement mutes, avec leurs OCTETS d'origine : un texte decode puis reecrit perdait les
# fins de ligne CRLF et tout octet hors UTF-8 (#153). Le mutant est construit pour que
# les assertions PASSENT : le laisser sur disque est pire que de ne rien faire. Un `finally`
# ne couvre ni Ctrl-C ni SIGTERM -- d'ou le filet ci-dessous. Seul SIGKILL reste hors de
# portee, et c'est dit dans le README de l'outil plutot que tu.
_PENDING = {}
# Ce que la passe a ecrit : (mutant, ligne inversee, ligne d'origine), en octets.
_MUTANT = {}
_EDITED = set()    # modifies par l'utilisateur, ligne inversee non retrouvee : plus touches


def _undo_in_edited(current, path):
    """Le fichier modifie par l'utilisateur pendant sa mutation, sans la ligne inversee.

    None si on ne sait pas la retirer sans risque : leur version est alors laissee telle quelle.
    """
    mutant, inverted, line = _MUTANT[path]
    lines = current.split(b"\n")
    if inverted not in lines:
        return current if line in lines else None    # leur editeur portait encore l'original
    if mutant.split(b"\n").count(inverted) > 1 or lines.count(inverted) > 1:
        return None
    lines[lines.index(inverted)] = line
    return b"\n".join(lines)


def _restore_one(path):
    raw = _PENDING.get(path)
    if raw is None:
        return
    try:
        with open(path, "rb") as fh:
            current = fh.read()
        # Un debut de mutant est une ecriture interrompue ; tout autre contenu est de l'utilisateur.
        if current != raw and not _MUTANT[path][0].startswith(current):
            raw = _undo_in_edited(current, path)
            if raw is None:
                _EDITED.add(path)
                sys.stderr.write("ATTENTION : %s a ete modifie pendant sa mutation et peut garder une "
                                 "assertion INVERSEE ; votre version est laissee telle quelle\n" % path)
                return
        if current != raw:                  # sinon le mutant n'a jamais pu etre ecrit
            with open(path, "wb") as fh:
                fh.write(raw)
        # Retire APRES l'ecriture : interrompue, elle est reprise par le `atexit`.
        _PENDING.pop(path, None)
    except Exception as exc:
        sys.stderr.write("ATTENTION : %s est reste MUTE (restauration impossible : %s)\n"
                         % (path, exc))


def _restore_all(*_a):
    for path in list(_PENDING):
        _restore_one(path)


def _leave(*_a):
    # Un second Ctrl-C couperait la restauration elle-meme.
    for name in _SIGNALS:
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), signal.SIG_IGN)
    sys.exit(130)


# SIGHUP : le terminal ferme, ou la liaison ssh coupee. `nohup` l'ignore, et cela reste vrai.
_SIGNALS = ("SIGINT", "SIGTERM", "SIGBREAK", "SIGHUP")
atexit.register(_restore_all)
for _sig in _SIGNALS:
    if hasattr(signal, _sig) and not (
            _sig == "SIGHUP" and signal.getsignal(signal.SIGHUP) == signal.SIG_IGN):
        try:
            # Sortir suffit : le `finally` puis le `atexit` restaurent. Restaurer ICI, au milieu de
            # l'ecriture du mutant, laissait la fermeture du fichier reecrire le mutant par-dessus.
            signal.signal(getattr(signal, _sig), _leave)
        except (ValueError, OSError):
            pass  # pas le thread principal : le atexit suffit


def outside(path, tests_dir):
    """Vrai si `path` mene, par un lien symbolique, hors du repertoire de la suite."""
    root = os.path.realpath(tests_dir)
    try:
        return os.path.commonpath([root, os.path.realpath(path)]) != root
    except ValueError:          # deux lecteurs Windows differents
        return True


def spread(count, wanted):
    """`wanted` rangs parmi `count`, a intervalles egaux. Sans hasard : deux passes se comparent."""
    return [k * count // wanted for k in range(wanted)]


def sample(candidates, cap):
    """`cap` mutations reparties entre les fichiers, puis dans chaque fichier. Les 25 premieres
    rencontrees n'eprouvaient que les premiers fichiers d'une grande suite (#160)."""
    by_file = {}
    for cand in candidates:
        by_file.setdefault(cand["file"], []).append(cand)
    groups = list(by_file.values())
    if len(groups) > cap:
        groups = [groups[k] for k in spread(len(groups), cap)]
    quota = [0] * len(groups)
    left = cap
    while left:
        for k, group in enumerate(groups):
            if left and quota[k] < len(group):
                quota[k] += 1
                left -= 1
    return [group[k] for group, n in zip(groups, quota) for k in spread(len(group), n)]


def mutation_track(spec_files, tests_dir, run_cwd, base_cmd, max_mutations, timeout):
    code, out = baseline(run_cwd, base_cmd, timeout)
    if code is None:
        return {"status": "blocked", "blocker": "baseline run could not execute: " + out[-800:],
                "total": 0, "killed": 0, "survived": []}
    if code != 0:
        return {"status": "blocked",
                "blocker": ("baseline suite is not green (exit %s) — mutation results would be "
                            "meaningless because a test that was already red cannot prove anything. "
                            "Fix the suite first. Tail of output:\n%s" % (code, out[-800:])),
                "total": 0, "killed": 0, "survived": []}

    candidates = []
    out_of_suite = []
    not_utf8 = []
    in_skipped = 0
    for path in spec_files:
        # Muter, c'est ecrire. Un `*.spec.ts` qui est un lien vers un fichier exterieur ferait
        # reecrire ce fichier-la, que personne n'a designe.
        if outside(path, tests_dir):
            out_of_suite.append(os.path.relpath(path, tests_dir))
            continue
        try:
            with open(path, "rb") as fh:
                text = fh.read().decode("utf-8")
        except UnicodeDecodeError:
            not_utf8.append(os.path.relpath(path, tests_dir))
            continue
        lines = text.split("\n")
        code, bare = mask_js(text)
        blocks = split_tests(code, bare)
        shape = suite_shape(code, bare)
        never_run = shape["skipped"]
        bare_lines = bare.split("\n")
        for i, line in enumerate(lines, start=1):
            if not EXPECT_CALL.search(bare_lines[i - 1]):
                continue
            if any(rx.search(line) for rx, _ in HOLLOW_ASSERTIONS):
                continue  # already reported as blocking by the static track
            mutated, desc = mutate_line(line)
            if mutated is None or mutated == line:
                continue
            owner = first = None
            for title, start, end in blocks:
                if start <= i < end:
                    owner, first = title, start
                    break
            if first in never_run:
                in_skipped += 1     # Playwright sort 0 sans la lancer : une fausse survivante
                continue
            candidates.append({"file": path, "line": i, "test": owner,
                               # Le lanceur affiche le titre calcule : le notre ne filtrerait rien,
                               # et la mutation compterait comme jamais lancee. Toute la suite, donc.
                               "grep": owner if first and not shape["declared"][first]["dynamic"] else None,
                               "original": line.strip()[:200], "mutation": desc,
                               "mutated_line": mutated})

    skipped = 0
    notes = []
    if in_skipped:
        notes.append({"kind": "mutation-skipped-tests",
                      "detail": "%d assertion(s) sit in tests that never run and were not mutated"
                                % in_skipped})
    if max_mutations and len(candidates) > max_mutations:
        found, files = len(candidates), {c["file"] for c in candidates}
        skipped = found - max_mutations
        candidates = sample(candidates, max_mutations)
        untouched = sorted(os.path.relpath(p, tests_dir)
                           for p in files - {c["file"] for c in candidates})
        notes.append({"kind": "mutation-sampled",
                      "detail": "%d of %d mutable assertion(s) were NOT tested, and %d of %d file(s) "
                                "were not touched at all%s. The kill rate is that of a sample; "
                                "--max-mutations 0 removes the cap."
                                % (skipped, found, len(untouched), len(files),
                                   ": " + ", ".join(untouched) if untouched else "")})

    survived, killed, errored, not_run = [], 0, [], []
    as_found = {}
    for cand in candidates:
        path = cand["file"]
        # Une restauration manquee (fichier verrouille) a laisse un mutant sur disque : le relire
        # en ferait l'original.
        original = _PENDING.get(path)
        if original is None:
            with open(path, "rb") as fh:
                original = fh.read()
        if original != as_found.setdefault(path, original) or path in _EDITED:
            errored.append({"file": os.path.relpath(path, tests_dir), "line": cand["line"],
                            "reason": "the file was edited during the run"})
            continue
        lines = original.decode("utf-8").split("\n")
        line = lines[cand["line"] - 1]
        lines[cand["line"] - 1] = cand["mutated_line"]
        mutant = "\n".join(lines).encode("utf-8")
        _MUTANT[path] = (mutant, cand["mutated_line"].encode("utf-8"), line.encode("utf-8"))
        _PENDING[path] = original
        try:
            with open(path, "wb") as fh:
                fh.write(mutant)
            cmd = list(base_cmd)
            if cand["grep"]:
                cmd = list(base_cmd) + ["--grep", grep_pattern(cand["grep"])]
            rc, rout = run_cmd(cmd, run_cwd, timeout)
            # Sans filtre, le rouge peut venir d'un autre test. Il ne vaut que si la suite rendue a son
            # etat d'origine repasse au vert ; chercher la ligne dans la sortie ne prouve rien, le
            # rapport de Playwright y nomme aussi les tests qui passent.
            if rc and not cand["grep"]:
                _restore_one(path)
                if run_cmd(list(base_cmd), run_cwd, timeout)[0] != 0:
                    rc, rout = None, "the whole suite, run unfiltered, is red without the mutation too"
        except OSError as exc:              # lecture seule, verrou, disque plein
            rc, rout = None, "OSError: %s" % exc
        finally:
            _restore_one(path)

        rel = os.path.relpath(path, tests_dir)
        if rc is not None and NO_TESTS_FOUND.search(rout or ""):
            # The runner selected nothing -- typically because --run-cmd filters to one Playwright
            # project while the candidate list is built from every spec under --tests-dir. Playwright
            # exits 1 on "No tests found", which is indistinguishable from a red test at the exit-code
            # level: this branch used to be counted as a KILL. It proved nothing. Found 2026-08-08 by
            # re-running the same suite under a different --project and getting the identical total.
            not_run.append({"file": rel, "line": cand["line"], "test": cand["test"],
                            "assertion": cand["original"], "mutation": cand["mutation"]})
        elif rc is None:
            errored.append({"file": rel, "line": cand["line"], "reason": rout[-300:]})
        elif rc == 0:
            survived.append({"file": rel, "line": cand["line"], "test": cand["test"],
                             "assertion": cand["original"], "mutation": cand["mutation"]})
        else:
            killed += 1

    return {
        "status": "ok",
        "blocker": "",
        "total": len(candidates),
        "killed": killed,
        "survived": survived,
        "errored": errored,
        "not_run": not_run,
        "skipped_over_cap": skipped,
        "outside_suite": out_of_suite,
        "not_utf8": not_utf8,
        "not_restored": [os.path.relpath(p, tests_dir) for p in _PENDING],
        "notes": notes,
        # `killed` is now over `total - len(not_run)`. A report that divides by `total` while
        # not_run is non-empty overstates the coverage, which is exactly the bug this field exists
        # to make visible.
        "exercised": len(candidates) - len(not_run),
    }


# ------------------------------------------------------------------------------- assembly

def collect_feature_ids(testbook):
    ids = set()
    if not testbook:
        # Two values, like every other exit: `--testbook` is optional, and this early return
        # once yielded a bare `ids`, so the caller's two-way unpack crashed on any run without
        # a test book. Never caught because the tool had only ever scored QAIA-generated
        # suites, which always carry one — the first third-party suite hit it immediately.
        return ids, set()
    paths = []
    if os.path.isfile(testbook):
        paths = [testbook]
    else:
        for root, dirs, files in os.walk(testbook):
            dirs[:] = [d for d in dirs if d not in ("node_modules", ".git")]
            paths += [os.path.join(root, f) for f in files if f.endswith(".feature")]
    flagged = set()
    for p in paths:
        text = read(p)
        for m in FEATURE_TAG.finditer(text):
            ids.add(m.group(1))
        # A scenario is flagged when the marker sits on its tag line or in the comment block just
        # above it. Walk the file and attribute a pending flag to the next scenario ID seen.
        block_ids = []
        block_flagged = False
        for line in text.split(NL):
            if FEATURE_FLAGGED_SCENARIO.search(line):
                block_flagged = True
            m = FEATURE_TAG.search(line)
            if m:
                block_ids.append(m.group(1))
            # Le scoreur structurel decide de ce qui ouvre un scenario, en anglais comme en
            # francais : `startswith("Scenario")` ne fermait aucun en-tete de `Scénario:`, et un
            # seul drapeau valait alors pour tout le fichier (#154).
            if ":" in line and structural_score.parse_scenarios(line):
                # Fin de l'en-tete : le drapeau vaut pour tous les identifiants qu'il contient,
                # quel que soit leur ordre. La version precedente attribuait le drapeau au
                # PROCHAIN identifiant vu, si bien qu'un `@QAIA-X-001` place AVANT le
                # `@low-confidence` -- ce que produit un cahier dont les etiquettes debordent
                # sur deux lignes -- consommait la ligne avant que le drapeau existe (B18).
                if block_flagged:
                    flagged.update(block_ids)
                block_ids = []
                block_flagged = False
        if block_flagged:
            flagged.update(block_ids)
    return ids, flagged


class Parser(argparse.ArgumentParser):
    """Une faute d'appel tient en une ligne `BROKEN:` et rend 2, comme chez les autres scoreurs."""

    def error(self, message):
        print("BROKEN: %s (see --help)" % message, file=sys.stderr)
        sys.exit(2)


def main():
    # Une sortie redirigee prend l'encodage de la console Windows (cp1252), et le JSON est lu en UTF-8.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = Parser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tests-dir", required=True, help="directory holding the generated .spec files")
    ap.add_argument("--testbook", help="test book dir or .feature file, for traceability cross-check")
    ap.add_argument("--run-cwd", help="cwd for the Playwright run (defaults to --tests-dir)")
    ap.add_argument("--run-cmd",
                    help="commande qui lance la suite, p. ex. \"npx playwright test\". Sans elle la "
                         "piste mutation est sautee : lancer la suite jugee, c'est EXECUTER le code "
                         "de quelqu'un d'autre, et cela ne se fait que sur demande. (decoupee par "
                         "shlex, jamais passee a un shell)")
    ap.add_argument("--max-mutations", type=int, default=25, help="cap on mutations (0 = no cap)")
    ap.add_argument("--timeout", type=int, default=300, help="per-run timeout in seconds")
    ap.add_argument("--skip-mutation", action="store_true", help="static track only")
    ap.add_argument("--profile", choices=("universal", "qaia"), default="universal",
                    help="`universal` (defaut) ne note qu'une dimension que la suite montre ; "
                         "`qaia` rend les conventions de ce projet obligatoires (voir la "
                         "docstring de static_track)")
    ap.add_argument("--third-party", action="store_true",
                    help="DEPRECIE : ce que ce drapeau demandait est devenu le defaut le "
                         "2026-08-24. Sans effet, conserve pour ne pas casser les appelants.")
    ap.add_argument("--out", help="write JSON here instead of stdout")
    args = ap.parse_args()
    if args.testbook and not os.path.exists(args.testbook):
        ap.error("--testbook does not exist: %s" % args.testbook)
    if args.out and not os.path.isdir(os.path.dirname(os.path.abspath(args.out))):
        ap.error("--out: no such directory: %s" % os.path.dirname(os.path.abspath(args.out)))
    if args.max_mutations < 0:
        ap.error("--max-mutations must be 0 (no cap) or more")
    try:
        # shlex des l'entree : `run_cmd` n'accepte plus qu'une liste argv (B8).
        run_argv = split_command(args.run_cmd or "")
    except ValueError as exc:
        ap.error("--run-cmd: %s" % exc)

    tests_dir = os.path.abspath(args.tests_dir)
    if not os.path.isdir(tests_dir):
        ap.error("--tests-dir does not exist: %s" % tests_dir)
    spec_files, foreign_runner_files = find_spec_files(tests_dir)
    if foreign_runner_files:
        print("note: %d test file(s) not scored — nothing shows they are Playwright's, and every "
              "rule here is Playwright-specific:" % len(foreign_runner_files), file=sys.stderr)
        for p in foreign_runner_files[:10]:
            print("        " + os.path.relpath(p, tests_dir), file=sys.stderr)
    if not spec_files:
        ap.error("no Playwright .spec.* or .test.* file under %s" % tests_dir)

    support_files = find_support_files(tests_dir, spec_files)
    # If pages/ lives one level up (the automation/{tests,pages} layout), its files are
    # support files too -- otherwise selectors and citations there are invisible.
    parent = os.path.dirname(tests_dir.rstrip(os.sep))
    if os.path.isdir(os.path.join(parent, 'pages')):
        support_files += [p for p in find_support_files(os.path.join(parent, 'pages'), spec_files)
                          if p not in support_files]

    feature_ids, flagged_ids = collect_feature_ids(args.testbook)
    profile = args.profile
    if args.third_party:
        # Un drapeau devenu sans effet qui reste silencieux laisse croire a son lecteur qu'il
        # fait encore quelque chose. Il le dit.
        print("NOTE: --third-party est deprecie -- le budget conditionnel est desormais le "
              "defaut. Utilisez `--profile qaia` pour imposer les conventions de ce projet.",
              file=sys.stderr)
    static = static_track(spec_files, support_files, tests_dir, feature_ids, flagged_ids,
                          profile=profile)
    if foreign_runner_files:
        names = [os.path.relpath(p, tests_dir) for p in foreign_runner_files]
        static["notes"].append({
            "kind": "test-files-not-scored", "file": ".", "line": 0, "files": names,
            "detail": "%d test file(s) NOT scored, because they belong to another runner or show no "
                      "sign of Playwright: %s" % (len(names), ", ".join(names))})

    if args.skip_mutation:
        mutation = {"status": "skipped", "blocker": "--skip-mutation requested",
                    "total": 0, "killed": 0, "survived": []}
    elif not run_argv:
        mutation = {"status": "skipped",
                    "blocker": "no --run-cmd given: the judged suite was NOT executed, so its "
                               "assertions have not been shown to be load-bearing",
                    "total": 0, "killed": 0, "survived": []}
    else:
        mutation = mutation_track(spec_files, tests_dir, os.path.abspath(args.run_cwd or tests_dir),
                                  run_argv,
                                  args.max_mutations, args.timeout)

    blocking = []
    for f in static["findings"]:
        if f.get("blocking"):
            blocking.append("%s: %s (%s:%s)" % (f["kind"], f["detail"][:90], f["file"], f["line"]))
    for s in mutation.get("survived", []):
        blocking.append("mutation-survivor: %s (%s:%s) — %s" % (s["assertion"][:90], s["file"], s["line"], s["mutation"]))
    er = mutation.get("errored") or []
    if er:
        # Bloquant pour la meme raison que `not_run` : une mutation qui n'a pas pu s'executer
        # n'a rien prouve, et la compter pour rien fait lire « aucun survivant » a une campagne
        # qui n'a rien mesure du tout.
        files = sorted(set(x["file"] for x in er))
        blocking.append("mutation-errored: %d mutation(s) n'ont pas pu s'executer (%s) — elles ne "
                        "comptent ni comme tuees ni comme survivantes, et le taux les exclut"
                        % (len(er), ", ".join(files)))

    linked = mutation.get("outside_suite") or []
    if linked:
        blocking.append("mutation-outside-suite: %d spec file(s) are symbolic links leading out of the suite and were NOT "
                        "mutated: %s. Point --tests-dir at the real files."
                        % (len(linked), ", ".join(linked[:5])))
    undecodable = mutation.get("not_utf8") or []
    if undecodable:
        blocking.append("mutation-not-utf8: %d spec file(s) are not valid UTF-8 and were NOT mutated: "
                        "%s. Save them as UTF-8 to have their assertions tested."
                        % (len(undecodable), ", ".join(undecodable[:5])))
    mutant = mutation.get("not_restored") or []
    if mutant:
        blocking.append("mutation-not-restored: %d spec file(s) could not be restored and may still hold an "
                        "inverted assertion: %s. Check them against version control."
                        % (len(mutant), ", ".join(mutant)))
    nr = mutation.get("not_run") or []
    if nr:
        # Blocking, not informational: a run that reports "n/n killed" while n assertions were never
        # executed is the silent truncation this project refuses to publish. Widen --run-cmd (drop
        # the --project filter, or run one project per invocation) until this list is empty.
        files = sorted(set(x["file"] for x in nr))
        blocking.append("mutation-not-run: %d assertion(s) were never executed by --run-cmd "
                        "(the runner selected no test) in %s — the kill count excludes them"
                        % (len(nr), ", ".join(files)))

    result = {
        "tool": "automation_score.py",
        "version": 1,
        "inputs": {"tests_dir": tests_dir, "testbook": args.testbook, "run_cmd": args.run_cmd},
        "static": static,
        "mutation": mutation,
        "blocking": {"failed": bool(blocking), "reasons": blocking},
        "llm_rubric": None,
        "note": ("static score and the LLM rubric score are never summed — see eval/RUBRIC.md, "
                 "case US 676266. A blocking failure stands regardless of either score."),
    }

    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print("written: %s" % args.out)
    else:
        print(text)
    # Sans note, il n'y a pas de vert a rendre : meme regle que `structural_score.py`.
    return 1 if blocking or static["score"] is None else 0


if __name__ == "__main__":
    sys.exit(main())

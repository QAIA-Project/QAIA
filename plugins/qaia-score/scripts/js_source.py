#!/usr/bin/env python3
"""Lire un fichier de tests JavaScript ou TypeScript : ce qui est du code, et ou sont les tests.

Partage par `automation_score.py` et `spec_suite_drift.py`, qui decoupaient chacun la suite a leur
facon et perdaient les memes tests (#158). `judge` pre-approuve le second comme lecture seule : ce
module ne lance donc rien, n'ecrit rien et n'ouvre pas le reseau, et
`selfcheck_judge_read_only.py` le verifie. Il ne se lance pas seul.

Lecture par motifs, pas par un vrai analyseur : une forme inhabituelle peut echapper. Elle est alors
rendue comme `non lue`, jamais tue.
"""
import re


# A `//` line comment is prose, not code. Stripping it before pattern matching was added
# 2026-08-08 after the assertion rules fired on `// Was: expect(true).toBe(true)` in a fixture
# whose whole purpose is to document the defect it fixed. Any suite that explains its own
# corrections was being penalised for the explanation. Block comments and `//` inside a string
# literal are deliberately not handled: the cheap version is right far more often than not, and a
# clever one that mis-parses a URL would be worse than none.
COMMENT_TAIL = re.compile(r"(?<!:)//.*$")


def code_of(line):
    return COMMENT_TAIL.sub("", line)


# --- lecture lexicale : ce qui est du code, et ce qui n'en est pas -----------------------------
#
# `code_of` ne retire que les `//`. Une assertion mise en commentaire de bloc, ou citee dans une
# chaine, etait donc creditee comme une vraie : 100/100 pour un test qui ne verifie rien (audit
# du 2026-12-30). Le bloc ci-dessous parcourt le fichier une fois et rend deux textes de MEME
# longueur que l'original, pour que numeros de ligne et positions restent justes.
REGEX_BEFORE = set("(,=:[!&|?{};+-*%~^<>")
REGEX_AFTER_WORD = re.compile(r"\b(?:return|typeof|case|in|of|do|else|void|await|yield)$")


def mask_js(text):
    """(code, bare) : commentaires blanchis ; commentaires ET contenu des litteraux blanchis."""
    code, bare = list(text), list(text)
    n, i = len(text), 0
    stack = []          # profondeur d'accolades de chaque `${` ouvert
    last = ""           # dernier caractere significatif, pour distinguer regex et division

    def blank(buf, a, b):
        for k in range(a, min(b, n)):
            if buf[k] not in "\r\n":
                buf[k] = " "

    def template(k):
        """Avance dans un gabarit ; rend (position, True si on entre dans un `${`)."""
        while k < n:
            if text[k] == "\\":
                k += 2
            elif text[k] == "`":
                return k + 1, False
            elif text.startswith("${", k):
                return k + 2, True
            else:
                k += 1
        return None, False

    while i < n:
        c = text[i]
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            blank(code, i, j)
            blank(bare, i, j)
            i = j
            continue
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank(code, i, j)
            blank(bare, i, j)
            i = j
            continue
        if c in "'\"":
            j = i + 1
            while j < n and text[j] not in (c, "\n"):
                j += 2 if text[j] == "\\" else 1
            blank(bare, i + 1, j)
            i, last = j + 1, c
            continue
        if c == "`" or (c == "}" and stack and stack[-1] == 0):
            if c == "}":
                stack.pop()
            j, opened = template(i + 1)
            if j is None:       # gabarit jamais ferme : lecture perdue, on revient au plus simple
                plain = "\n".join(code_of(ln) for ln in text.split("\n"))
                return plain, plain
            blank(bare, i + 1, j - (2 if opened else 1))
            if opened:
                stack.append(0)
            i, last = j, "{" if opened else "`"
            continue
        if c == "/" and (not last or last in REGEX_BEFORE
                         or REGEX_AFTER_WORD.search(text[max(0, i - 12):i].rstrip())):
            j, in_class = i + 1, False
            while j < n and text[j] != "\n" and (in_class or text[j] != "/"):
                if text[j] == "\\":
                    j += 1
                elif text[j] == "[":
                    in_class = True
                elif text[j] == "]":
                    in_class = False
                j += 1
            if j < n and text[j] == "/":
                blank(bare, i + 1, j)
                i, last = j + 1, "/"
                continue
        if stack and c in "{}":
            stack[-1] += 1 if c == "{" else -1
        if not c.isspace():
            last = c
        i += 1
    return "".join(code), "".join(bare)


def closing(bare, start):
    """Position juste apres la fermante de l'ouvrante situee en `start`, ou None."""
    pairs = {"(": ")", "{": "}", "[": "]"}
    depth, o, c = 0, bare[start], pairs[bare[start]]
    for k in range(start, len(bare)):
        if bare[k] == o:
            depth += 1
        elif bare[k] == c:
            depth -= 1
            if depth == 0:
                return k + 1
    return None


def unescape_js(title):
    """`test('a manager\\'s report', ...)` carries the source escape into the captured title. The
    runner sees `a manager's report`, so grepping the escaped form matches nothing -- and Playwright
    exits 1 on "No tests found", which the mutation track used to score as a kill. Eight assertions
    across the two showcase suites were silently never run this way (2026-08-08)."""
    return title.replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")


TEST_CALL = re.compile(r"(?<![\w$.])test((?:\s*\.\s*\w+)*)\s*\(")
TEST_MODIFIERS = ("only", "skip", "fixme", "fail", "slow")
STRING_LITERAL = re.compile(r"(['\"`])((?:\\.|(?!\1).)*)\1")


def argument_end(bare, start):
    """Position de la virgule ou de la fermante qui termine l'argument commence en `start`."""
    k = start
    while k < len(bare) and bare[k] not in ",)]}":
        k = (closing(bare, k) or len(bare)) if bare[k] in "([{" else k + 1
    return k


# Une fonction en second argument ou plus loin : `test.skip(nom, async () => {})` declare un test,
# `test.skip(condition, 'raison')` en saute un.
# Les appels `test.xxx(` qui ne declarent pas de test, chez Playwright, Jest et Vitest.
NOT_TESTS = ("describe", "step", "use", "extend", "info", "expect", "setTimeout", "configure",
             "beforeEach", "beforeAll", "afterEach", "afterAll", "skip", "fixme", "slow", "fail")
# Ce qui suit la fermante d'une methode `test(a, b) {` ou `test(a: string): void {`, jamais d'un appel.
METHOD_BODY = re.compile(r"[^\S\n]*(?::[^\S\n]*[\w<>\[\]. |]+)?\{")
LATER_CALLBACK = re.compile(r",\s*(?:async\b|function\b|\w+\s*=>|\([^()]*\)\s*=>)")


def read_tests(code, bare, call=TEST_CALL, modifiers=TEST_MODIFIERS):
    """(tests, non lus) : chaque declaration `test(...)`, ou qu'elle soit sur sa ligne.

    Jamais `test.describe(...)`, un groupe, ni `test.skip(condition, 'raison')`, un saut. Le titre
    est lu dans le texte entier : un formateur le met a la ligne des que l'appel porte des options
    (#159). Un titre calcule -- `for (const c of cases) test(c.name, ...)`, la facon documentee de
    parametrer -- est rendu comme tel (#158) : `dynamic` dit que le lanceur affichera autre chose.
    `non lus` : les lignes ou `test(` est appele sans qu'on y reconnaisse un test.
    """
    tests, unread, seen = [], [], set()
    for m in call.finditer(bare):
        members = re.findall(r"\w+", m.group(1))
        modifier = members[0] if members else None
        line = bare.count("\n", 0, m.start()) + 1
        opening = m.end() - 1
        if re.search(r"\bfunction\s*$", bare[:m.start()][-20:]):
            continue
        if members and (modifier not in modifiers or members[1:] not in ([], ["only"])):
            # Un modificateur inconnu suivi d'un titre est sans doute un test d'un autre lanceur.
            if modifier not in NOT_TESTS and re.match(r"\s*['\"`]", bare[m.end():]):
                unread.append(line)
            continue
        first = re.compile(r"\s*").match(bare, m.end()).end()
        end = argument_end(bare, first)
        literal = STRING_LITERAL.match(code, first)
        whole = literal and not bare[literal.end():end].strip()
        if whole:
            title = unescape_js(literal.group(2))
            dynamic = literal.group(1) == "`" and "${" in title
        else:
            after = closing(bare, opening) or len(bare)
            rest = bare[end:after]
            if not literal and not members and METHOD_BODY.match(bare, after):
                continue
            if not literal and modifier not in (None, "only") and not LATER_CALLBACK.search(rest):
                continue
            source = " ".join(code[first:end].split())
            if not source or not literal and (rest[:1] != "," or re.match(
                    r"\{|\.\.\.|async\b|function\b|[^'\"`]*=>", source)):
                unread.append(line)
                continue
            title, dynamic = "<variable title: %s>" % source, True
        if line in seen:            # tout le reste de l'outil designe un test par sa ligne
            unread.append(line)
            continue
        seen.add(line)
        tests.append({"title": title, "line": line, "opening": opening, "title_end": end,
                      "modifier": modifier, "dynamic": dynamic,
                      # Le texte ou chercher une reference : `TC1.title` nomme une variable, pas une
                      # exigence, donc seuls les litteraux d'un titre calcule comptent.
                      "label": title if not dynamic else " ".join(
                          re.sub(r"\$\{[^}]*\}", " ", s.group(2))
                          for s in STRING_LITERAL.finditer(code[first:end]))})
    return tests, unread

#!/usr/bin/env python3
"""Compare a specification against the test suite that claims to cover it. Pure text.

## Pourquoi ce fichier existe

Le 2026-08-09, en marchant les phases du SDLC sur `realworld-apps/realworld`, un constat est
apparu qu'aucune des deux sources ne montre seule :

- `specs/api/openapi.yml` promet un **409 Conflict** sur `POST /users` et `POST /articles` ;
- `specs/e2e/error-handling.spec.ts:50` mocke ce cas exact -- `email: ['is already taken']` --
  en **400** ;
- et **aucun** des 150 comportements de la suite n'exerce le 409.

Pour un projet dont le but est que N implementations respectent un contrat, les deux ne peuvent
pas avoir raison. Chaque moitie est pourtant coherente vue de l'interieur : c'est exactement la
classe de defaut qu'un scan de la couche automatisation ne peut pas produire.

`contract-probe` compare une **application** a sa documentation. Il manquait l'autre moitie :
comparer la **suite** a la documentation. C'est du texte contre du texte -- ni application qui
tourne, ni credential, ni reseau -- donc c'est executable a chaque commit.

C'est la **boucle B** de `eval/sdlc-realworld-2026-08-09/REPORT.md`, et la raison de la batir
avant les trois autres : elle est la seule dont le retour soit mecanique. Les boucles qui passent
par un jugement humain sont toutes a l'arret depuis qu'elles existent.

## Ce qui est verifie

- **R1 `undeclared-status`** -- la suite simule ou attend un code que la specification **ne
  declare pas** pour ce chemin. La suite teste une promesse qui n'existe pas, ou la
  specification a oublie un cas reel.
- **R2 `unexercised-status`** -- la specification declare un code d'erreur qu'**aucun** test ne
  mentionne nulle part. Une promesse non eprouvee.
- **R3 `path-not-in-spec`** -- la suite appelle un chemin d'API absent de la specification.

## Ce qui n'est PAS verifie, et pourquoi

La correspondance chemin -> code est une **heuristique de proximite** : dans un bloc de test, les
codes sont apparies au chemin cite dans ce meme bloc, et **uniquement quand le bloc n'en cite
qu'un seul**. Un bloc citant deux chemins est laisse de cote plutot que devine -- 490 constats
faux ont ete produits en deux jours par des regles qui preferaient repondre a se taire.

**Ce que la specification dit autrement qu'en toutes lettres** (#161, #162, #163) :

- `4XX` couvre tout code de sa centaine. `default` couvre tous les autres, mais ce lien est moins
  precis -- la specification ne nomme pas le code -- et chaque appariement de ce genre est rendu
  dans `notes`.
- Le chemin de base de chaque `servers`, ou `basePath` en Swagger 2, est retire des chemins de la
  suite. Un prefixe que rien ne declare reste signale.
- Un `$ref` est suivi dans la specification et dans les fichiers de **son dossier**, jamais
  ailleurs : ni telechargement, ni fichier hors du dossier. Un chemin dont une reference n'a pas
  pu etre lue est rendu dans `excludedPaths` et sort de la comparaison : ne pas l'avoir lu ne
  prouve pas qu'il est absent.

Les codes 2xx ne declenchent jamais R2 : un test nominal exerce le chemin heureux sans jamais
ecrire `200`. Les codes 5xx ne declenchent jamais R1 : une suite qui simule un 500 injecte une
panne pour verifier la degradation du client, elle n'affirme rien sur le contrat.

**Limite connue, non corrigee, et dite plutot que tue : la specification est agregee PAR CHEMIN,
toutes methodes confondues.** `/articles` se voit donc crediter l'union des codes de `GET` et de
`POST`. Aucun constat emis n'est donc conscient de la methode, et un code legitime pour l'une
peut masquer son absence pour l'autre. La corriger demanderait de connaitre la methode du cote
**suite**, ce que l'heuristique de proximite ne sait pas faire de facon fiable ; une correction a
moitie serait pire qu'une limite ecrite. Trouve par une revue adversariale le 2026-08-09.

Run:
  python eval/tools/spec_suite_drift.py --spec openapi.yml --tests-dir specs/e2e

Exit 0 aucun ecart, 1 ecart trouve, 2 entree illisible, 3 comparaison impossible (UNCOMPARABLE).
"""
import argparse
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True     # `judge` annonce une lecture seule : pas de `__pycache__` ici
# Le dossier de ce fichier, que `python -I` retire du chemin d'import.
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from js_source import TEST_MODIFIERS, mask_js, read_tests  # noqa: E402  (livre a cote)

NL = chr(10)
METHODS = ("get", "post", "put", "delete", "patch", "head", "options")

# Un chemin d'API cite dans le code de test : '/users', "/api/articles/{slug}", `/articles/${x}`
SUITE_PATH = re.compile(r"""['"`](/(?:api/)?[a-zA-Z][a-zA-Z0-9_\-/]*(?:\$\{[^}]*\}|\{[^}]*\}|\*)?[a-zA-Z0-9_\-/*]*)['"`]""")
# `page.goto('/settings')` designe une page, pas un point d'entree d'API. Sans cette distinction
# l'outil reprochait a la suite d'appeler `/editor` et `/settings` -- six constats faux -- et,
# plus grave, **etouffait son constat le plus fort** : le bloc qui mocke `/users` en 400 fait
# aussi `page.goto('/register')`, donc il citait deux chemins et l'appariement prudent le
# laissait de cote. Retirer les routes de navigation rend le bloc univoque et la contradiction
# 400-contre-422 apparait.
NAVIGATION = re.compile(r"""\.\s*(?:goto|waitForURL|toHaveURL)\s*\(\s*(?:new\s+RegExp\s*\(\s*)?['"`/]""")
# Un code HTTP ecrit comme une valeur, jamais comme un fragment de nombre plus long.
# Un code HTTP ecrit comme une valeur, jamais comme un fragment de nombre plus long.
# La derniere alternative -- une virgule suivie d'un nombre de 100 a 599 -- est volontairement
# large : elle attrape `mockApiError(page, '/users', 409, ...)`, le cas qui a fait naitre cet
# outil, et on ne peut pas deviner le nom du helper qu'un depot inconnu s'est ecrit. Le prix
# est un faux positif sur les APIs numeriques, ferme par NUMERIC_API juste en dessous.
SUITE_STATUS = re.compile(r"(?:(?<![\w.])status\s*[:=]\s*|(?<![\w])(?:toBe|toEqual|toHaveProperty)\s*\(\s*|,\s*)([1-5]\d{2})(?![\w.])")
# Appels dont un argument numerique de 100 a 599 n'est pas un code HTTP : delais, decoupages,
# arrondis, coordonnees. Cherche dans ce qui precede immediatement le nombre, sur la meme ligne.
# Sans ca, `waitForTimeout(page, 500)` faisait lire a l'outil une 500 exercee par la suite --
# et donc taire un vrai « la specification promet une 500 que personne ne teste ».
NUMERIC_API = re.compile(
    r"\b(?:waitForTimeout|setTimeout|setInterval|slice|substring|substr|splice|padStart|padEnd|"
    r"toFixed|repeat|scrollTo|scrollBy|resize|setViewportSize|mouse\s*\.\s*\w+|move|click|"
    r"fill\s*Rect|drawImage|timeout|delay|width|height|top|left)\b[^;]{0,60}$")


def is_http_status(line, match_start):
    """Le nombre qui commence a `match_start` est-il un code HTTP, ou un nombre ordinaire ?"""
    return not NUMERIC_API.search(line[:match_start])


# Ce lecteur accepte aussi Jest et Vitest, ou un test s'ecrit `it(` et porte d'autres modificateurs.
TEST_CALL = re.compile(r"(?<![\w$.])(?:test|it)((?:\s*\.\s*\w+)*)\s*\(")
MODIFIERS = TEST_MODIFIERS + ("concurrent", "sequential", "failing", "fails", "todo")
GROUP_CALL = re.compile(r"(?<![\w$.])test\s*\.\s*describe(?:\s*\.\s*(?!configure\b)\w+)*\s*\(\s*")
SPEC_GLOB = re.compile(r"\.(spec|test|e2e)\.(js|ts|mjs|cjs)$")


def norm(p):
    """`/api/articles/{slug}` et `/articles/${slug}` designent le meme chemin specifie."""
    p = p.split("?")[0]
    p = re.sub(r"^/api", "", p)
    p = re.sub(r"\$\{[^}]*\}|\{[^}]*\}|:[a-zA-Z_]\w*", "{}", p)
    # Un joker est un SEGMENT, pas son absence : `/profiles/*` instancie `/profiles/{username}`.
    # Le raboter donnait `/profiles`, qui ne correspond a aucun gabarit -- un constat faux.
    p = re.sub(r"(?<=/)\*+(?=/|$)", "{}", p)
    p = re.sub(r"\*+", "", p)
    p = re.sub(r"/+", "/", p).rstrip("/")
    return p or "/"


def resolve(path, declared):
    """Ramene un chemin concret au gabarit qu'il instancie.

    Un test ecrit `/articles/some-article` la ou la specification declare `/articles/{slug}`.
    Sans cette resolution l'outil signalait quatre chemins « absents de la specification » qui y
    sont, et comparait leurs codes a rien. On n'apparie que si le nombre de segments concorde et
    si chaque segment litteral du gabarit est identique -- un `{}` absorbe n'importe quoi.
    """
    if path in declared:
        return path
    parts = path.strip("/").split("/")
    for template in declared:
        tparts = template.strip("/").split("/")
        if len(tparts) != len(parts):
            continue
        if all(t == "{}" or t == p for t, p in zip(tparts, parts)):
            return template
    return None


UNREADABLE = []


def read(path):
    """Rend "" si le fichier est illisible -- mais le CONSIGNE. Sans cette liste, un fichier
    qu'on n'a pas pu ouvrir se lisait exactement comme un fichier sans defaut, et l'outil
    sortait « aucun ecart » avec un code 0. Trouve par la revue « developpeur »."""
    try:
        return io.open(path, encoding="utf-8", errors="replace").read()
    except (IOError, OSError) as exc:
        UNREADABLE.append((path, str(exc)))
        return ""


class Unresolved(Exception):
    """Une reference qui n'a pas pu etre lue. Le message est la raison montree a l'utilisateur."""


def parse(path):
    import yaml
    # Pas `read` : une specification qu'on ne peut pas ouvrir doit echouer ici, avec sa raison.
    with io.open(path, encoding="utf-8", errors="replace") as handle:
        text = handle.read()
    return json.loads(text) if path.endswith(".json") else yaml.safe_load(text)


def unescape(text):
    """Decode les `%7B` d'une reference. `urllib` le ferait, mais c'est un module reseau, que
    `selfcheck_judge_read_only.py` refuse a cet outil."""
    return re.sub(rb"%([0-9a-fA-F]{2})", lambda m: bytes([int(m.group(1), 16)]),
                  text.encode("utf-8")).decode("utf-8", "replace")


class Refs:
    """Suit les `$ref` sans jamais lire hors du dossier de la specification."""

    def __init__(self, spec_path, doc):
        self.root = os.path.realpath(os.path.dirname(os.path.abspath(spec_path)))
        self.main = os.path.join(self.root, os.path.basename(spec_path))
        self.docs = {self.main: doc}

    def target(self, ref, base):
        """`(fichier, pointeur)` designe par `ref`, ecrit dans le fichier `base`."""
        if not isinstance(ref, str):
            raise Unresolved("reference illisible")
        name, _, pointer = ref.partition("#")
        if re.match(r"[a-zA-Z][a-zA-Z0-9+.\-]*:|//", name):
            raise Unresolved("reference distante, jamais telechargee : %s" % ref)
        if not name:
            return base, unescape(pointer)
        # `realpath` d'abord : un `..` ou un lien symbolique se juge sur le fichier qu'il atteint.
        path = os.path.realpath(os.path.join(os.path.dirname(base), unescape(name).replace("\0", "")))
        if not path.startswith(self.root.rstrip(os.sep) + os.sep):
            raise Unresolved("reference hors du dossier de la specification, non lue : %s" % ref)
        if path not in self.docs:
            if not os.path.isfile(path):
                raise Unresolved("reference introuvable : %s" % ref)
            try:
                self.docs[path] = parse(path)
            except Exception:
                raise Unresolved("reference vers un fichier illisible : %s" % ref)
        return path, unescape(pointer)

    def follow(self, node, base):
        """`(objet, fichier)` : `node`, ou ce que son `$ref` designe, complete par ses voisins."""
        seen, siblings = set(), {}
        while isinstance(node, dict) and "$ref" in node:
            ref = node["$ref"]
            siblings = {**node, **siblings}
            place = self.target(ref, base)
            if place in seen:
                raise Unresolved("reference circulaire : %s" % ref)
            seen.add(place)
            base, pointer = place
            node = self.docs[base]
            for key in [k for k in pointer.split("/") if k]:
                key = key.replace("~1", "/").replace("~0", "~")
                if not isinstance(node, dict) or key not in node:
                    raise Unresolved("reference introuvable : %s" % ref)
                node = node[key]
        if siblings and isinstance(node, dict):
            node = {**node, **{k: v for k, v in siblings.items() if k != "$ref"}}
        return node, base


def base_of(url):
    """Le chemin de base que porte une URL de serveur ou un `basePath`, normalise comme le reste.

    Une seule barre en tete : avec deux, `norm` ne reconnaissait plus `/api`, qu'il retire pourtant
    des chemins de la suite, et `/api/v1` n'etait jamais retire. `./v1` et `../v1` sont relatifs a
    un endroit que la specification ne dit pas : seul `/v1` en est retenu.
    """
    path = re.sub(r"^(?:[^/]*:)?//[^/]*", "", url).split("?")[0]
    return norm("/" + os.path.normpath("/" + path.lstrip("/")).replace(os.sep, "/").lstrip("/"))


def server_bases(holder):
    """Chemins de base declares par le `servers` de `holder`.

    Une valeur de variable est un scalaire court, remplace une seule fois : la specification peut
    venir d'une contribution, et des alias YAML imbriques ou des variables qui se citent l'une
    l'autre faisaient tomber l'outil faute de memoire, avec le code 1 d'un ecart trouve.
    """
    out = set()
    servers = holder.get("servers")
    for server in servers if isinstance(servers, list) else []:
        url = server.get("url") if isinstance(server, dict) else None
        if not isinstance(url, str) or len(url) > 2000:
            continue
        variables = server.get("variables")
        choices = [{}]
        for name, var in (variables if isinstance(variables, dict) else {}).items():
            if isinstance(var, dict) and "{%s}" % str(name)[:200] in url:
                enum = var.get("enum") if isinstance(var.get("enum"), list) else []
                known = [str(v) for v in [var.get("default")] + enum if isinstance(v, (str, int, float))]
                known = [v for v in known if len(v) <= 200] or ["{%s}" % name]
                # Borne : le produit des enumerations est ecrit par la specification, pas par nous.
                known = known[:max(1, 1000 // len(choices))]
                choices = [dict(c, **{str(name): v}) for c in choices for v in known]
        for chosen in choices:
            out.add(base_of(re.sub(r"\{([^{}]*)\}", lambda m: chosen.get(m.group(1), m.group(0)), url)))
    return out - {"/"}


def load_spec(path):
    """Rend {"declared": {chemin: codes}, "excluded": {chemin: raison}, "bases": prefixes}."""
    try:
        import yaml  # noqa: F401
    except ImportError:
        print("BROKEN: PyYAML absent -- pip install pyyaml", file=sys.stderr)
        return None
    try:
        d = parse(path)
    except Exception as e:
        print("BROKEN: specification illisible (%s)" % e, file=sys.stderr)
        return None
    if not isinstance(d, dict) or "paths" not in d:
        print("BROKEN: pas de bloc `paths` -- est-ce bien une specification OpenAPI ?", file=sys.stderr)
        return None
    refs = Refs(path, d)
    try:
        paths, paths_file = refs.follow(d["paths"] or {}, refs.main)
    except Unresolved as e:
        print("BROKEN: bloc `paths` illisible (%s)" % e, file=sys.stderr)
        return None
    if not isinstance(paths, dict):
        print("BROKEN: le bloc `paths` n'est pas une table de chemins", file=sys.stderr)
        return None

    declared, excluded, bases = {}, {}, server_bases(d)
    if isinstance(d.get("basePath"), str):
        bases |= {base_of(d["basePath"])} - {"/"}
    for raw_path, item in paths.items():
        if not str(raw_path).startswith("/"):
            continue                      # extension `x-...`, pas un chemin
        key = norm(raw_path)
        try:
            item, item_file = refs.follow(item, paths_file)
            codes = set()
            for method, op in (item if isinstance(item, dict) else {}).items():
                if method not in METHODS:
                    continue
                op, op_file = refs.follow(op, item_file)
                if not isinstance(op, dict):
                    continue
                responses, _ = refs.follow(op.get("responses"), op_file)
                if isinstance(responses, dict):
                    codes |= {str(c).upper() for c in responses if not str(c).startswith("x-")}
                bases |= server_bases(op)
            if not codes:
                raise Unresolved("aucune reponse declaree pour ce chemin")
            bases |= server_bases(item)
            declared.setdefault(key, set()).update(codes)
        except Unresolved as e:
            excluded[key] = str(e)
    for key in excluded:
        declared.pop(key, None)           # lu a moitie : ses codes connus ne font pas la liste
    return {"declared": declared, "excluded": excluded, "bases": bases}


def locate(path, spec):
    """Le gabarit de la specification que designe un chemin de la suite, exclus compris.

    Le prefixe declare est essaye d'abord : avec un serveur en `/v1`, `/v1/items` est `/items`,
    et non `/{tenant}/items`. Une suite qui l'omet, parce que son `baseURL` le porte deja, est
    essayee telle quelle ensuite. Les prefixes de tous les serveurs valent pour tous les chemins,
    meme quand la specification les declare sur un seul : se taire a tort coute moins que l'inverse.
    """
    known = dict(spec["excluded"], **spec["declared"])
    for base in sorted(spec["bases"], key=len, reverse=True):
        if path == base and "/" in known:
            return "/"
        if path.startswith(base + "/"):
            template = resolve(path[len(base):], known)
            if template is not None:
                return template
    return resolve(path, known)


def coverage(status, codes):
    """Comment `codes` declare `status` : "exact", "range", "default", ou None."""
    if status in codes:
        return "exact"
    if status[0] + "XX" in codes:
        return "range"
    return "default" if "DEFAULT" in codes else None


def collect_blocks(text):
    """([(titre, debut, fin)], lignes non lues) -- 1-indexe, fin exclue.

    Les tests sont ceux que lit `automation_score.py` : le decoupage ligne par ligne d'avant perdait
    un test ecrit dans une boucle ou au titre mis a la ligne, et rendait ses codes au test precedent
    (#158). Un groupe ouvre aussi un bloc, pour que ses hooks n'aillent pas au test d'avant.
    """
    code, bare = mask_js(text)
    tests, unread = read_tests(code, bare, TEST_CALL, MODIFIERS)
    starts = {bare.count(NL, 0, m.start()) + 1: "<group>" for m in GROUP_CALL.finditer(bare)}
    starts.update((t["line"], t["title"]) for t in tests)
    lines = sorted(starts)
    ends = lines[1:] + [text.count(NL) + 2]
    return [(starts[ln], ln, end) for ln, end in zip(lines, ends)], unread


def scan_suite(tests_dir):
    """Retourne (paires, chemins_vus, codes_vus, fichiers_lus, fichiers_ignores, appels_non_lus).

    Une paire est (chemin, code, fichier, ligne, titre).

    `appels_non_lus` : les `test(` ou aucun test n'est reconnu, "fichier:ligne".

    Les deux comptes de fichiers ont ete ajoutes le 2026-08-24 : sans eux, l'outil ne savait pas
    dire s'il n'avait rien trouve ou rien lu, et rendait des constats affirmatifs sur un
    repertoire VIDE (cf. la garde dans `compare_or_refuse`).
    """
    pairs, seen_paths, all_status = [], set(), set()
    files_read, files_skipped, unread = 0, 0, []
    del UNREADABLE[:]
    for root, dirs, files in os.walk(tests_dir, onerror=lambda e: UNREADABLE.append((e.filename, str(e)))):
        dirs[:] = [d for d in dirs if d not in ("node_modules", ".git")]
        for f in sorted(files):
            if not SPEC_GLOB.search(f):
                # Un fichier de test que ce lecteur ne sait pas lire (Go, Python, Ruby, Java,
                # ou un JS qui ne suit pas la convention `.spec.`/`.test.`) n'est pas rien : il
                # est COMPTE, pour que l'absence de resultat puisse se distinguer de l'absence
                # de lecture.
                if f.endswith((".go", ".py", ".rb", ".java", ".kt", ".php", ".cs",
                               ".js", ".ts", ".mjs", ".cjs")):
                    files_skipped += 1
                continue
            path = os.path.join(root, f)
            failed = len(UNREADABLE)
            text = read(path)
            if len(UNREADABLE) > failed:
                continue                  # pas ouvert : annonce par `main`, jamais compte comme lu
            files_read += 1
            lines = text.split(NL)
            rel = os.path.relpath(path, tests_dir)
            blocks, missed = collect_blocks(text)
            unread += ["%s:%d" % (rel, ln) for ln in missed]
            for title, start, end in blocks:
                body = lines[start - 1:end - 1]
                here_paths, here_status = set(), []
                for offset, line in enumerate(body):
                    code_only = line.split("//")[0]
                    if NAVIGATION.search(code_only):
                        continue          # route de page, pas point d'entree d'API
                    for m in SUITE_PATH.finditer(code_only):
                        p = norm(m.group(1))
                        if p != "/" and not p.startswith("/http"):
                            here_paths.add(p)
                    for m in SUITE_STATUS.finditer(code_only):
                        if not is_http_status(code_only, m.start()):
                            continue  # nombre ordinaire, pas un code HTTP (B31)
                        here_status.append((m.group(1), start + offset))
                seen_paths |= here_paths
                all_status |= {s for s, _ in here_status}
                # Apparier UNIQUEMENT quand le bloc ne cite qu'un chemin : deviner ferait plus
                # de bruit que de constats, et c'est la lecon des 490 faux positifs.
                if len(here_paths) == 1:
                    only = next(iter(here_paths))
                    for status, ln in here_status:
                        pairs.append((only, status, rel, ln, title))
    return pairs, seen_paths, all_status, files_read, files_skipped, unread


def compare(spec, pairs, seen_paths, all_status):
    """Rend (constats, notes). Une note n'est pas un ecart et ne change pas le code de sortie."""
    findings, notes = [], []
    declared, excluded = spec["declared"], spec["excluded"]

    for path, status, rel, ln, title in pairs:
        template = locate(path, spec)
        # Un 5xx simule est une INJECTION DE PANNE, pas une affirmation sur le contrat. La suite
        # ne pretend pas que l'API promet un 500 : elle force une defaillance serveur arbitraire
        # pour verifier que le client se degrade proprement. Aucune specification n'est tenue de
        # declarer un 500, donc les deux branches de la regle R1 (« la suite teste une promesse
        # inexistante, ou la spec a oublie un cas ») sont fausses ici.
        # Quatre des huit constats publies sur RealWorld etaient de cette forme -- meme faute que
        # les 279 selecteurs et les 408 conventions : **la regle est-elle seulement applicable ?**
        # Le pendant existait deja pour les 2xx dans R2 ; il manquait ici.
        if status.startswith("5"):
            continue
        if template is None or template in excluded:
            continue
        how = coverage(status, declared[template])
        if how == "default":
            notes.append({
                "rule": "covered-by-default", "path": template, "status": status,
                "file": rel, "line": ln, "test": title[:110],
                "detail": "%s sur %s n'est couvert que par la reponse `default` : lien moins "
                          "precis, la specification ne nomme pas ce code" % (status, template),
            })
        elif how is None:
            shown = path if path == template else "%s (%s)" % (path, template)
            findings.append({
                "rule": "undeclared-status", "path": template, "status": status,
                "file": rel, "line": ln, "test": title[:110],
                "detail": "la suite utilise %s sur %s ; la specification y declare %s"
                          % (status, shown, ", ".join(sorted(declared[template]))),
            })

    # Groupe par CODE et non par chemin : « 422 promis sur 11 chemins, jamais mentionne » est un
    # seul fait. Le rapporter onze fois donnait onze lignes disant la meme chose, ce qui noie le
    # 409 -- le constat pour lequel cet outil existe.
    missing = {}
    for path, codes in sorted(declared.items()):
        for status in sorted(codes):
            if not re.match(r"[1345](?:\d\d|XX)$", status):
                continue
            # Une plage est eprouvee des qu'un code de sa centaine est mentionne.
            if any(s == status or s[0] + "XX" == status for s in all_status):
                continue
            missing.setdefault(status, []).append(path)
    for status, paths in sorted(missing.items()):
        findings.append({
            "rule": "unexercised-status", "path": ", ".join(paths), "status": status,
            "file": "<suite>", "line": 0, "test": "",
            "detail": "la specification promet %s sur %d chemin(s) -- %s -- ; aucun test ne "
                      "mentionne ce code" % (status, len(paths), ", ".join(paths)),
        })

    for path in sorted(seen_paths):
        if locate(path, spec) is None and any(path == p for p, _, _, _, _ in pairs):
            findings.append({
                "rule": "path-not-in-spec", "path": path, "status": "",
                "file": "<suite>", "line": 0, "test": "",
                "detail": "la suite appelle %s ; la specification ne le declare pas" % path,
            })

    return dedupe(findings), dedupe(notes)


def dedupe(items):
    """Un meme triplet (regle, chemin, code) est rapporte une fois."""
    out, keys = [], set()
    for f in items:
        k = (f["rule"], f["path"], f["status"])
        if k in keys:
            continue
        keys.add(k)
        out.append(f)
    return out


class Parser(argparse.ArgumentParser):
    """`argparse` repond par un bloc `usage:` ; les scoreurs repondent par une ligne `BROKEN:`."""

    def error(self, message):
        self.exit(2, "BROKEN: %s\n" % message)


def main():
    ap = Parser(description=__doc__.split(NL)[0],
                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", required=True, help="OpenAPI/Swagger, .yml ou .json")
    ap.add_argument("--tests-dir", required=True, help="repertoire de la suite de tests")
    args = ap.parse_args()

    if not os.path.isfile(args.spec):
        print("BROKEN: specification introuvable : %s" % args.spec, file=sys.stderr)
        return 2
    if not os.path.isdir(args.tests_dir):
        print("BROKEN: repertoire de tests introuvable : %s" % args.tests_dir, file=sys.stderr)
        return 2

    spec = load_spec(args.spec)
    if spec is None:
        return 2
    pairs, seen_paths, all_status, files_read, files_skipped, unread = scan_suite(args.tests_dir)

    # --- refus de rendre un verdict sur un parse vide -----------------------------------------
    #
    # Trouve le 2026-08-24 en pointant cet outil sur du logiciel tiers : un repertoire ne
    # contenant AUCUN fichier de test rendait trois `unexercised-status` affirmatifs. La regle
    # R2 dit « la specification promet 400 et aucun test ne mentionne ce code » ; sur une suite
    # que l'outil n'a pas su lire, c'est vrai et vide -- il ne mesure plus la suite, il mesure
    # sa propre cecite. Les regles R1 et R3, elles, ne peuvent alors PAS se declencher : sur
    # quatre projets tiers, 11 constats sur 11 etaient des R2 de cette espece.
    #
    # C'est l'invariant que `structural_score.py` applique deja (UNSCORED plutot qu'un 20/100
    # muet) et que celui-ci n'avait pas, parce qu'il n'avait jamais lu qu'un seul projet -- celui
    # qui a servi a l'ecrire.
    unreadable = None
    if files_read == 0:
        unreadable = ("aucun fichier de test lisible par cet outil (%d ignore(s) : il ne lit "
                      "que le JS/TS nomme .spec./.test./.e2e. ; %d impossible(s) a ouvrir)"
                      % (files_skipped, len(UNREADABLE)))
    elif not all_status:
        unreadable = ("%d fichier(s) lu(s), mais AUCUN code HTTP reconnu : la suite emploie "
                      "vraisemblablement une autre facon d'affirmer un statut que celles que "
                      "cet outil sait lire" % files_read)
    elif not pairs:
        # Le seuil etait pose sur `all_status` -- « au moins un code HTTP vu QUELQUE PART ».
        # Une passe de refutation a montre que c'etait le mauvais seuil : le seul depot declare
        # comparable sur quatre le devait a un `418` et un `500` litteraux dans un test unitaire
        # d'un formateur de log, qui n'emet aucune requete vers aucun des huit chemins de la
        # specification. Retirer ce seul fichier faisait basculer le depot en UNCOMPARABLE.
        #
        # Le diagnostic du rapport designait pourtant `pairs` : les regles R1 et R3 en ont
        # besoin, et R2 n'a de sens que si la suite exerce reellement l'API. Un seuil franchi
        # par du bruit lexical n'est pas une preuve d'exercice. Verdict correct sur les quatre
        # depots de la campagne : quatre UNCOMPARABLE, zero constat.
        unreadable = ("%d fichier(s) lu(s) et %d code(s) HTTP reconnu(s), mais AUCUNE paire "
                      "chemin<->code : rien ne rattache ces codes a un point d'entree de la "
                      "specification. Des litteraux de statut dans un test unitaire ne prouvent "
                      "pas que la suite exerce l'API" % (files_read, len(all_status)))

    elif all(locate(p[0], spec) in spec["excluded"] for p in pairs):
        unreadable = ("les %d paire(s) chemin<->code de la suite portent toutes sur des chemins "
                      "exclus, dont la description n'a pas pu etre lue" % len(pairs))

    findings, notes = ([], []) if unreadable else compare(spec, pairs, seen_paths, all_status)
    if unread:
        notes.append({"rule": "unread-test-calls", "detail":
                      "%d appel(s) `test(` ou aucun test n'est reconnu, dont les codes restent au "
                      "bloc precedent : %s" % (len(unread), ", ".join(unread))})

    result = {
        "tool": "spec_suite_drift", "version": 1,
        "inputs": {"spec": args.spec, "tests_dir": args.tests_dir},
        "counts": {
            "spec_paths": len(spec["declared"]),
            "spec_paths_excluded": len(spec["excluded"]),
            "suite_files_read": files_read,
            "suite_files_skipped_unreadable": files_skipped,
            "path_status_pairs_in_suite": len(pairs),
            "distinct_status_in_suite": len(all_status),
            "findings": len(findings),
        },
        "verdict": "UNCOMPARABLE" if unreadable else "compared",
        "uncomparableReason": unreadable,
        "findings": findings,
        "notes": notes,
        "excludedPaths": [{"path": p, "reason": why} for p, why in sorted(spec["excluded"].items())],
        "unreadableFiles": [{"path": os.path.relpath(p, args.tests_dir), "reason": why}
                            for p, why in UNREADABLE],
    }

    # Sortie standard seulement. `judge` pre-approuve cet outil comme lecture seule : une option
    # qui ecrit un fichier au chemin de son choix (retiree le 2026-12-30) contredisait cela.
    print(json.dumps(result, indent=2, ensure_ascii=False))

    for e in result["excludedPaths"]:
        print("EXCLU de la comparaison : %s -- %s" % (e["path"], e["reason"]), file=sys.stderr)
    for e in result["unreadableFiles"]:
        print("NON LU, absent de la comparaison : %s -- %s" % (e["path"], e["reason"]), file=sys.stderr)
    for n in notes:
        print("note : " + n["detail"], file=sys.stderr)

    if unreadable:
        print(NL + "UNCOMPARABLE : %s." % unreadable, file=sys.stderr)
        print("Aucun ecart n'est rendu -- un verdict ici mesurerait la cecite de l'outil, pas "
              "la suite.", file=sys.stderr)
        return 3

    if findings:
        print(NL + "%d ecart(s) entre la specification et la suite :" % len(findings), file=sys.stderr)
        for f in findings:
            where = "%s:%s" % (f["file"], f["line"]) if f["line"] else f["file"]
            print("  %-20s %-28s %s" % (f["rule"], where, f["detail"]), file=sys.stderr)
        return 1
    print(NL + "aucun ecart%s : chaque code declare est exerce, chaque code utilise est declare."
          % (" sur ce qui a pu etre lu" if spec["excluded"] or UNREADABLE else ""), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

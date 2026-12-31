#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Controles de structure du depot, appeles par `make check`, que la CI lance tel quel.

`make check` se decrivait comme « tous les controles que la CI lance » et en omettait sept.
Un nouveau venu le lancait, le voyait vert, poussait, et decouvrait la CI rouge -- une cible
qui ment sur sa couverture est pire qu'une cible absente. Releve par la revue « developpeur »
du 2026-08-09.

Ces portes etaient ecrites en shell dans `ci.yml`. Les recopier en shell dans
une recette de Makefile aurait cree une deuxieme copie a maintenir -- exactement la faute qu'on
venait de corriger sur le perimetre Gherkin. Elles sont donc ici, en Python,
eprouvables sur la machine ou elles sont ecrites (ce que `make` ne permet pas :
il n'existe pas dans l'environnement du fondateur, d'ou le controle par la CI).

Sortie : 0 si tout tient, 1 sinon, avec le detail sur stdout.
"""
from __future__ import print_function

import io
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Ce qui n'a pas le droit d'exister sous `plugins/` : un plugin du marketplace est du Markdown
# et rien d'autre. Un `hooks/`, un `agents/` ou un `.mcp.json` y ferait executer du code a
# l'installation, ce que le README promet noir sur blanc qu'il n'arrive pas (ADR 0002).
FORBIDDEN_DIRS = ("hooks", "agents")
FORBIDDEN_FILES = (".mcp.json",)

failures = []


def fail(msg):
    failures.append(msg)
    print("  ECHEC : %s" % msg)


def marketplace_sources_are_relative():
    """Une source absolue rendrait le marketplace ininstallable depuis un fork."""
    path = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
    if not os.path.isfile(path):
        return fail("`.claude-plugin/marketplace.json` est absent")
    data = json.loads(io.open(path, encoding="utf-8").read())
    for plugin in data.get("plugins", []):
        source = plugin.get("source", "")
        if not isinstance(source, str) or not source.startswith("./"):
            fail("source non relative pour %r : %r" % (plugin.get("name"), source))
    print("  ok : %d source(s) de plugin, toutes relatives" % len(data.get("plugins", [])))


def plugins_carry_no_executable_tier():
    """Le garde-fou d'approvisionnement : rien d'executable sous `plugins/`."""
    base = os.path.join(ROOT, "plugins")
    hits = []
    for dirpath, dirnames, filenames in os.walk(base):
        for d in list(dirnames):
            if d in FORBIDDEN_DIRS:
                hits.append(os.path.relpath(os.path.join(dirpath, d), ROOT))
        for f in filenames:
            if f in FORBIDDEN_FILES:
                hits.append(os.path.relpath(os.path.join(dirpath, f), ROOT))
    for h in sorted(hits):
        fail("%s est interdit sous plugins/ (palier opt-in, ADR 0002)" % h)
    if not hits:
        print("  ok : aucun hooks/, agents/ ou .mcp.json sous plugins/")


def output_contract_is_identical_everywhere():
    """Le contrat de sortie est copie dans chaque plugin ; les copies doivent etre au mot pres."""
    base = os.path.join(ROOT, "plugins")
    if not os.path.isdir(base):
        return fail("`plugins/` est absent")
    # La reference est `docs/OUTPUT-CONTRACT.md`, PAS la copie de `qaia-core`.
    #
    # Elle etait `qaia-core`, si bien que les quatre copies de `plugins/` etaient comparees
    # entre elles et jamais a leur source. Le 2026-08-24, une correction ecrite dans `docs/` a
    # laisse les quatre copies porter l'affirmation fausse qu'elle corrigeait, et ce controle
    # est passe au VERT -- il ne pouvait pas voir la seule divergence qui existait.
    #
    # C'est la faute que ce fichier documente deux fonctions plus bas (« une copie sans rien qui
    # la surveille cesse silencieusement de correspondre »), appliquee un cran trop bas : il
    # surveillait quatre copies sur cinq, et pas celle que le README designe comme la source.
    reference_path = os.path.join(ROOT, "docs", "OUTPUT-CONTRACT.md")
    if not os.path.isfile(reference_path):
        return fail("le contrat de reference `docs/OUTPUT-CONTRACT.md` est absent")
    reference = io.open(reference_path, encoding="utf-8").read()
    n = 0
    for name in sorted(os.listdir(base)):
        candidate = os.path.join(base, name, "OUTPUT-CONTRACT.md")
        if not os.path.isfile(candidate):
            continue
        n += 1
        if io.open(candidate, encoding="utf-8").read() != reference:
            fail("plugins/%s/OUTPUT-CONTRACT.md diverge de docs/OUTPUT-CONTRACT.md" % name)
    print("  ok : %d copie(s) du contrat de sortie, identiques" % n)


# Champs qui feraient executer du code a l'installation s'ils apparaissaient dans un manifeste
# de plugin. Le garde-fou de dossier ne suffit pas : `plugin.json` peut les declarer en ligne.
FORBIDDEN_MANIFEST_KEYS = ("hooks", "mcpServers", "agents")


def every_plugin_is_complete():
    """Un plugin sans `plugin.json` ou sans `README.md` casse l'installation en silence."""
    base = os.path.join(ROOT, "plugins")
    n = 0
    for name in sorted(os.listdir(base)):
        d = os.path.join(base, name)
        if not os.path.isdir(d):
            continue
        n += 1
        if not os.path.isfile(os.path.join(d, ".claude-plugin", "plugin.json")):
            fail("plugins/%s ne porte pas de .claude-plugin/plugin.json" % name)
        if not os.path.isfile(os.path.join(d, "README.md")):
            fail("plugins/%s ne porte pas de README.md" % name)
    print("  ok : %d plugin(s), manifeste et README presents" % n)


def no_manifest_declares_an_executable_tier():
    """`hooks`, `mcpServers` et `agents` sont interdits en champ, pas seulement en dossier."""
    base = os.path.join(ROOT, "plugins")
    n = 0
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name, ".claude-plugin", "plugin.json")
        if not os.path.isfile(path):
            continue
        n += 1
        data = json.loads(io.open(path, encoding="utf-8").read())
        for key in FORBIDDEN_MANIFEST_KEYS:
            if key in data:
                fail("plugins/%s/.claude-plugin/plugin.json declare %r (interdit)" % (name, key))
    print("  ok : %d manifeste(s) sans champ executable" % n)


# Scoreurs livres dans le plugin `qaia-score` (decision du 2026-08-09). Ce sont des COPIES des
# originaux de `eval/tools/`, ou une CI les eprouve par injection de faute a chaque commit.
SHIPPED_SCORERS = ("structural_score.py", "automation_score.py", "spec_suite_drift.py",
                   "validate_manifest.py", "js_source.py")


def shipped_scorers_match_their_source():
    """Une copie sans rien qui la surveille cesse silencieusement de correspondre.

    C'est la faute corrigee quatre fois le 2026-08-09 -- perimetre Gherkin en double, blocs de
    detection en double, expressions regulieres recopiees a la main, contrat de sortie copie dans
    chaque plugin. Livrer les scoreurs cree une cinquieme copie : elle part avec sa surveillance,
    sinon la decision de les livrer aurait reintroduit par la porte de service exactement ce que
    la journee a passe son temps a fermer.

    Refaire la copie apres un changement voulu :  python eval/tools/ship_scorers.py
    """
    src_dir = os.path.join(ROOT, "eval", "tools")
    dst_dir = os.path.join(ROOT, "plugins", "qaia-score", "scripts")
    if not os.path.isdir(dst_dir):
        return fail("plugins/qaia-score/scripts/ est absent -- les scoreurs livres ont disparu")
    n = 0
    for name in SHIPPED_SCORERS:
        src = os.path.join(src_dir, name)
        dst = os.path.join(dst_dir, name)
        if not os.path.isfile(dst):
            fail("le scoreur livre %s est absent de plugins/qaia-score/scripts/" % name)
            continue
        if not os.path.isfile(src):
            fail("l'original %s est absent de eval/tools/" % name)
            continue
        a = io.open(src, encoding="utf-8", newline="").read()
        b = io.open(dst, encoding="utf-8", newline="").read()
        # Comparaison sur le contenu, pas sur les fins de ligne : git les normalise sous Windows.
        if a.replace("\r\n", "\n") != b.replace("\r\n", "\n"):
            fail("plugins/qaia-score/scripts/%s a derive de eval/tools/%s "
                 "-- refaire la copie avec `python eval/tools/ship_scorers.py`" % (name, name))
            continue
        n += 1
    if n:
        print("  ok : %d scoreur(s) livre(s), identiques a leur original" % n)


def every_json_parses():
    """Un perimetre vide n'est pas un succes : zero fichier trouve est une erreur."""
    n = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in ("node_modules", ".git", "test-results")]
        for f in filenames:
            if not f.endswith(".json"):
                continue
            n += 1
            path = os.path.join(dirpath, f)
            text = io.open(path, encoding="utf-8").read().strip()
            try:
                # Un flux de plusieurs documents est admis, comme le faisait `jq empty`.
                while True:
                    _value, end = json.JSONDecoder().raw_decode(text)
                    text = text[end:].lstrip()
                    if not text:
                        break
            except ValueError as exc:
                fail("%s n'est pas un JSON valide : %s" % (os.path.relpath(path, ROOT), exc))
    if not n:
        return fail("aucun JSON trouve -- le perimetre est casse")
    print("  ok : %d fichier(s) JSON lus" % n)


def every_skill_has_a_frontmatter():
    n = 0
    for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, "plugins")):
        if "commands" in dirnames:
            fail("%s/commands : les plugins utilisent skills/, pas l'ancien format commands/"
                 % os.path.relpath(dirpath, ROOT))
        if "SKILL.md" not in filenames:
            continue
        n += 1
        path = os.path.join(dirpath, "SKILL.md")
        m = re.match(r"---\n(.*?)\n---\n", io.open(path, encoding="utf-8").read(), re.S)
        rel = os.path.relpath(path, ROOT)
        if not m:
            fail("%s ne commence pas par un frontmatter YAML" % rel)
            continue
        for key in ("name", "description"):
            if not re.search(r"^%s:" % key, m.group(1), re.M):
                fail("%s : le frontmatter ne porte pas `%s`" % (rel, key))
    if not n:
        return fail("aucun SKILL.md trouve -- le perimetre est casse")
    print("  ok : %d SKILL.md, frontmatter complet" % n)


def readmes_state_the_real_versions():
    """Les deux README et les deux STATUS annoncent les versions ; elles ont derive trois fois."""
    base = os.path.join(ROOT, "plugins")
    docs = ("README.md", "README.fr.md", "docs/STATUS.md", "docs/STATUS-en.md")
    texts = dict((d, io.open(os.path.join(ROOT, d), encoding="utf-8").read()) for d in docs)
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name, ".claude-plugin", "plugin.json")
        if not os.path.isfile(path):
            continue
        data = json.loads(io.open(path, encoding="utf-8").read())
        claim = "`%s` %s" % (data["name"], data["version"])
        for doc in docs:
            if claim not in texts[doc]:
                fail("%s n'annonce pas %s" % (doc, claim))
    print("  ok : versions des plugins comparees a %d documents" % len(docs))


def every_example_is_introduced():
    """Le README annoncait sept exemples complets pour huit dossiers, dont un sans README (#184)."""
    base = os.path.join(ROOT, "examples")
    names = sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)))
    if not names:
        return fail("aucun dossier sous examples/ -- le perimetre est casse")
    for name in names:
        if not os.path.isfile(os.path.join(base, name, "README.md")):
            fail("examples/%s ne porte pas de README.md" % name)
    for doc in ("README.md", "README.fr.md"):
        text = io.open(os.path.join(ROOT, doc), encoding="utf-8").read()
        rows = [l for l in text.splitlines() if l.startswith("| [`examples/`](examples/) |")]
        listed = set(re.findall(r"`([\w-]+)`", rows[0].split("|", 2)[2])) if len(rows) == 1 else set()
        if listed != set(names):
            fail("%s, ligne examples/ : %s annonce(s), %s sur le disque" % (doc, sorted(listed), names))
    print("  ok : %d exemple(s), chacun avec son README et sa mention" % len(names))


# Sorties brutes conservees telles que le modele les a rendues : un lien mort y est un fait mesure.
RAW_OUTPUTS = ("eval/generate-vs-direct-2026-12-30/books/", "eval/skill-eval-campaign-2026-07-29/")
REPO_URL = re.compile(r"https://github\.com/QAIA-Project/QAIA/(?:blob|tree)/main/([^#?]*)(?:#(.*))?$")
# Le site publie copie la demo statique sous `demo/` (.github/scripts/assemble-site.sh).
SITE_DEMO = re.compile(r"(\./)?demo(/|$)")


def heading_anchors(text):
    """Les ancres que GitHub derive des titres, doublons numerotes compris."""
    seen, out = {}, set(re.findall(r"""<a (?:id|name)=["']([^"']+)""", text))
    for title in re.findall(r"(?m)^#{1,6} +(.*?)\s*#*\s*$", re.sub(r"(?ms)^```.*?^```", "", text)):
        title = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", title.strip().lower())
        slug = re.sub(r"[^\w\- ]", "", title.replace("`", "").replace("*", "")).replace(" ", "-")
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add("%s-%d" % (slug, n) if n else slug)
    return out


def dead_links(root, files):
    """[(fichier, cible)] pour chaque lien relatif, ou lien absolu vers `main`, qui ne mene a rien."""
    out, anchors = [], {}
    for rel in files:
        text = io.open(os.path.join(root, rel), encoding="utf-8").read()
        text = re.sub(r"(?ms)^ *```.*?^ *```|`[^`\n]*`", lambda m: "x", text)
        for m in re.finditer(r"\]\(([^)\s]+)(?:\s\"[^\"]*\")?\)|href=\"([^\"]+)\"", text):
            url = m.group(1) or m.group(2)
            absolute = REPO_URL.match(url)
            if absolute:
                target, anchor = absolute.group(1), absolute.group(2)
            elif re.match(r"[a-z][a-z+.-]*:|//|/", url, re.I):
                continue
            else:
                path, _, anchor = url.partition("#")
                target = os.path.join(os.path.dirname(rel), path) if path else rel
            if rel.startswith("site/") and SITE_DEMO.match(url):
                continue
            target = os.path.normpath(target).replace(os.sep, "/")
            if not os.path.exists(os.path.join(root, target)):
                out.append((rel, url))
            elif anchor and target.endswith(".md"):
                if target not in anchors:
                    anchors[target] = heading_anchors(
                        io.open(os.path.join(root, target), encoding="utf-8").read())
                if anchor.lower() not in anchors[target]:
                    out.append((rel, url))
    return out


def no_dead_internal_link():
    """Douze liens internes etaient morts, dont un dans un guide a suivre pas a pas (#186)."""
    # Les fichiers du depot, pas ceux du disque : une copie de travail sous `.claude/worktrees/`
    # n'en fait pas partie.
    names = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT,
                           stdout=subprocess.PIPE, check=True).stdout.decode("utf-8").split("\0")
    files = [n for n in names if n.endswith((".md", ".html")) and not n.startswith(RAW_OUTPUTS)
             and os.path.isfile(os.path.join(ROOT, n))]
    if not files:
        return fail("aucun document trouve -- le perimetre des liens est casse")
    for rel, url in dead_links(ROOT, sorted(files)):
        fail("%s : lien mort vers %s" % (rel, url))
    print("  ok : liens internes suivis dans %d document(s)" % len(files))


# Hors de `make check` : interroge un annuaire en ligne, se lance a la main.
UNWIRED_ON_PURPOSE = ("check_directory_listing.py",)


def every_check_is_wired_once():
    """Le Makefile est la SEULE liste de controles ; la CI lance `make check`.

    Jusqu'au 2026-12-30 la liste existait aussi dans `ci.yml` : presque tout tournait deux fois,
    et deux controles n'etaient que d'un cote.
    """
    makefile = io.open(os.path.join(ROOT, "Makefile"), encoding="utf-8").read()
    ci = io.open(os.path.join(ROOT, ".github", "workflows", "ci.yml"), encoding="utf-8").read()
    recipes = "\n".join(l for l in makefile.splitlines() if not l.lstrip().startswith("#"))
    steps = "\n".join(l for l in ci.splitlines() if not l.lstrip().startswith("#"))
    n = 0
    for f in sorted(os.listdir(os.path.join(ROOT, "eval", "tools"))):
        if not re.match(r"(self)?check_.*\.py$", f) or f in UNWIRED_ON_PURPOSE:
            continue
        n += 1
        if "eval/tools/" + f not in recipes:
            fail("eval/tools/%s n'est lance par aucune recette du Makefile" % f)
    for f in sorted(set(re.findall(r"eval/tools/(\w+\.py)", steps))):
        fail("ci.yml lance eval/tools/%s directement : l'ajouter au Makefile a la place" % f)
    if not re.search(r"^\s*(run:\s*)?make check\s*$", steps, re.M):
        fail("ci.yml ne lance pas `make check`")
    print("  ok : %d controle(s), une seule liste" % n)


def main():
    print("check_repo_structure :")
    every_json_parses()
    every_skill_has_a_frontmatter()
    readmes_state_the_real_versions()
    every_check_is_wired_once()
    every_example_is_introduced()
    no_dead_internal_link()
    marketplace_sources_are_relative()
    every_plugin_is_complete()
    plugins_carry_no_executable_tier()
    no_manifest_declares_an_executable_tier()
    output_contract_is_identical_everywhere()
    shipped_scorers_match_their_source()
    if failures:
        print("::error::%d controle(s) de structure en echec." % len(failures))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

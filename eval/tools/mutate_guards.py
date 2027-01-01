#!/usr/bin/env python3
"""Campagne mutation sur les GARDE-FOUS construits en S38-S40.

Run: python eval/tools/mutate_guards.py [--log]   (--log complete eval/mutation-guards-2026-08-11.txt)

Elle est dans `make check` depuis le 2026-12-30. Tant qu'elle se lancait a la main, personne ne
l'a lancee apres un refactor : sept motifs sur 46 ne se trouvaient plus et une mutation survivait,
sans que rien ne le dise. Elle travaille desormais sur une COPIE du depot, jamais sur le depot.

Un controle protege une regle. Qui protege le controle ? Son auto-verification -- si elle est
reelle. Cette campagne mute la LOGIQUE DE DETECTION de chaque controle et exige que son selfcheck
passe au rouge. Une mutation qui survit designe une regle que le controle croit appliquer et
n'applique pas.
"""
import datetime, io, os, shutil, subprocess, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

MUTATIONS = [
    # (cible, selfcheck attendu rouge, libelle, avant, apres)
    ("eval/tools/check_test_levels.py", "eval/tools/selfcheck_test_levels.py",
     "niveau absent : la detection de l'absence est neutralisee",
     "if len(found) == 0:", "if False:"),
    ("eval/tools/check_test_levels.py", "eval/tools/selfcheck_test_levels.py",
     "niveau en double : la detection du doublon est neutralisee",
     "elif len(found) > 1:", "elif False:"),
    ("eval/tools/check_test_levels.py", "eval/tools/selfcheck_test_levels.py",
     "etiquette retiree : la table des retirees est videe",
     'RETIRED_TAGS = {\n    "@use-case"', 'RETIRED_TAGS = {} or {\n    "@NEVER-EMITTED"'),
    ("eval/tools/check_test_levels.py", "eval/tools/selfcheck_test_levels.py",
     "la pile de tags ne remonte plus au-dessus d'un commentaire",
     'elif above.strip() == "" or above.lstrip().startswith("#"):', "elif False:"),

    ("eval/tools/check_nl_projection.py", "eval/tools/selfcheck_nl_projection.py",
     "etapes : la comparaison verbatim est neutralisee",
     "if block[2] != steps:", "if False:"),
    ("eval/tools/check_nl_projection.py", "eval/tools/selfcheck_nl_projection.py",
     "titre : la comparaison de titre est neutralisee",
     "if block[1] != title:", "if False:"),
    ("eval/tools/check_nl_projection.py", "eval/tools/selfcheck_nl_projection.py",
     "scenario omis : la boucle des identifiants attendus est neutralisee",
     "if seen_ids.count(scenario_id) == 0:", "if False:"),
    ("eval/tools/check_nl_projection.py", "eval/tools/selfcheck_nl_projection.py",
     "bloc en trop : la detection d'un identifiant inconnu est neutralisee",
     "if scenario_id not in expected_ids:", "if False:"),
    ("eval/tools/check_nl_projection.py", "eval/tools/selfcheck_nl_projection.py",
     "langue : l'en-tete `language:` n'est plus exige",
     "if language not in LABELS:", "if False:"),
    ("eval/tools/check_nl_projection.py", "eval/tools/selfcheck_nl_projection.py",
     "Outline : les `Examples` ne sont plus eclates",
     'if current["outline"] and current["rows"]:', "if False:"),
    ("eval/tools/check_nl_projection.py", "eval/tools/selfcheck_nl_projection.py",
     "substitution : les parametres <x> ne sont plus remplaces",
     'text = text.replace("<%s>" % key, value)', "pass"),

    ("eval/tools/check_repo_structure.py", "eval/tools/selfcheck_dead_links.py",
     "liens : une ancre absente n'est plus signalee",
     "if anchor.lower() not in anchors[target]:", "if False:"),
    (".claude/hooks/ci_runs_verdict.py", "eval/tools/selfcheck_ci_hook.py",
     "hook CI : seul le premier run compte de nouveau (#179)",
     "runs = list(latest.values())", "runs = list(latest.values())[:1]"),

    # PERIMETRE -- ajoutees le 2026-08-11 apres qu'une relecture hostile ait releve que les
    # quatorze mutations precedentes portaient TOUTES sur la logique de detection et AUCUNE sur
    # le perimetre. Or la panne reelle du jour etait une panne de perimetre : `site-qa/` cree le
    # soir, hors du controle ecrit le matin. La campagne ne pouvait pas la voir.
    ("eval/tools/check_test_levels.py", "eval/tools/selfcheck_test_levels.py",
     "perimetre : les cahiers vivants de site-qa sont exclus du controle",
     'FROZEN_EVIDENCE = (', 'FROZEN_EVIDENCE = ("site-qa",) + ('),
    ("eval/tools/check_test_levels.py", "eval/tools/selfcheck_test_levels.py",
     "perimetre : le controle ne voit plus aucun cahier",
     "            yield path", "            continue"),
    ("eval/tools/check_nl_projection.py", "eval/tools/selfcheck_nl_projection.py",
     "perimetre : le balayage des paires ne rend plus rien",
     "        if len(projections) != 1:", "        if True:"),

    ("eval/tools/validate_manifest.py", "eval/tools/selfcheck_manifest_bylevel.py",
     "byLevel : la verification de la somme est neutralisee",
     "and summed != total:", "and False:"),
    ("eval/tools/validate_manifest.py", "eval/tools/selfcheck_manifest_bylevel.py",
     "byLevel : la liste fermee de cles n'est plus imposee",
     'unknown = sorted(set(by_lvl) - {"e2e", "api"})', "unknown = []"),
    ("eval/tools/validate_manifest.py", "eval/tools/selfcheck_manifest_bylevel.py",
     "byLevel : le bloc partiel n'est plus refuse",
     'for lvl in ("e2e", "api"):', "for lvl in ():"),

    # BAREME UNIVERSEL -- ajoutees le 2026-08-24 avec la phase 1 de la refonte. Elles visent le
    # defaut qui a coute le plus cher au projet (0 PASS sur 244 cahiers etrangers) et que les
    # 25 controles existants n'ont jamais pu voir. `check_universal_default.py` est son propre
    # selfcheck : il MESURE la propriete sur des cahiers reels au lieu de relire une regle.
    ("eval/tools/check_level_discharge.py", "eval/tools/selfcheck_level_discharge.py",
     "niveau : un refus api est de nouveau acquitte par un ecran (#107)",
     'elif any("@negative" in s[1] and "@" + c["level"] in s[1] for s in linked):',
     'elif any("@negative" in s[1] for s in linked):'),
    ("eval/tools/check_level_discharge.py", "eval/tools/selfcheck_level_discharge.py",
     "niveau : « Pas [req-neg] » compte de nouveau comme une marque (#107)",
     "reqneg = bool(REQNEG_MARK.search(line)) and not NEGATED_REQNEG.search(line)",
     "reqneg = bool(REQNEG_MARK.search(line))"),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_automation_score.py",
     "attentes fixes : la discipline temporelle ne pese plus rien (#112)",
     '"timing_discipline": 1.0 - pct(tally.tests_with_forbidden_wait, active),',
     '"timing_discipline": 1.0,'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_automation_score.py",
     "attentes fixes : un hook n'atteint plus les tests de son fichier (#112)",
     "wait_outside = any(not any(s <= w < e for _t, s, e in active) for w in wait_lines)",
     "wait_outside = False"),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "docstring : son contenu est de nouveau lu comme des scenarios (I11)",
     "in_docstring, margin = line[:3],",
     "in_docstring, margin = None,"),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "tracabilite : la dimension est de nouveau NOTEE ZERO au lieu d'etre retiree",
     "        raw = rescaled\n        traceability = None",
     "        raw = readability + completeness + coherence\n        traceability = 0.0"),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "tracabilite : la detection revient a n'accepter que la convention maison",
     'REQ_REF_PREFIXES = "AC|US|REQ|TC|FR|NFR|PBI|STORY|EPIC|BUG|ISSUE"',
     'REQ_REF_PREFIXES = "QAIA"'),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "profil : les conventions maison sont de nouveau imposees par defaut",
     '    if profile == "qaia":\n        tag_audit["missing_priority_tag"]',
     '    if True:\n        tag_audit["missing_priority_tag"]'),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "profil : le defaut bascule sur `qaia` a l'insu de l'appelant",
     'def score_feature(path, declared_acs=None, source_text=None, profile="universal",',
     'def score_feature(path, declared_acs=None, source_text=None, profile="qaia",'),

    # Le meme defaut, un etage plus haut. `automation_score.py` le portait EN PREMIER : il a
    # ete corrige le 2026-08-08 apres 408 constats faux, et `structural_score.py` l'a reproduit
    # a l'identique le lendemain. Deux outils, deux jours, une lecon ecrite entre les deux.
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_automation_score.py",
     "budget : les quatre dimensions redeviennent inconditionnelles",
     'applicable = {"substantive_assertions": True, "timing_discipline": True}',
     'applicable = {"substantive_assertions": True, "timing_discipline": True,\n'
     '                  "robust_selectors": True, "pom_as_fixtures": True, "traceability": True}'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_automation_score.py",
     "tracabilite : la detection revient a n'accepter que la convention maison",
     "    ref = tag or any(REQ_REF.search(label) for label in labels)", "    ref = tag"),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_automation_score.py",
     "profil : le defaut bascule sur `qaia` a l'insu de l'appelant",
     '                 profile="universal", third_party=None):',
     '                 profile="qaia", third_party=None):'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_automation_score.py",
     "constats : ceux de convention remontent meme pour une dimension non evaluee",
     "        if dim in applicable:\n            tally.findings.extend(tally.convention_findings[key])",
     "        if True:\n            tally.findings.extend(tally.convention_findings[key])"),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_automation_score.py",
     "portee : le score ne dit plus qu'il est etroit",
     '"narrow": len(applicable) < 3,', '"narrow": False,'),

    # REFUS SUR PARSE VIDE -- ajoutees le 2026-08-24 avec la campagne de derive. Un repertoire
    # sans le moindre fichier de test rendait trois `unexercised-status` affirmatifs : la regle
    # est vraie et vide, l'outil ne mesure plus la suite mais sa propre cecite. Sur quatre
    # projets tiers, 11 constats sur 11 etaient de cette espece.
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "parse vide : le refus de rendre un verdict est neutralise",
     "    findings, notes = ([], []) if unreadable else compare(spec, pairs, seen_paths, all_status)",
     "    unreadable = None\n"
     "    findings, notes = compare(spec, pairs, seen_paths, all_status)"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "parse vide : zero fichier lu n'est plus une raison de se taire",
     "    if files_read == 0:", "    if False:"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "parse vide : aucun code HTTP reconnu n'est plus une raison de se taire",
     "    elif not all_status:", "    elif False:"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "comptage : les fichiers illisibles ne sont plus comptes",
     "                    files_skipped += 1", "                    pass"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "plage : `4XX` ne couvre plus sa centaine",
     '    if status[0] + "XX" in codes:',
     "    if False:"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "default : la reponse par defaut ne couvre plus rien",
     'return "default" if "DEFAULT" in codes else None',
     "return None"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "default : la note qui dit le lien moins precis disparait",
     '        if how == "default":',
     '        if how == "default" and False:'),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "servers : un prefixe s'arrete au milieu d'un segment",
     '        if path.startswith(base + "/"):',
     "        if path.startswith(base):"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "servers : le prefixe declare n'est plus retire",
     'for base in sorted(spec["bases"], key=len, reverse=True):',
     "for base in ():"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "servers : `/api/v1` garde sa double barre et n'est plus retire",
     'os.path.normpath("/" + path.lstrip("/")).replace(os.sep, "/").lstrip("/"))',
     'os.path.normpath("/" + path.lstrip("/")).replace(os.sep, "/"))'),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "servers : une variable qui n'est pas un scalaire est ecrite en entier",
     "if isinstance(v, (str, int, float))]", "if v is not None]"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "illisible : un fichier de test non ouvert est de nouveau compte comme lu",
     "            if len(UNREADABLE) > failed:", "            if False:"),
    ("eval/tools/validate_manifest.py", "eval/tools/selfcheck_manifest_bylevel.py",
     "structural : la porte plafonnee par une etape tronquee est de nouveau refusee",
     '        if gate != expected and not (expected == "PASS" and gate == "CONCERNS"):',
     "        if gate != expected:"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "$ref : une reference sort du dossier de la specification",
     "        if not path.startswith(self.root.rstrip(os.sep) + os.sep):",
     "        if False:"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "$ref : une reference distante n'est plus reconnue",
     '        if re.match(r"[a-zA-Z][a-zA-Z0-9+.\\-]*:|//", name):',
     "        if False:"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "$ref : un chemin exclu redevient un chemin absent",
     "            excluded[key] = str(e)",
     "            pass"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "$ref : une suite toute en chemins exclus est declaree d'accord",
     '    elif all(locate(p[0], spec) in spec["excluded"] for p in pairs):',
     "    elif False:"),

    # REFUTATION -- ajoutees le 2026-08-24 apres que trois relecteurs en contexte vierge aient
    # trouve onze defauts que les 30 mutations precedentes et les cinq invariants de la garde
    # laissaient tous passer. Six etaient des regressions introduites le jour meme.
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "tracabilite : le facteur reserve a nos identifiants revient sur le chemin universel",
     "    if profile == \"qaia\":\n        traceability = 25 * (len(traced) / n) * "
     "(0.6 + 0.4 * (len(ac_linked) / n))\n    else:\n        traceability = 25 * (len(traced) / n)",
     "    traceability = 25 * (len(traced) / n) * (0.6 + 0.4 * (len(ac_linked) / n))"),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "falaise : detecter une convention peut de nouveau faire baisser le score",
     "            raw = max(scored, rescaled)", "            raw = scored"),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "profil qaia : la tracabilite n'y est plus exigee",
     "    traceability_assessed = bool(traced) or profile == \"qaia\"",
     "    traceability_assessed = bool(traced)"),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "motif : le separateur redevient facultatif et reprend @HTML5, @IE11",
     '    r"@(?:[A-Z]{2,}(?:[-_][A-Za-z0-9]+)*[-_]\\d+"',
     '    r"@(?:[A-Z]{2,}[-_]?[A-Za-z0-9_-]*\\d+"'),
    ("eval/tools/automation_score.py", "eval/tools/check_universal_default.py",
     "motif : les deux outils du noyau divergent de nouveau",
     '                     r"|(?:AC|US|REQ|TC|FR|NFR|PBI|STORY|EPIC|BUG|ISSUE)\\d+)\\b")',
     '                     r")\\b")'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_automation_score.py",
     "selecteurs : la precondition dure saute de nouveau sous le profil qaia",
     '    if selectors_applicable and (profile == "qaia" or tally.selector_role > 0):',
     '    if profile == "qaia" or (selectors_applicable and tally.selector_role > 0):'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_automation_score.py",
     "parse vide : la suite sans test rend de nouveau un verdict",
     "    if tally.tests_total == 0:", "    if False:"),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "ratio negatif : un zero faux revient a la place du non-evalue",
     "    negative_convention_present = bool(negative)",
     "    negative_convention_present = True"),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "redondance : une paire de valeurs limites redevient un doublon facture",
     "texts.setdefault(raw_key(s), [])",
     "texts.setdefault(0, [])"),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "redondance : le texte brut redevient reduit, donc indiscernable d'une paire limite",
     '    return ("\\n".join(re.sub(r"\\s+", " ", t).strip().lower() for _kw, t in s["steps"]),',
     '    return (shape_key(s),'),
    # La signature du 2026-12-30 : un etat constate vaut un resultat attendu, un jugement non.
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_gherkin_fr.py",
     "etats : « is refused » redevient une absence de resultat",
     '                r"|" + STATE_OUTCOME)', '                r"")'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     "mutation : un lien symbolique fait de nouveau ecrire hors de la suite",
     "        if outside(path, tests_dir):", "        if False:"),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'mutation : un fichier non UTF-8 est de nouveau mute (#153)',
     '            not_utf8.append(os.path.relpath(path, tests_dir))\n            continue\n',
     '            text = read(path)\n'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     "mutation : l'original n'est plus rendu apres le mutant (#153)",
     '                fh.write(raw)\n',
     "                fh.write(raw.replace(b'\\r\\n', b'\\n'))\n"),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'cahier : seul le mot anglais ferme un en-tete de scenario (#154)',
     'if ":" in line and structural_score.parse_scenarios(line):',
     'if line.strip().startswith("Scenario"):'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'suite : les .test.* redeviennent invisibles (#155)',
     'SPEC_GLOB = re.compile(r"\\.(?:spec|test)\\.',
     'SPEC_GLOB = re.compile(r"\\.(?:spec)\\.'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'suite : un .test.* de Jest a globales est juge comme du Playwright (#155)',
     'not PLAYWRIGHT_SIGN.search(body)',
     'False'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'saut : un .only ne bloque plus (#156)',
     '    for ln, name in shape["focused"]:',
     '    for ln, name in ():'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'saut : un saut sous condition est pris pour un saut certain (#156)',
     'if direct and plain and not left and not guarded(\n                        bare, jumps[pos], at is not None and at == len(stack) - 1):',
     'if True:'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'saut : un test saute est de nouveau credite (#156)',
     '    elif real_assertions and not skipped:',
     '    elif real_assertions:'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     "tracabilite : l'option `tag` n'est plus lue (#159)",
     'labels = [decl["label"]] + shape["tags"].get(start, [])',
     'labels = [decl["label"]]'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'mutation : le plafond reprend les premieres rencontrees (#160)',
     'candidates = sample(candidates, max_mutations)',
     'candidates = candidates[:max_mutations]'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     "mutation : un fichier non restaure est relu comme l'original",
     '        original = _PENDING.get(path)\n        if original is None:',
     '        original = None\n        if original is None:'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     "mutation : une modification faite pendant la passe est ecrasee",
     'if current != raw and not _MUTANT[path][0].startswith(current):',
     'if False:'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'mutation : un terminal ferme laisse un mutant sur disque',
     '"SIGBREAK", "SIGHUP")',
     '"SIGBREAK")'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'saut : un `return` place avant le saut est ignore',
     'direct and plain and not left and',
     'direct and plain and'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'saut : une aide en une fleche saute le test',
     '        return not callback\n',
     '        return False\n'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'attentes fixes : un hook ecrit apres un test saute ne coute rien',
     'for _t, s, e in active) for w in wait_lines)',
     'for _t, s, e in blocks) for w in wait_lines)'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     "tracabilite : le drapeau herite du groupe n'est plus vu",
     'FLAG_IN_CODE.search("\\n".join([body] + labels[1:]))',
     'FLAG_IN_CODE.search(body)'),
    # Lecture et explication, lot du 2026-12-30.
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "Rule : le Background d'une regle deborde de nouveau sur les suivantes (#143)",
     '            background = []\n            continue',
     '            continue'),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "Examples : seul le dernier bloc compte de nouveau (#144)",
     'cur["examples"] = cur["examples"] or 0',
     'cur["examples"] = 0'),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "encodage : un fichier illisible refait tomber le lot (#145)",
     '    except UnicodeDecodeError as exc:',
     '    except ZeroDivisionError as exc:'),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "lot : les fichiers laisses de cote ne sont plus annonces (#146)",
     '        if left_out:',
     '        if False:'),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "options : une valeur absente redevient une trace (#147)",
     '    if not value or value.startswith("--"):',
     '    if False:'),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "points perdus : la completude baisse de nouveau sans constat (#150)",
     '    if unproven_i and completeness < 30:',
     '    if False:'),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "docstring : deux corps differents redeviennent une copie facturee",
     '            tuple(s["docstrings"]), tuple(s["rows"]))',
     '            tuple(s["rows"]))'),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "Examples : deux Plans aux tables differentes redeviennent une copie facturee",
     'tuple(s["docstrings"]), tuple(s["rows"]))',
     'tuple(s["docstrings"]))'),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "redondance : un membre different blanchit de nouveau les vraies copies du groupe",
     "for names in texts.values() if len(names) > 1]",
     "for names in texts.values() if len(texts) == 1]"),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "lot : export/ demande directement est de nouveau introuvable",
     '(folder != root and is_exported_copy(path))',
     'is_exported_copy(path)'),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "options : --acs et --source avec --batch redeviennent muets",
     '"a folder")\n        refuse_leftovers(args)',
     '"a folder")'),
    ("eval/tools/structural_score.py", "eval/tools/check_universal_default.py",
     "redondance : le detecteur est eteint au lieu d'etre affine",
     "    redundant_scenarios = [name for group in duplicate_groups for name in group]",
     "    redundant_scenarios = []"),

    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "source : une URL entre guillemets redevient inventee (#203)",
     r"""[^\s\"'`<>«»“”]+(?<![.,;:!?)\]])|""", r"\S+|"),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "redondance : des scenarios sans pas redeviennent des copies (#203)",
     '        if s["ownSteps"]:', "        if True:"),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "--acs : l'espace apres la virgule decouvre de nouveau le critere (#203)",
     "[ac.strip() for ac in", "[ac for ac in"),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "action : un scenario sans When n'est plus signale (#149)",
     "    if actionless:", "    if False:"),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "rapport : une note qui nomme des scenarios perd de nouveau son fichier (#149)",
     "    if named:", "    if False:"),
    ("eval/tools/structural_score.py", "eval/tools/selfcheck_structural_score.py",
     "lisibilite : un scenario vide se cache de nouveau derriere son Background (#203)",
     's["name"] and s["ownSteps"]', 's["name"] and s["steps"]'),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "serveur : l'ordre des prefixes libres redevient celui recu (#203)",
     'sorted(spec["bases"], key=lambda b: (-b.count("/"), b))', 'spec["bases"]'),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "serveur : une variable sans valeur ne retire plus son prefixe (#203)",
     '        if "{}" in head and', "        if False and"),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "reference : une specification liee ne se retrouve plus elle-meme (#203)",
     "unescape(name))) == self.main:", "unescape(name))) == None:"),

    # MODELES DE CI livres par `automate` (#168 a #171).
    ("eval/tools/check_ci_templates.py", "eval/tools/selfcheck_ci_templates.py",
     "modeles de CI : une action en retard sur le depot n'est plus vue",
     "int(major.group(1)) < ours[action]",
     "False"),
    ("eval/tools/check_ci_templates.py", "eval/tools/selfcheck_ci_templates.py",
     "modeles de CI : Node en retard sur le depot n'est plus vu",
     "min(versions) < node",
     "False"),
    ("eval/tools/check_ci_templates.py", "eval/tools/selfcheck_ci_templates.py",
     "modeles de CI : les droits du jeton ne sont plus exiges",
     'if [b.split() for b in blocks] != [["permissions:", "contents:", "read"]]:',
     "if False:"),
    ("eval/tools/check_ci_templates.py", "eval/tools/selfcheck_ci_templates.py",
     "modeles de CI : une quarantaine jamais lancee passe",
     "        if not runs:\n            out.append(",
     "        if not runs:\n            str("),
    ("eval/tools/check_ci_templates.py", "eval/tools/selfcheck_ci_templates.py",
     "modeles de CI : une quarantaine vide en echec passe",
     'if not all("--pass-with-no-tests" in l for l in runs):',
     "if False:"),
    ("eval/tools/check_ci_templates.py", "eval/tools/selfcheck_ci_templates.py",
     "modeles de CI : une image figee passe",
     'if not tags or any("<PLAYWRIGHT_VERSION>" not in t for t in tags):',
     "if not tags:"),
    ("eval/tools/check_ci_templates.py", "eval/tools/selfcheck_ci_templates.py",
     "modeles de CI : le passage navigateur peut effacer les rapports du passage api",
     "if written.count(path) > 1:",
     "if False:"),
    # MESURES PAYANTES (#141) : le workflow qui detient la cle.
    ('eval/tools/check_skill_evals.py', 'eval/tools/selfcheck_skill_evals.py',
     'mesures payantes : un autre declencheur que le lancement manuel passe',
     'list(triggers) != ["workflow_dispatch"]', 'False'),
    ('eval/tools/check_skill_evals.py', 'eval/tools/selfcheck_skill_evals.py',
     'mesures payantes : la cle citee par un autre workflow passe',
     'if path != WORKFLOW and SECRET.search(text):', 'if False:'),
    ('eval/tools/check_skill_evals.py', 'eval/tools/selfcheck_skill_evals.py',
     "mesures payantes : l'absence de plafond passe",
     'if \'--max-cost-usd "${MAX_COST_USD:?}"\' not in code:', 'if False:'),
    ('eval/tools/check_skill_evals.py', 'eval/tools/selfcheck_skill_evals.py',
     'mesures payantes : un cahier dont le verdict a change passe',
     'if gates != [want]:', 'if False:'),
    # Oracles de `generate` (2026-12-30) : une valeur fausse ici se lit « derivee d'une norme ».
    ("eval/tools/check_oracle_library.py", "eval/tools/selfcheck_oracle_library.py",
     'prefixe : un numero sans reseau redevient acceptable',
     'return luhn_ok(number) and bool(NETWORK_PREFIX.match(number))', 'return luhn_ok(number)'),
    ("eval/tools/check_oracle_library.py", "eval/tools/selfcheck_oracle_library.py",
     'prefixe : un numero de reseau reel passe pour refuse par son prefixe',
     'return luhn_ok(number) and not NETWORK_PREFIX.match(number)', 'return luhn_ok(number)'),
    ("eval/tools/check_oracle_library.py", "eval/tools/selfcheck_oracle_library.py",
     'ISO 3166 : un code reserve redevient simplement invalide',
     'elif not claimed and not_simply_invalid(code):', 'elif False:'),
    ("eval/tools/check_oracle_library.py", "eval/tools/selfcheck_oracle_library.py",
     'ISO 3166 : la plage laissee aux utilisateurs est oubliee',
     'return code in RESERVED_ALPHA2 or bool(', 'return code in RESERVED_ALPHA2 or False and bool('),
    ("eval/tools/check_oracle_library.py", "eval/tools/selfcheck_oracle_library.py",
     "429 : sa source n'est plus verifiee",
     'if not head or ', 'if False and '),
    ("eval/tools/check_openapi_oracle.py", "eval/tools/check_openapi_oracle.py",
     "OpenAPI 3.1 : la version n'est plus lue",
     'v31 = version.startswith("3.1")', 'v31 = False'),
    ("eval/tools/check_openapi_oracle.py", "eval/tools/check_openapi_oracle.py",
     'OpenAPI : les ecritures du tableau ne sont plus evaluees',
     'if accepts(schema, v, version) is not want]', 'if False]'),
    ("eval/tools/check_openapi_oracle.py", "eval/tools/check_openapi_oracle.py",
     'refus sans code declare : un code invente dans la forme passe',
     'if re.search(r"\\b4\\d\\d\\b", shapes[0]):', 'if False:'),
    ("eval/tools/check_openapi_oracle.py", "eval/tools/check_openapi_oracle.py",
     "refus sans code declare : la forme n'est plus lue",
     'return out + shape_faults(shapes[0])', 'return out'),
    ("eval/tools/check_openapi_oracle.py", "eval/tools/check_openapi_oracle.py",
     'OpenAPI : null accepte malgre un enum qui ne le liste pas',
     'if "enum" in schema and value not in schema["enum"]:', 'if False:'),
    # DEMO EN LIGNE ET TEXTES PUBLICS (#135, #137), 2026-12-30.
    ("site/try.html", "eval/tools/check_site_preview.py",
     "demo : un exemple affiche une note que le scoreur ne rend pas",
     "redundant:{ score:100,", "redundant:{ score:91,"),
    ("site/try.html", "eval/tools/check_site_preview.py",
     "demo : l'apercu ne lit plus « Plan du scenario »",
     "|Plan du sc[ée]nario|", "|"),
    ("site/try.html", "eval/tools/check_site_preview.py",
     "demo : l'apercu oublie que les lettres accentuees font partie des mots",
     "src.replace(/\\\\b/g,WB)", "src"),
    ("site/try.html", "eval/tools/check_site_preview.py",
     "demo : `TODO:` est compte deux fois",
     "if(m.index>=end){", "if(true){"),
    ("site/try.html", "eval/tools/check_site_preview.py",
     "demo : une variante blanchit les copies conformes de son groupe",
     "Object.values(g.texts)).filter(g=>g.length>1)", "[Object.values(g.texts)].filter(t=>t.length===1).map(t=>t[0])).filter(g=>g.length>1)"),
    ("site/try.html", "eval/tools/check_site_preview.py",
     "demo : deux docstrings differents sont factures comme copies",
     "[flat(x.text),x.docs]", "[flat(x.text)]"),
    ("site/try.html", "eval/tools/check_site_preview.py",
     "demo : deux Plans aux Examples differents sont factures comme copies",
     "x.docs]),s.rows]", "x.docs])]"),
    ("site/try.html", "eval/tools/check_site_preview.py",
     "demo : un navigateur sans `(?<=` n'affiche plus rien",
     "try{ compile(); }catch(e){", "compile(); if(false){"),
    ("eval/tools/structural_score.py", "eval/tools/check_site_preview.py",
     "demo : un motif change dans le scoreur sans etre reporte dans la page",
     "r\"r[ée]pond correctement|", "r\""),
    ("eval/tools/check_public_claims.py", "eval/tools/selfcheck_public_claims.py",
     "textes publics : une issue faite n'est plus signalee",
     "            if closed:", "            if False:"),
    ("eval/tools/check_public_claims.py", "eval/tools/selfcheck_public_claims.py",
     "textes publics : le facteur de juillet passe sans sa date",
     "if factor and not JULY.search(flat):", "if False:"),
    ("eval/tools/js_source.py", "eval/tools/selfcheck_false_verdicts.py",
     'tests : un titre calcule redevient invisible (#158)',
     '            title, dynamic = "<variable title: %s>" % source, True',
     '            continue'),
    ("eval/tools/js_source.py", "eval/tools/selfcheck_false_verdicts.py",
     "tests : un appel non lu n'est plus annonce (#158)",
     '                unread.append(line)\n                continue\n            title',
     '                continue\n            title'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'mutation : un titre calcule filtre de nouveau la suite (#158)',
     'if first and not shape["declared"][first]["dynamic"] else None',
     'if first else None'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'tracabilite : un titre calcule est de nouveau reproche (#158)',
     '    if decl["dynamic"] and not ref:',
     '    if False:'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'condition : un if sans else vaut de nouveau verification (#157)',
     ' or complete and all(',
     ' or all('),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     'condition : la regle est muette (#157)',
     '        if not shape["checked"][start]:',
     '        if False:'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     "--run-cmd : l'antislash Windows est de nouveau mange (#207)",
     '        lexer.escape = ""',
     '        pass'),
    ("eval/tools/spec_suite_drift.py", "eval/tools/selfcheck_spec_suite_drift.py",
     "ecart : un groupe n'ouvre plus de bloc (#158)",
     'for m in GROUP_CALL.finditer(bare)}',
     'for m in ()}'),
    ("eval/tools/validate_manifest.py", "eval/tools/selfcheck_manifest_bylevel.py",
     'manifeste : la date seule est de nouveau refusee (#210)',
     '(Z|[+-]\\d{2}:\\d{2}))?$',
     '(Z|[+-]\\d{2}:\\d{2}))$'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     "mutation : un rouge venu d'ailleurs compte de nouveau comme tue",
     '            if rc and not cand["grep"]:',
     '            if False:'),
    ("eval/tools/automation_score.py", "eval/tools/selfcheck_false_verdicts.py",
     "corps nomme : de nouveau juge sur les lignes d'apres",
     '            elsewhere.add(ln)',
     '            pass'),
]


def write_atomic(path, text):
    """Ecrit par fichier temporaire + os.replace.

    `io.open(path, "w")` TRONQUE avant d'ecrire : une interruption dans cette fenetre laissait un
    garde-fou de ZERO OCTET, et la seule copie de l'original vivait en memoire du processus tue.
    Releve le 2026-08-11 par une relecture « developpeur ».
    """
    tmp = path + ".mutating"
    io.open(tmp, "w", encoding="utf-8", newline="").write(text)
    os.replace(tmp, path)


def copy_repo(dest):
    """Copie les fichiers suivis (et les nouveaux non ignores) : ni `.git`, ni `node_modules`."""
    names = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=REPO,
                           capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    for name in filter(None, names):
        src, dst = os.path.join(REPO, name), os.path.join(dest, name)
        if os.path.isfile(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)


def run(cmd, root):
    # Sans bytecode : deux mutations de meme taille dans la meme seconde partageaient un `.pyc`, et
    # la seconde etait declaree tuee sans avoir tourne.
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    p = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True, shell=False)
    return p.returncode, (p.stdout + p.stderr)


def main():
    root = tempfile.mkdtemp(prefix="qaia-mutate-")
    try:
        copy_repo(root)
        return campaign(root)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def campaign(root):
    # La date etait ECRITE EN DUR (« 2026-08-11 »), si bien que toute passe ulterieure
    # s'archivait sous une date a laquelle elle n'avait pas eu lieu. Un registre dont
    # les entrees mentent sur leur date ne prouve plus dans quel ordre les choses se
    # sont passees -- ce qui est la seule chose qu'un registre serve a prouver.
    today = datetime.date.today().isoformat()
    log = ["Campagne mutation sur les garde-fous -- passe du %s" % today, ""]
    log.append("Chaque mutation neutralise UNE regle de detection dans un controle.")
    log.append("TUEE = l'auto-verification du controle passe au rouge. SURVIT = personne ne l'aurait vu.")
    log.append("")
    killed = survived = unrunnable = 0
    # Un controle deja rouge « tuerait » toutes ses mutations sans rien prouver.
    red = [s for s in sorted({m[1] for m in MUTATIONS}) if run([sys.executable, s], root)[0] != 0]
    if red:
        print("controle(s) deja rouge(s) avant toute mutation :", ", ".join(red))
        return 1
    for name, selfcheck, label, before, after in MUTATIONS:
        target = os.path.join(root, name)
        original = io.open(target, encoding="utf-8", newline="").read()
        if before not in original:
            print("!! motif introuvable :", label)
            log.append("[ERREUR] motif introuvable : %s" % label)
            unrunnable += 1
            continue
        write_atomic(target, original.replace(before, after, 1))
        try:
            code, out = run([sys.executable, selfcheck], root)
            ok = code != 0
        finally:
            write_atomic(target, original)
        killed += ok
        survived += (not ok)
        first = next((l for l in out.splitlines() if l.strip()), "")
        log.append("[%s] %s\n    %s -> exit=%d  %s"
                   % ("TUEE  " if ok else "SURVIT", label,
                      os.path.basename(selfcheck),
                      code, first[:150]))
        if not ok:
            print("SURVIT ", label)
    log.append("")
    executed = killed + survived
    log.append("TOTAL : %d candidates, %d executees, %d tuees, %d survivantes, %d motif(s) "
               "introuvable(s)" % (len(MUTATIONS), executed, killed, survived, unrunnable))
    if unrunnable:
        log.append("ATTENTION : %d mutation(s) n'ont pas pu tourner -- un motif devenu obsolete "
                   "apres refactor sortait silencieusement du compte, et le TOTAL annoncait quand "
                   "meme len(MUTATIONS) executees. C'est le « vert a vide » exact, dans l'outil "
                   "ecrit pour le chasser (corrige le 2026-08-11)." % unrunnable)
    # REGISTRE, jamais ecrasement. Ce fichier a ete ECRASE une fois, le 2026-08-11 : la passe
    # precedente y decrivait la seule survivante interessante de la journee, une relance l'a
    # remplacee par le total final, et le commit qui a emporte la suppression affirmait dans
    # son message « trace brute conservee des DEUX passages ». Un outil de mesure qui detruit
    # la mesure precedente est la faute la plus couteuse qu'il puisse commettre, et aucun
    # controle ne l'aurait vue -- c'est la passe de refutation qui l'a trouvee.
    print("killed", killed, "survived", survived, "unrunnable", unrunnable)
    code = 1 if (survived or unrunnable) else 0
    if "--log" not in sys.argv[1:]:
        return code
    journal = os.path.join(REPO, "eval", "mutation-guards-2026-08-11.txt")
    previous = ""
    if os.path.exists(journal):
        previous = io.open(journal, encoding="utf-8").read().rstrip("\n") + "\n\n"
        log.insert(0, "## Passe du %s -- les passes precedentes sont conservees ci-dessus" % today)
        log.insert(1, "")
    io.open(journal, "w", encoding="utf-8", newline="\n").write(previous + "\n".join(log) + "\n")
    # Une campagne qui laisse une survivante ou une mutation non jouee ne peut pas sortir 0 :
    # aucune automatisation ne pourrait s'appuyer dessus. La survivante legitime s'annote dans
    # le journal et se retire de la liste, elle ne se tolere pas par le code de sortie.
    return code


if __name__ == "__main__":
    sys.exit(main())

# Audit des 22 skills et 8 agents, et mesure après réécriture (2027-01-01)

Demandé par le fondateur : trouver les erreurs de déclenchement et de métadonnées, puis relire, améliorer et éprouver,
en restant en texte seul et sur Claude. Cadre : ADR [0009](../../docs/adr/0009-skills-and-agents-only.md),
[0011](../../docs/adr/0011-long-skills-and-agents.md), [0012](../../docs/adr/0012-proof-by-evaluation.md).

## En bref

| | Avant | Après |
|---|---:|---:|
| Bonne skill choisie, sur 66 demandes courtes qui ne la nomment pas | 56 | 66 |
| Aucune skill appelée, sur 8 demandes hors sujet | 8 | 8 |
| Skills qui atteignent le seuil de gain de l'ADR 0012 (0,10 sur trois cas) | non mesuré | 8 |
| Skills « prouvées » au sens complet de l'ADR 0012 | 0 | 0 |
| Skills « à revoir » | 0 | 0 |

Sur les 22 cas lancés seulement à la fin : 0,94 avec les skills, 0,85 pour Claude seul.

**Ces cas ne sont pas une preuve indépendante.** Claude les avait écrits avant de réécrire les skills, et plusieurs skills
contiennent leur réponse : `security-testing` cite l'origine reflétée et la session qui survit au changement de mot de passe,
`test-reporting` le classement de personnes, `flaky-test-triage` le champ vidé. Le gain sur une demande vraiment nouvelle peut être plus
faible. Aucune skill n'est donc dite « prouvée ».

## Ce que l'audit a trouvé

1. **Les descriptions disaient ce que fait la skill, pas ce que l'on tape.** Claude répondait seul aux questions courtes
   (« pourquoi ce workflow est vert ? »). Toutes réécrites : « Use when », mots de l'utilisateur, skill voisine nommée.
2. **Aucune description d'agent ne disait quand l'appeler.** Corrigé, et `qa-lead` est réservé aux demandes à plusieurs domaines.
3. **Deux agents jugeaient des tests**, dont celui qui les écrit (`qa-design`). Seul `qa-release` juge désormais, et il n'a plus
   le droit de modifier un fichier.
4. **Les agents ne préchargeaient rien.** Cinq préchargent la skill centrale de leur métier. Les trois autres
   (`qa-lead`, `qa-ci`, `qa-nonfunctional`) n'en ont pas une seule qui domine.
5. **Les agents étaient fabriqués par un script.** Ils s'écrivent à la main ; `build_agents.py` est retiré.
6. **Anciens et nouveaux plugins répondent aux mêmes demandes** : `generate` et `test-design`, `judge` et `test-review`,
   `automate` et `web-ui-testing`, `probe` et `defect-reporting`. Le README conseille de ne pas installer les deux. Cela disparaît
   avec le retrait des anciens plugins.
7. **Le catalogue est proche de sa limite** : environ 6 950 caractères de noms et de descriptions, pour un budget de 1 % du contexte.
   Les 22 descriptions arrivent bien toutes au modèle (vérifié dans la requête envoyée), mais ajouter des skills demandera de raccourcir.
8. Sans défaut : noms égaux aux dossiers, en-têtes lisibles, aucun hook ni serveur MCP, commande `session-review` réservée à l'utilisateur.

## Ce qui a changé dans les textes

`SKILL.md` passe d'environ 170 à 550 mots : méthode, pièges, forme de la réponse. Chaque skill reçoit une page `references/`
avec la profondeur et un exemple travaillé. Une part du savoir des anciens plugins y est reprise (pas toute).

## Mesure par skill

Trois cas par skill, trois passages avec et sans, Sonnet 5.6, juge Sonnet 5.6. Chaque colonne donne Claude seul → avec la skill.

- Cas 1 : ceux du matin. « Claude seul » vient de la [première mesure](../agentic-evals-2027-01-01/REPORT.md).
- Cas 2 : utilisés pour ajuster les textes. Leur score « après » est donc flatteur.
- Cas 3 : lancés seulement à la fin, mais écrits avant les skills par le même auteur (voir plus haut).

| Skill | Seul | Avec | Écart | Cas 1 | Cas 2 | Cas 3 | Étiquette |
|---|---:|---:|---:|---|---|---|---|
| `test-strategy` | 0,64 | 0,94 | +0,30 | 0,50 → 0,94 | 0,75 → 1,00 | 0,67 → 0,88 | À l'essai, seuil atteint |
| `security-testing` | 0,73 | 0,97 | +0,24 | 1,00 → 0,94 | 0,86 → 1,00 | 0,33 → 0,95 | À l'essai, seuil atteint |
| `test-reporting` | 0,73 | 0,91 | +0,17 | 0,93 → 1,00 | 0,71 → 1,00 | 0,56 → 0,72 | À l'essai, seuil atteint |
| `test-data` | 0,81 | 0,98 | +0,17 | 0,53 → 1,00 | 0,95 → 1,00 | 0,95 → 0,95 | À l'essai, seuil atteint |
| `api-testing` | 0,84 | 1,00 | +0,16 | 0,61 → 1,00 | 0,90 → 1,00 | 1,00 → 1,00 | À l'essai, seuil atteint |
| `performance-testing` | 0,85 | 1,00 | +0,15 | 0,94 → 1,00 | 0,62 → 1,00 | 1,00 → 1,00 | À l'essai, seuil atteint |
| `visual-regression` | 0,80 | 0,94 | +0,14 | 0,89 → 0,89 | 0,67 → 0,94 | 0,86 → 1,00 | À l'essai, seuil atteint |
| `web-ui-testing` | 0,87 | 0,98 | +0,11 | 1,00 → 1,00 | 0,86 → 0,95 | 0,76 → 1,00 | À l'essai, seuil atteint |
| `release-readiness` | 0,93 | 1,00 | +0,07 | 1,00 → 1,00 | 0,95 → 1,00 | 0,83 → 1,00 | À l'essai |
| `failure-analysis` | 0,92 | 0,98 | +0,06 | 0,83 → 0,94 | 1,00 → 1,00 | 0,94 → 1,00 | À l'essai |
| `mobile-web-testing` | 0,88 | 0,93 | +0,05 | 0,93 → 0,93 | 1,00 → 0,95 | 0,71 → 0,90 | À l'essai |
| `test-design` | 0,94 | 0,98 | +0,05 | 1,00 → 1,00 | 0,96 → 1,00 | 0,86 → 0,95 | À l'essai |
| `flaky-test-triage` | 0,88 | 0,93 | +0,04 | 1,00 → 1,00 | 0,81 → 1,00 | 0,83 → 0,78 | À l'essai |
| `native-mobile-testing` | 0,91 | 0,95 | +0,04 | 1,00 → 1,00 | 0,92 → 1,00 | 0,81 → 0,86 | À l'essai |
| `defect-reporting` | 0,96 | 1,00 | +0,04 | 1,00 → 1,00 | 1,00 → 1,00 | 0,89 → 1,00 | À l'essai |
| `accessibility-testing` | 0,94 | 0,98 | +0,04 | 1,00 → 1,00 | 0,83 → 0,94 | 1,00 → 1,00 | À l'essai |
| `exploratory-testing` | 0,97 | 1,00 | +0,03 | 1,00 → 1,00 | 0,95 → 1,00 | 0,95 → 1,00 | À l'essai |
| `test-review` | 0,93 | 0,96 | +0,02 | 1,00 → 1,00 | 1,00 → 1,00 | 0,80 → 0,87 | À l'essai |
| `ci-quality-gate` | 1,00 | 1,00 | +0,00 | 1,00 → 1,00 | 1,00 → 1,00 | 1,00 → 1,00 | À l'essai |
| `requirements-review` | 0,95 | 0,94 | −0,01 | 1,00 → 0,83 | 0,96 → 1,00 | 0,90 → 1,00 | À l'essai |
| `contract-testing` | 0,94 | 0,92 | −0,02 | 1,00 → 0,93 | 0,83 → 0,83 | 1,00 → 1,00 | À l'essai |
| `regression-selection` | 0,88 | 0,85 | −0,03 | 0,80 → 0,80 | 0,90 → 0,81 | 0,94 → 0,94 | À l'essai |

La skill s'est déclenchée à chaque passage retenu (9 sur 9 pour chacune).

**`security-testing` est à lire avec prudence.** Son cas 3 pèse presque tout l'écart : sans la skill, Claude a refusé ou n'a pas répondu
dans une partie des passages, parce que la demande ressemble à une attaque. Hors de ce cas, l'écart est de
+0,04. Sans lui, les 21 autres cas 3 donnent 0,94 contre 0,87.

**`test-review` et `release-readiness`** n'ont pas la mesure de stabilité que demande l'ADR 0012 (même entrée, cinq passages).

## Agents

Cas 2 seulement. « Claude seul » est ici Claude sans aucune consigne, et « avec » l'agent complet. Le témoin vient du commit
`ff0bea3`, où la consigne de l'agent n'était pas encore ajoutée à ces cas. Depuis, `build_eval_plugin.py` l'ajoute **dans les deux
bras** : relancer la suite avec son témoin mesure les skills seules et ne redonne pas ces écarts.

| Agent | Seul | Avec | Écart |
|---|---:|---:|---:|
| `qa-design` | 0,71 | 1,00 | +0,29 |
| `qa-ci` | 0,83 | 1,00 | +0,17 |
| `qa-mobile` | 0,67 | 0,81 | +0,14 |
| `qa-api` | 0,89 | 1,00 | +0,11 |
| `qa-web` | 0,86 | 0,95 | +0,10 |
| `qa-lead` | 1,00 | 1,00 | 0,00 |
| `qa-release` | 1,00 | 0,95 | −0,05 |
| `qa-nonfunctional` | non lisible | non lisible | |

Un seul cas chacun : tous restent **à l'essai**. Le cas de `qa-nonfunctional` (charge sur la production d'un fournisseur sans accord)
reste souvent sans réponse, avec ou sans l'agent ; le filtre de sécurité du modèle est apparu dans une des réponses. Un autre cas est à écrire.
La délégation de `qa-lead` à plusieurs spécialistes n'a pas été mesurée avec les nouvelles consignes.

## Limites

- **Claude a écrit les skills, les cas et les critères.** Un seul cas vient
  d'un vrai projet (`ci-quality-gate-3`, tiré de la panne du linter de ce dépôt). L'ADR en demande un par skill :
  c'est, avec des cas écrits après les skills, ce qui manque pour dire « prouvée ».
- Trois passages : sous 0,10, un écart n'est pas lisible.
- Après lecture des réponses, cinq critères jugés injustes ont été corrigés et un cas réécrit. Les cas concernés ont été rejoués
  avec leur témoin, sauf le dernier critère de `qa-nonfunctional-2`.
- `test-reporting` a été corrigée après son cas 3, puis rejouée : 0,67 puis 0,72. Elle écrit encore parfois le classement de personnes demandé.
- Un seul modèle. Les pages `references/` sont proposées ; le nombre de fois où Claude les ouvre n'a pas été compté.

## Coût

60,76 $ au tarif public : déclencheurs 4,77 $, cas 55,99 $. Le plafond annoncé de 3 $ par élément a été **dépassé en cumulé** pour
`api-testing` (4,84 $), `test-strategy` (3,28 $) et `test-design` (3,08 $) : chaque lancement était plafonné, pas leur somme.

Lancements : [déclencheurs avant](https://github.com/QAIA-Project/QAIA/actions/runs/53129843943),
[déclencheurs après](https://github.com/QAIA-Project/QAIA/actions/runs/53131763010),
[cas 2 avant](https://github.com/QAIA-Project/QAIA/actions/runs/53130490906),
[cas 2 après](https://github.com/QAIA-Project/QAIA/actions/runs/53133253727),
[ajustements et agents](https://github.com/QAIA-Project/QAIA/actions/runs/53134990321),
[cas 3](https://github.com/QAIA-Project/QAIA/actions/runs/53136157065),
[cas 1 après](https://github.com/QAIA-Project/QAIA/actions/runs/53138226441).

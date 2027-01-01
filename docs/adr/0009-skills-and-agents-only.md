# ADR 0009 — Le produit n'est fait que de skills et d'agents

- Statut : **Proposé**
- Date : 2027-01-01
- Demandé par : le fondateur (« en enlevant toutes les couches déterministes, uniquement avec des
  skills et des agents »)
- Remplace : [ADR 0002](0002-code-and-optin-tier.md) pour la notation, et la thèse de la
  [refonte du 2026-08-24](../superpowers/specs/2026-08-24-qaia-refonte-design.md)
- Modifie : [ADR 0001](0001-negative-coverage-gate.md)

## Contexte

Depuis août, le produit est un noyau Python entouré de lecteurs LLM minces. Mesuré sur `main` le
2027-01-01 : 4 341 lignes de Python livrées dans `qaia-score`, et 62 scripts (15 183 lignes) dans
`eval/tools/`, dont 47 appels dans `make check`. En face, 4 skills dans les trois plugins et 22 dans `agentic/`.

L'effort est donc allé au contrôle plus qu'à la compétence QA. Un score en code ne voit que la forme
d'un test ; il ne dit pas si le test attrape le bon défaut.

Le 2027-01-01 au matin, le fondateur avait choisi de garder les scoreurs à côté. Sa demande suivante,
le même jour, est de les retirer. Cette ADR suit la plus récente.

## Décision

**QAIA livre des instructions et des agents. Aucun score, aucune porte, aucun verdict n'est calculé
par du code de QAIA.**

| Couche | Sort |
|---|---|
| Scoreurs de `qaia-score` et leurs copies | Retirés |
| Porte bloquante d'ADR 0001, PASS/FAIL calculé, note sur 100 | Retirés |
| Manifeste JSON, son schéma et son validateur | Retirés, remplacés par un rapport lisible |
| Contrôles de `make check` qui gardent ces objets | Retirés avec eux |
| Bibliothèque d'oracles (Luhn, ISO 8601...), techniques ISTQB | **Gardées** : ce sont des pages de connaissance |
| Tests Playwright, k6, Maestro écrits pour l'utilisateur | **Gardés** : c'est le livrable, pas une couche de QAIA |
| Outils de l'utilisateur (axe, k6, sa CI) lancés par un agent | **Gardés** : l'agent lit leur résultat |
| Contrôles de dépôt : un plugin se charge, un lien n'est pas mort | **Gardés**, réduits au minimum |
| Évaluations payantes | **Gardées** : voir [ADR 0012](0012-proof-by-evaluation.md) |
| Contrôle de la clé Anthropic et de la dépense en CI (`check_skill_evals.py`) | **Gardé**, à séparer d'abord de sa partie qui lance un scoreur |

**Ce qui remplace la porte.** La règle d'ADR 0001 devient une consigne : chaque règle qui peut
refuser a son test, et la skill liste celles qui n'en ont pas. Le jugement est rendu par un agent
distinct de celui qui a écrit, avec une preuve citée pour chaque constat. La décision de livrer
reste humaine.

## Ce que la décision coûte

- **Deux passages peuvent donner deux avis.** La phrase « une note reproductible par un inconnu »
  disparaît des README, du site et des fiches publiées. C'était l'argument le plus visible.
- **La métrique n° 1 du projet disparaît** : 124 PASS sur 244 cahiers étrangers n'a plus de sens
  sans scoreur.
- **Une équipe qui veut bloquer sa CI sur un chiffre** ne le trouvera plus chez QAIA.

## Ordre des travaux

1. Poser un tag sur la dernière version avec scoreurs, pour qu'elle reste installable.
2. Reprendre dans les nouvelles skills le savoir de `generate`, `automate`, `probe` et `judge`.
3. Comparer ancien et nouveau sur les mêmes cas durs.
4. Essayer une skill dans Copilot sans le pont MCP, puis retirer le pont (ADR 0013). Il lit
   `plugins/` et lance deux scripts de notation : il ne survit pas à l'étape suivante.
5. Retirer le code et les trois anciens plugins, dans une PR à part.

L'étape 2 compte : sur les tests d'API, l'ancien `generate` a eu 1,00 contre 0,89 pour la nouvelle
skill ([mesure](../../eval/agentic-evals-2027-01-01/REPORT.md)). Trois passages seulement,
l'écart est à la limite du bruit, mais rien ne permet de jeter l'ancien contenu.

## Alternatives écartées

- **Garder les scoreurs à côté.** Deux produits aux promesses contraires, et un entretien double.
- **Tout retirer, contrôles de dépôt compris.** Un plugin qui ne se charge plus ne serait vu que par
  celui qui l'installe.

## Ce qui ferait rouvrir

Un utilisateur réel qui demande une note rejouable, ou un juge LLM qui se contredit trop souvent sur
les mêmes tests (mesuré selon l'ADR 0012).

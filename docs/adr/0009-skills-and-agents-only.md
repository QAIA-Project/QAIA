# ADR 0009 — Le produit n'est fait que de skills et d'agents

- Statut : **Accepté** (fondateur, 2027-01-01)
- Date : 2027-01-01
- Demandé par : le fondateur (« en enlevant toutes les couches déterministes, uniquement avec des
  skills et des agents », puis « uniquement du texte, afin de se décharger de toute maintenance
  technique »)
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
par du code de QAIA. Ce que le projet entretient est du texte.**

| Couche | Sort |
|---|---|
| Scoreurs de `qaia-score` et leurs copies | Retirés |
| Porte bloquante d'ADR 0001, PASS/FAIL calculé, note sur 100 | Retirés |
| Manifeste JSON, son schéma et son validateur | Retirés, remplacés par un rapport lisible |
| Contrôles de `make check` qui gardent ces objets | Retirés avec eux |
| Bibliothèque d'oracles (Luhn, ISO 8601...), techniques ISTQB | **Gardées** : ce sont des pages de connaissance |
| Tests Playwright, k6, Maestro écrits pour l'utilisateur | **Gardés** : c'est le livrable, pas une couche de QAIA |
| Outils de l'utilisateur (axe, k6, sa CI) lancés par un agent | **Gardés** : l'agent lit leur résultat |
| Scripts de contrôle du dépôt (`eval/tools/`, `make check`) | Retirés. `claude plugin validate`, entretenu par Anthropic, vérifie que le plugin se charge |
| Évaluations payantes | **Gardées** : voir [ADR 0012](0012-proof-by-evaluation.md) |
| Protection de la clé Anthropic en CI (`check_skill_evals.py`) | Remplacée **avant** son retrait par un environnement GitHub à approbation obligatoire |
| Démos et leurs applications | Gardées seulement si elles servent de cas d'évaluation |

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
4. Mettre la clé Anthropic derrière un environnement GitHub à approbation obligatoire.
5. Retirer le code, le pont MCP (il dépend des scoreurs) et les trois anciens plugins, dans une PR
   à part.

L'étape 2 compte : sur les tests d'API, l'ancien `generate` a eu 1,00 contre 0,89 pour la nouvelle
skill ([mesure](../../eval/agentic-evals-2027-01-01/REPORT.md)). Trois passages seulement,
l'écart est à la limite du bruit, mais rien ne permet de jeter l'ancien contenu.

## Alternatives écartées

- **Garder les scoreurs à côté.** Deux produits aux promesses contraires, et un entretien double.
- **Garder une partie des contrôles du dépôt.** Un lien mort ou un chiffre périmé ne sera plus vu
  automatiquement, c'est vrai. Mais ces scripts sont la maintenance technique à supprimer ; la
  relecture du texte prend le relais.

## Ce qui ferait rouvrir

Un utilisateur réel qui demande une note rejouable, ou un juge LLM qui se contredit trop souvent sur
les mêmes tests (mesuré selon l'ADR 0012).

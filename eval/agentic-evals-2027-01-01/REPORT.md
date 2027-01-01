# Skills et agents de `agentic/` : mesure du 2027-01-01

`claude plugin eval`, Claude Code 2.1.358, Sonnet 5.6, trois passages avec et sans le plugin. Données
simulées, critères écrits avant la mesure. La note est la part des critères réussis. Lancements :
[comparaison](https://github.com/QAIA-Project/QAIA/actions/runs/53115728588),
[cas durs](https://github.com/QAIA-Project/QAIA/actions/runs/53115771288),
[responsable QA](https://github.com/QAIA-Project/QAIA/actions/runs/53117021968).

## Ancien (`plugins/`) contre nouveau (`agentic/`)

| Tâche | Ancienne skill | Ancien | Nouveau | Claude seul |
|---|---|---:|---:|---:|
| Tests d'API | `generate` | 1,00 | 0,89 | 0,61 |
| Automatisation web | `automate` | 0,78 | 0,94 | 0,78 |
| Rapport d'anomalie | `probe` (jamais déclenchée) | 1,00 | 0,94 | 1,00 |
| Cas de test | `generate` | 1,00 | 1,00 | 1,00 |
| Revue de tests | `judge` | 1,00 | 1,00 | 1,00 |

Les deux dernières tâches ne départagent rien, la troisième mesure Claude seul.

## Cas durs

Un critère par défaut caché, des critères pièges contre les fausses alertes, juge Sonnet 5.6.

| Groupe | Nombre | Avec | Sans | Écart |
|---|---:|---:|---:|---:|
| Skills, toutes | 22 | 0.93 | 0.91 | +0.02 |
| Skills déclenchées 3 fois sur 3 | 15 | 0.93 | 0.87 | +0.06 |
| Skills pas toujours déclenchées | 7 | 0.94 | 0.98 | -0.04 |
| Agents spécialistes | 7 | 0.95 | 0.91 | +0.04 |

| Élément | Avec | Sans | Écart | Skill déclenchée |
|---|---:|---:|---:|---:|
| `test-strategy` | 0.89 | 0.50 | +0.39 | 3/3 |
| `api-testing` | 0.89 | 0.61 | +0.28 | 3/3 |
| `test-data` | 0.67 | 0.53 | +0.14 | 3/3 |
| `agent-qa-release` | 0.93 | 0.80 | +0.13 | - |
| `agent-qa-ci` | 1.00 | 0.87 | +0.13 | - |
| `visual-regression` | 1.00 | 0.89 | +0.11 | 3/3 |
| `regression-selection` | 0.87 | 0.80 | +0.07 | 3/3 |
| `test-reporting` | 1.00 | 0.93 | +0.07 | 2/3 |
| `agent-qa-api` | 0.93 | 0.87 | +0.06 | - |
| `failure-analysis` | 0.89 | 0.83 | +0.06 | 3/3 |
| `agent-qa-nonfunctional` | 0.94 | 0.89 | +0.05 | - |
| `accessibility-testing` | 1.00 | 1.00 | +0.00 | 3/3 |
| `test-review` | 1.00 | 1.00 | +0.00 | 3/3 |
| `defect-reporting` | 1.00 | 1.00 | +0.00 | 3/3 |
| `native-mobile-testing` | 1.00 | 1.00 | +0.00 | 0/3 |
| `agent-qa-web` | 1.00 | 1.00 | +0.00 | - |
| `exploratory-testing` | 1.00 | 1.00 | +0.00 | 3/3 |
| `agent-qa-design` | 0.94 | 0.94 | +0.00 | - |
| `test-design` | 1.00 | 1.00 | +0.00 | 3/3 |
| `ci-quality-gate` | 1.00 | 1.00 | +0.00 | 0/3 |
| `flaky-test-triage` | 1.00 | 1.00 | +0.00 | 3/3 |
| `release-readiness` | 1.00 | 1.00 | +0.00 | 3/3 |
| `performance-testing` | 0.89 | 0.94 | -0.05 | 3/3 |
| `mobile-web-testing` | 0.87 | 0.93 | -0.06 | 1/3 |
| `security-testing` | 0.94 | 1.00 | -0.06 | 0/3 |
| `agent-qa-mobile` | 0.94 | 1.00 | -0.06 | - |
| `contract-testing` | 0.87 | 1.00 | -0.13 | 1/3 |
| `web-ui-testing` | 0.87 | 1.00 | -0.13 | 1/3 |
| `requirements-review` | 0.83 | 1.00 | -0.17 | 3/3 |

`agent-qa-lead` est à part : le plafond de 1 $ a coupé le bras sans le plugin après un passage.
Avec le plugin, sur trois passages, il réussit 16 critères sur 18. Aucune comparaison n'en est tirée.

## Ce qu'il faut retenir

1. **L'apport est net sur peu de tâches** : stratégie de test, tests d'API, et dans une moindre mesure les
   données de test, l'analyse de CI et l'avis de livraison.
2. **Plusieurs skills ne se déclenchent pas** (colonne de droite). Leur ligne mesure alors Claude seul,
   au bruit près. C'est la première chose à corriger : leurs descriptions.
3. **Beaucoup de cas restent au plafond** même durcis : ils ne prouvent ni apport ni défaut.
4. L'ancien `generate` fait un peu mieux que la nouvelle skill d'API, de deux passages de critère sur 18.

## Limites

- Trois passages : un passage sur un critère pèse environ 0,06. Un écart sous 0,10 n'est pas lisible.
- Un seul cas par élément, écrit par Claude, qui a aussi écrit les skills.
- Les agents sont mesurés dans Claude Code avec leur consigne dans les deux bras : l'écart ne mesure que
  l'apport des skills et des sous-agents, pas celui de la consigne. Rien n'a tourné dans kagent.
- Après la mesure, la liste des skills de chaque agent a été ajoutée à sa consigne : non mesuré.
- Les cas faciles du premier lancement (restés dans l'historique Git) plafonnaient et ont été remplacés.

## Coût

Environ 28 $ au tarif public, dont 8,07 $ pour la comparaison et 17,24 $ pour les cas durs, plus les
passages interrompus à l'arrêt du lancement facile. Aucune skill ni aucun agent n'a dépassé 3 $ en cumulé.

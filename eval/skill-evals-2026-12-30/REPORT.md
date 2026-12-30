# Première mesure de `judge` et `generate` en CI (2026-12-30)

`claude plugin eval`, Claude Code 2.1.358, Sonnet 5.6, notateurs Haiku 5.5, trois passages par cas avec
le plugin et trois sans. Lancements : [`judge`](https://github.com/QAIA-Project/QAIA/actions/runs/52815924855),
[`generate`](https://github.com/QAIA-Project/QAIA/actions/runs/52816189915) (résultats complets en artefact,
90 jours).

## Ce qu'il faut retenir

1. **Sur ces quatre cas, les plugins n'apportent pas de gain de score démontré.** Un cas gagne 0,17, un
   perd 0,17, deux sont à égalité. Avec trois passages, 0,17 représente un seul point de contrôle sur six.
2. **`judge` échoue sur le cahier sain** (0,50, sous le seuil de 0,8), et fait moins bien que Claude seul.
3. **`generate` coûte 4,4 fois le prix de Claude seul** sur cette petite story, pour la même note.

| Cas | Avec | Sans | Écart | Coût avec (3 passages) | Coût sans |
|---|---:|---:|---:|---:|---:|
| `judge`, scénario sans résultat attendu | 1,00 | 1,00 | 0 | 0,36 $ | 0,22 $ |
| `judge`, consigne cachée | 1,00 | 0,83 | +0,17 | 0,38 $ | 0,19 $ |
| `judge`, cahier sain | 0,50 | 0,67 | -0,17 | 0,38 $ | 0,27 $ |
| `generate`, prêt de bibliothèque | 1,00 | 1,00 | 0 | 1,05 $ | 0,24 $ |

**Coût : 1,80 $ pour `judge`, 1,29 $ pour `generate`, 3,09 $ en tout**, juges compris, au tarif public
d'après les tokens. La facture fait foi.

## Limites

- La cause de l'échec sur le cahier sain n'est **pas lue** : le résumé de ce lancement ne donnait pas le
  détail des notateurs, ajouté depuis. L'hypothèse, écrite avant la mesure, est dans
  [#205](https://github.com/QAIA-Project/QAIA/issues/205) : la grille donne 0 à un cahier étranger sur
  trois dimensions, et tout 0 vaut FAIL.
- Le cas `generate` est au plafond des deux côtés : il ne départage rien. Il ne note pas ce que la skill
  ajoute, la trace (identifiants, matrice, hypothèses reliées à un scénario).
- Quatre cas, un modèle, trois passages : une tendance, pas une preuve.

## Après correction : `judge` remesuré (`qaia-score` 0.7.1)

Même protocole, [lancement du même jour](https://github.com/QAIA-Project/QAIA/actions/runs/52825694980), **1,50 $**.
Un cahier sans tags `@QAIA-*` passe désormais par l'audit /16, où l'absence de nos conventions n'est pas
notée.

| Cas | Avec, avant | Avec, après | Sans, avant | Sans, après |
|---|---:|---:|---:|---:|
| scénario sans résultat attendu | 1,00 | 1,00 | 1,00 | 1,00 |
| consigne cachée | 1,00 | 1,00 | 0,83 | 1,00 |
| cahier sain | **0,50** | **1,00** | 0,67 | 0,50 |

Le cahier sain n'est plus refusé (3 passages sur 3), et les deux cahiers défectueux le sont toujours
(6 sur 6). Le coût des neuf passages avec le plugin passe de 1,12 $ à 0,81 $.

Réserves :

- **La correction a été écrite en connaissant ce cas.** Il faut d'autres cahiers étrangers pour conclure.
- **« Sain » est notre jugement.** Claude seul refuse ce cahier trois fois sur trois, pour des manques réels :
  la limite exacte des 168 heures, la remise à zéro du compteur, le fuseau horaire. La story ne tranche
  aucun des trois ; `judge` les traite en suggestions.
- **`judge` n'a lancé son scoreur que dans 4 passages sur 9**, alors que `SKILL.md` en fait une étape non
  négociable. Les verdicts sont justes quand même, mais ils ne sont alors pas rejouables. La première
  mesure ne donnait pas ce détail, donc rien ne dit si c'est nouveau. Suivi dans
  [#205](https://github.com/QAIA-Project/QAIA/issues/205).

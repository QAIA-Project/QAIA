# Attentes fixes : proportion ou déduction plafonnée ? (#123)

**Date** 2026-12-30 · [#123](https://github.com/QAIA-Project/QAIA/issues/123) · **Choix : la
proportion livrée reste.** Le barème ne change pas.

## Mesure

Sept suites Playwright que QAIA n'a pas écrites, clonées à leur dernier commit du jour, profil
`universal`. « Sans » : la note si les attentes fixes ne pesaient rien. « Déduction » : 2 points par
attente, 20 au plus, retirés de « Sans ».

| Suite | commit | tests | attentes | tests touchés | sans | **proportion** | déduction |
|---|---|---:|---:|---:|---:|---:|---:|
| `realworld-apps/realworld` | `4248dbe` | 129 | 9 | 8 | 100 | **98,0** | 82 |
| `solidcouch/solidcouch` | `0844da2` | 63 | 9 | 13 | 86,9 | **85,3** | 68,9 |
| `vnglst/koenvangilst.nl` | `626dc7d` | 90 | 4 | 4 | 76,6 | **80,7** | 68,6 |
| `mxfng/drumhaus` | `778deba` | 29 | 0 | 0 | 96,2 | **97,0** | 96,2 |
| `dbcls/sparqlist` | `1f5cd4c` | 7 | 0 | 0 | 87,2 | **89,9** | 87,2 |
| `COVESA/ifex-viewer` | `8dd7bb4` | 12 | 0 | 0 | 98,4 | **98,7** | 98,4 |
| `accordproject/template-playground` | `c94e36f` | 31 | 0 | 0 | 81,8 | **85,7** | 81,8 |

(« Sans » est recalculée depuis des notes arrondies au dixième.)

## Ce que sont ces 22 attentes, lues une par une

- **8 prouvent une absence** : `realworld` attend 1 à 1,5 s puis vérifie qu'aucune charge XSS ne
  s'est exécutée (six attentes de `xss-security.spec.ts`), `vnglst` attend puis vérifie que la mise
  en page n'a pas bougé (deux). Aucune condition n'existe à attendre : le délai est le test.
- **4 sont la même situation répétée** : `onboarding.spec.ts` de `solidcouch`, 100 ms quatre fois
  dans un seul test, avec son motif en commentaire.
- **10** sont des attentes qu'une condition remplacerait probablement.

## Pourquoi la proportion

1. **La déduction facture surtout des attentes légitimes.** Les six de `realworld` coûteraient
   12 points à une suite pour avoir testé le XSS avec soin. Aucun motif de texte ne les distingue
   des autres.
2. **Elle compte des lignes, pas des tests.** Quatre fois 100 ms dans un test coûteraient 8 points,
   une attente de 5 s dans un autre en coûterait 2.
3. **Elle ne dépend pas de la taille.** 8 tests sur 129 et 13 tests sur 63 perdraient la même chose
   (18 points chacun), alors que la seconde suite est trois fois plus touchée.

## Ce que la proportion fait mal

Elle crédite l'absence d'attente : `vnglst` gagne 4 points **en ayant** quatre attentes, parce que
86 tests sur 90 n'en ont pas et que ses autres dimensions sont plus basses. La critique de #123
tient donc : le total ne suffit pas. Chaque attente reste un constat nommé, avec fichier et ligne, et
c'est là qu'un lecteur doit regarder.

Limites : sept suites, dont quatre sans aucune attente ; la lecture des 22 cas est la mienne
(Claude), sans second lecteur.

Rejouer : cloner les dépôts aux commits ci-dessus, puis
`python eval/tools/automation_score.py --tests-dir <suite> --skip-mutation` (`specs/e2e` pour
`realworld`, `e2e` pour les autres).

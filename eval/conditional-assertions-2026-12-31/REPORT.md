# Tests en boucle et assertions sous condition, mesurés sur onze suites tierces (#157, #158)

**Date** 2026-12-31 · `automation_score.py` livré avec `qaia-score` 0.8.0, profil `universal`, piste
statique seule. Suites clonées à leur dernier commit du jour.

| Suite | commit | tests | titres calculés | appels `test(` non lus | assertions toutes sous condition |
|---|---|---:|---:|---:|---:|
| `realworld-apps/realworld` (`specs/e2e`) | `4248dbe` | 129 | 3 | 0 | 0 |
| `solidcouch/solidcouch` (`e2e`) | `0844da2` | **64** (63 avant) | 1 | 0 | 0 |
| `vnglst/koenvangilst.nl` (`e2e`) | `626dc7d` | 90 | 21 | 0 | 0 |
| `mxfng/drumhaus` (`e2e`) | `778deba` | 29 | 0 | 0 | 0 |
| `dbcls/sparqlist` (`e2e`) | `1f5cd4c` | 7 | 0 | 0 | 0 |
| `COVESA/ifex-viewer` (`e2e`) | `8dd7bb4` | 12 | 0 | 0 | 0 |
| `accordproject/template-playground` (`e2e`) | `c94e36f` | 31 | 0 | 0 | 0 |
| `TryGhost/Ghost` (`e2e`) | `91417d9` | 437 | 7 | 0 | 0 |
| `documenso/documenso` (`packages/app-tests`) | `1af8027` | 1 576 | 17 | 0 | 0 |
| `formbricks/formbricks` (`apps/web/playwright`) | `b7bc405` | 177 | 1 | 0 | 0 |
| `freeCodeCamp/freeCodeCamp` (`e2e`) | `08edc91` | 251 | 2 | 0 | 0 |
| **Total** | | **2 803** | **52** | **0** | **0** |

## Lecture

- **#158** : un test réel était invisible (`solidcouch`, `setup.spec.ts:78`, titre `testTitle ?? ...`).
  Sa note passe de 92,0 à 92,1.
- **Corps passé par son nom** : deux tests de `freeCodeCamp` (`certification.spec.ts:57` et `:65`)
  étaient déclarés sans assertion, à tort. Ils sortent du ratio, et la note passe de 93,4 à 93,8. Les
  neuf autres notes ne bougent pas.
- **Les 52 titres calculés** étaient passés tels quels à `--grep`, où ils ne sélectionnaient rien : leurs
  mutations comptaient comme jamais lancées. Elles lancent maintenant toute la suite.
- **#157** : la première version de la règle rendait un constat, faux (`formbricks`,
  `survey-flow.spec.ts:19` : le test n'a pas d'assertion à lui, celles d'une fonction voisine lui étaient
  attribuées). Corrigé, il reste zéro constat. Un second comptage, plus grossier, trouve quatre tests
  dont tout `expect` est dans un `if` ou un `else` ; lus un par un, les quatre vérifient dans chaque
  branche.

## Choix : une note, pas un blocage

Zéro constat veut dire zéro faux positif **et** zéro vrai cas : la précision de la règle n'est pas
mesurée. Bloquer là-dessus serait affirmer ce qu'on n'a pas vu. À revoir sur des suites générées par un
modèle, où ce motif est plus probable.

Limites : la règle ne lit ni une boucle sur une liste vide, ni un `return` avant l'assertion, ni un
ternaire. Aucune piste mutation n'a été lancée sur ces suites.

Rejouer : cloner aux commits ci-dessus, puis
`python eval/tools/automation_score.py --tests-dir <suite> --skip-mutation`.

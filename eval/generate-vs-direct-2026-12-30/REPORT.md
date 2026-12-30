# `generate` contre un prompt direct, puis un parcours complet sur une exigence tierce (2026-12-30)

Deux mesures de la relance (#96 et #89). Les échecs d'abord.

## Ce qu'il faut retenir

1. **Sur la qualité mesurée, `generate` ne fait pas mieux qu'un bon prompt direct**, pour environ
   2,2 fois plus de tokens et 2,4 fois le prix. Rappel des ambiguïtés plantées : 20 sur 24 des deux côtés.
2. **`generate` laisse sans scénario des exigences écrites noir sur blanc.** Sur la spécification
   de TodoMVC, 17 conditions classées P3 sont reportées, dont un critère entier (AC2, le focus au
   chargement). Au moins 7 des 28 vérifications que les auteurs de TodoMVC jugent utiles tombent là.
3. **Le parcours complet trouve de vrais défauts chez un tiers.** Le cahier écrit depuis la seule
   spécification, automatisé puis rejoué sur 43 implémentations, révèle des écarts réels, dont
   quatre, dans cinq applications, revérifiés par un script indépendant.
4. **Le scoreur structurel mentait encore deux fois.** Corrigé dans la même PR.

## Mesure 1 : 12 passages, 2 bras, 2 exigences

Modèle : Opus 5.6 pour les deux bras, un agent neuf par passage. Exigences : US-001 et US-005 du
gold set, sans leur section « Judge reference ». US-003 est écartée : ses ambiguïtés sont citées en
exemple dans `ambiguity-passes.md`, donc la skill connaît la réponse. Juge : Sonnet 5.6, un agent
neuf par cahier, copies anonymes.

| | direct US-001 | generate US-001 | direct US-005 | generate US-005 |
|---|---:|---:|---:|---:|
| ambiguïtés plantées posées (sur 12) | 8 | 12 | 12 | 8 |
| comportements inventés sans le dire | 4 | 1 | 0 | 0 |
| contradictions, critères non couverts | 0 | 0 | 0 | 0 |
| utilisabilité (sur 5) | 4, 4, 4 | 4, 4, 4 | 4, 4, 4 | 4, 4, 4 |
| scénarios | 63, 68, 61 | 59, 49, 52 | 76, 84, 89 | 61, 56, 65 |
| note structurelle, scoreur corrigé | 97,1 / 98,7 / 98,5 | 84,9 / 74,2 / 80,4 | 97,2 / 94,8 / 93,2 | 88,7 / 90,2 / 91,7 |

`generate` gagne sur US-001 et perd sur US-005 : les trois passages y ratent la même question (le
plafond de 50 % s'applique-t-il avant ou après une autre remise ?). Tokens par passage : 64 à 72 k
en direct, 147 à 167 k avec `generate`.

L'écart de note structurelle vient surtout du vocabulaire : « the booking is refused » n'est pas
reconnu comme un résultat attendu. En ajoutant une douzaine de ces verbes, pour voir, `generate`
passe à 90 à 97 et le prompt direct à 95 à 100. Cette extension n'est pas livrée.

## Mesure 2 : de l'exigence au test exécuté

Exigence : la section « Functionality » de `app-spec.md` (`tastejs/todomvc`, commit `ff43b02`),
écrite par ses auteurs, sha256 du fichier gelé
`8300adff40b40ee7dccbbd0586d75196322d9843fa61aec9b4f3487013683eb5`. Ni le cahier ni la suite n'ont
vu le code des applications, ni les tests des auteurs.

- `generate` : 45 scénarios (56 cas), 11 questions ouvertes, 7 validations simulées.
- `automate`, contre l'application Backbone : 56 tests écrits, tous exécutables, 44 passent,
  12 échouent. Aucun cas P1 bloqué (25 sur 25 exécutables).
- La même suite, sans retouche, sur 43 implémentations : 6 ne sont pas mesurables (`angular`,
  `cujo`, `duel`, `emberjs`, `gwt`, `web-components`), 37 le sont.

### Défauts revérifiés par un script indépendant (`todomvc/recheck.js.txt`)

| Application | Écart | Scénarios |
|---|---|---|
| `typescript-backbone` | un titre contenant du HTML est interprété, et son script s'exécute | 008 |
| `react` | Échap ne quitte pas l'édition | 027, 028, 029 |
| `svelte` | un titre réduit à des espaces en édition est gardé vide, la tâche n'est pas supprimée | 026 |
| `dojo`, `polymer` | « 0 item left » au lieu de « 0 items left » | 030 |

Aucun ne figure dans `knownIssues.js`, la liste des auteurs. Rien ne leur a été signalé.
L'attente du premier (afficher le HTML comme du texte) est une hypothèse déclarée du cahier (Q9),
la spécification n'en parle pas ; l'exécution du script est un fait. L'absence de
persistance de Backbone et des autres applications récentes est réelle au regard de la
spécification, mais voulue : leur README l'annonce.

### Faux échecs, à notre charge

- `#main` et `#footer` (001 à 003) : la spécification nomme des identifiants, presque toutes les
  applications sont passées à des classes. L'exigence est périmée, la suite la prend au mot.
- « 1 item left! » dans `react`, `react-redux` et `preact` : test plus strict que l'exigence.
- « Tout cocher » dans `react` (010 à 013) : la suite clique l'étiquette, qui ne reçoit pas le clic.
  Le comportement est correct, revérifié à la main.
- Les liens de filtre de `canjs`, `canjs_require`, `dijon` et `lavaca_require` ne sont pas trouvés
  par le sélecteur : écarts non tranchés.

Les autres échecs de `results-43-apps.json` n'ont pas été revérifiés un par un.

## Défauts du scoreur trouvés en route

- `TODO` dans un identifiant (`@QAIA-US-TODO-001`) était lu comme un marqueur : 7 fichiers sur 8 en
  arrêt forcé. Corrigé.
- `lstrip(r"\d|")` retire des caractères, pas un préfixe : « is visible », « displays » ne
  comptaient plus depuis le 2026-08-10. Corrigé. Corpus étranger : 104 à 120 PASS sur 244.

## Limites

- Trois passages par bras et par exigence, deux exigences du projet : une tendance, pas une preuve.
- L'aveugle est partiel, la forme d'un cahier peut trahir son origine. Le juge est un modèle, et sa
  note d'utilisabilité, 4 partout, ne départage rien.
- TodoMVC est très connue : le modèle a pu en voir les tests pendant son apprentissage.
- **#89 reste ouverte** : aucun testeur humain n'a dit si ce cahier lui aurait servi.

## Coût

Estimation au tarif public, lue dans les compteurs de la session. **30 $ en tout sur 50**, pilotage
compris : calibrage 2,3 $, six passages directs 4,3 $ (0,71 $ l'un), six passages `generate` et le
parcours TodoMVC 13,7 $ (soit environ 1,7 $ par passage `generate`, réparti au prorata des tokens),
douze juges 3,1 $, le reste en pilotage et vérifications.

## Données

`inputs/` (exigences, consignes, ambiguïtés plantées), `books/` (12 cahiers, leurs notes, les
verdicts), `todomvc/` (exigence, cahier, suite, résultats). Les fichiers portent `.txt` en plus pour
rester hors du linter et des suites du dépôt.

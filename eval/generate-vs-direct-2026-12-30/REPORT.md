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

(Le 12 sur 12 de US-001 est gonflé par une fuite trouvée ensuite, voir la mesure 3.)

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

## Mesure 3 : `generate` allégé (`qaia-core` 0.7.0)

Même protocole, même modèle, même juge, copies anonymes. Deux passages par exigence, plus un sur
TodoMVC. Les cahiers sont dans `books/h*`.

| | US-001, avant | US-001, allégé | US-005, avant | US-005, allégé |
|---|---:|---:|---:|---:|
| passages | 3 | 2 | 3 | 2 |
| ambiguïtés plantées posées | 12 sur 12 | 6 sur 8 | 8 sur 12 | 8 sur 8 |
| comportements inventés sans le dire | 1 | 0 | 0 | 0 |
| contradictions, critères non couverts | 0 | 0 | 0 | 0 |
| utilisabilité (sur 5) | 4, 4, 4 | 4, 4 | 4, 4, 4 | 4, 4 |
| scénarios | 59, 49, 52 | 49, 45 | 61, 56, 65 | 55, 55 |
| note structurelle | 84,9 / 74,2 / 80,4 | 79,9 / 91,4 | 88,7 / 90,2 / 91,7 | 90,7 / 91,1 |
| mots écrits par passage | 18 à 22 k | 11 à 12 k | 21 à 31 k | 12 à 13 k |

Tokens par passage : 104 à 119 k, contre 147 à 167 k avant et 64 à 72 k pour le prompt direct.
Les 12, 12, 25, 25 et 39 clauses relevées dans les cinq passages ont toutes une ligne de matrice.
Dans l'ancien parcours TodoMVC, 17 conditions étaient reportées et un critère écrit n'avait aucun
scénario.

Trois réserves :

1. **Le 12 sur 12 d'avant était gonflé.** L'ancienne page `ambiguity-passes.md` citait en exemple
   « an item freed by a cancellation rule re-entering an availability rule inside its cutoff
   window », c'est-à-dire la question A3 de US-001. L'exemple est retiré, et les deux passages
   allégés ratent A3. Sans cette question, l'ancien `generate` pose 9 ambiguïtés sur 9 et le
   nouveau 6 sur 6 : pas de recul démontré, mais pas de preuve que la passe par paires trouve A3
   toute seule. Le prompt direct ne la pose qu'une fois sur trois.
2. **Le 8 sur 8 de US-005 n'est pas une preuve de généralisation.** La consigne « tout montant ou
   pourcentage : sur quelle base, avant ou après quel autre ajustement ? » a été ajoutée après
   avoir vu l'échec sur cette exigence. Il faut une exigence neuve pour conclure.
3. Quatre passages notés, un seul modèle. `generate` reste plus cher qu'un prompt direct, pour un
   résultat jugé équivalent ; ce qu'il ajoute est la trace, pas les scénarios.

# site-qa — QAIA appliquée au site de QAIA

Le parcours complet, exécuté sur notre propre vitrine : une user story, huit critères
d'acceptation, dix-sept conditions réparties sur **deux niveaux**, un cahier Gherkin, sa
projection en langage naturel, une suite Playwright à deux projets, et **un défaut réel trouvé
au premier passage**.

## Pourquoi ce dossier n'est pas dans `site/`

`.github/workflows/pages.yml` copie **tout** `site/` vers la racine publiée. Y déposer un
`node_modules` de test aurait publié des milliers de fichiers tiers sans que personne ne le
décide. Les artefacts QA vivent donc à côté, et `site/` reste exactement ce qui est en ligne.

## Ce qui a été trouvé

| | |
|---|---|
| Premier passage | **26 tests, 1 échec** — `evidence/junit-run-1-red.xml` |
| Le défaut | `/walkthrough.html`, **la page la plus persuasive du site**, ne portait le statut pré-alpha nulle part. Les deux autres pages, oui. |
| Après correction | **26 tests, 0 échec** — `evidence/junit-run-2-green.xml` |
| 2026-12-30, 17 tests ajoutés (#136, #138) | **43 tests, 12 échecs** — `evidence/junit-run-3-red.xml` : page d'accueil large de 581 px sur un écran de 375, liens d'en-tête hors de l'écran, blocs de code hors de portée du clavier, extraits « verbatim » modifiés |
| Après correction | **43 tests, 0 échec** — `evidence/junit-run-4-green.xml` |

Rapport complet, avec sa reproduction minimale et l'argumentaire de sévérité :
[`defect-001`](qaia-journey/reports/US-SITE-001/defect-001-walkthrough-omits-pre-alpha.md).

**Le troisième verdict a été vérifié, pas supposé.** `confirm-fix` impose de distinguer *corrigé*,
*toujours ouvert*, et *corrigé mais autre chose a cassé*. Les 25 tests qui passaient avant passent
toujours : la correction n'a rien emporté avec elle. C'est vérifié dans le second JUnit, pas
déduit du fait que le test visé est devenu vert.

**Ce que ce défaut dit du dispositif** : le site avait été relu plusieurs fois, par plusieurs
revues, et personne ne l'avait vu — parce que **personne ne lit trois pages en se demandant ce qui
est vrai sur les trois**. Et le cahier l'a trouvé parce qu'un critère d'acceptation disait
« chaque page ». Ce n'est pas l'outil qui a été malin, c'est l'exigence qui a été écrite.

## Les deux niveaux, décidés à la conception

[ADR 0008](../docs/adr/0008-test-level-is-a-design-property.md) : le niveau est une propriété de
la condition. Ici il se lit sans effort et c'est ce qui le rend démonstratif.

| Niveau | Conditions | Ce que ça vérifie |
|---|---|---|
| `api` (15 cas) | C1-C7 | statuts HTTP, types de contenu, `robots.txt` → `sitemap.xml`, **le sitemap liste exactement l'ensemble publié**, `/demo/` servi depuis la seconde source d'assemblage |
| `e2e` (28 cas) | C8-C17 | première fenêtre, statut pré-alpha sur chaque page, bloc d'installation copiable, ancres de navigation, langue déclarée, titres distincts, largeur à 375 px, axe à 375 et 1280 px, extraits identiques à leur source |

Le projet Playwright `api` est déclaré **sans moteur de navigateur** : aucune de ces promesses ne
change selon le moteur de rendu.

## Le cahier, dans les deux formes

- **Gherkin** : [`landing-and-navigation.feature`](qaia-journey/testbooks/US-SITE-001/landing-and-navigation.feature) · [`published-contract.feature`](qaia-journey/testbooks/US-SITE-001/published-contract.feature) · [`rendering-and-excerpts.feature`](qaia-journey/testbooks/US-SITE-001/rendering-and-excerpts.feature)
- **Langage naturel** : [`testbook.en.md`](qaia-journey/testbooks/US-SITE-001/testbook.en.md) — mêmes 43 cas, `Preconditions / Action / Expected result`, étiquettes en mots, `Scenario Outline` éclatés avec leurs valeurs.

`eval/tools/check_nl_projection.py` compare les deux **étape par étape** : une seule divergence
fait échouer la CI. Le rendu n'est pas une reformulation, c'est une projection contrôlée.

## Le relancer

```bash
cd site-qa/tests && npm install && npx playwright test
```

**En CI, depuis le 2026-11-23 (#108)**, le job `shipped-suites` de `.github/workflows/ci.yml`
assemble le site avec `.github/scripts/assemble-site.sh` — le même script que `pages.yml` utilise
pour publier — puis lance les deux projets avec `SITE_ROOT` pointé sur cet arbre : ce qui est testé
est exactement ce qui est publié.

**En local, sans `SITE_ROOT`**, le serveur (`serve.js`) refait l'assemblage lui-même : `site/` à la
racine, `examples/expense-demo/static-demo/` sous `/demo/`. C'est une duplication de règle, limitée
au poste du développeur ; le scénario `QAIA-US-SITE-001-004` la garde honnête (si les deux
assemblages divergent, le sitemap et l'ensemble servi divergent, et le test le dit).

## Les trois questions ouvertes, non tranchées

1. **« Sans faire défiler » n'a pas de définition.** Défaut sûr : 1280×720. Le scénario qui en
   dépend porte `@low-confidence`.
2. **Quels fichiers comptent comme « points d'entrée publiés » ?** Défaut sûr : les pages HTML de
   premier niveau plus `/demo/` ; `robots.txt`, `sitemap.xml` et `llms.txt` ne s'indexent pas.
3. **Les liens externes.** Hors périmètre **par décision**, pas par oubli : un lien qui répond 403
   à un robot et 200 à un humain est un vrai sujet, pas une case à cocher.

## Ce que cette campagne ne prouve pas

Que le site convertit. Aucun scénario ne mesure si un visiteur installe QAIA après l'avoir lu —
c'est la seule question qui compte pour cette page, et elle demande des visiteurs, pas des tests.

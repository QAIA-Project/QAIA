# ADR 0010 — Tous les domaines de la QA sont dans le périmètre

- Statut : **Accepté** (fondateur, 2027-01-01)
- Date : 2027-01-01
- Remplace : [ADR 0004](0004-test-level-boundary.md), [ADR 0007](0007-scope-delivery-and-maintenance.md),
  et le choix « web d'abord, natif exclu » (D100)
- Modifie : [ADR 0008](0008-test-level-is-a-design-property.md)

## Contexte

Le périmètre a été resserré en août pour une raison : prouver avant d'élargir. L'ADR 0004 exclut le
test unitaire et d'intégration, l'ADR 0007 exclut Discovery, Run et tout sauf Playwright, D100
exclut le mobile natif. La refonte a ensuite supprimé accessibilité, performance, sécurité et visuel.

Le fondateur veut maintenant l'inverse : être excellent sur l'ensemble des domaines. `agentic/`
a déjà franchi ces bornes sans qu'aucune ADR ne l'autorise.

## Décision

**QAIA couvre le travail d'une équipe QA, de l'exigence à la production.**

| Domaine | Aujourd'hui dans `agentic/` | À créer |
|---|---|---|
| Exigences et stratégie | `requirements-review`, `test-strategy` | exigences non fonctionnelles |
| Conception et données | `test-design`, `test-data`, `test-review`, `exploratory-testing` | |
| Composant et intégration | | tests unitaires et d'intégration depuis la règle métier |
| API et contrats | `api-testing`, `contract-testing` | GraphQL, événements |
| Web | `web-ui-testing`, `visual-regression`, `accessibility-testing` | |
| Mobile | `mobile-web-testing`, `native-mobile-testing` | |
| Performance et sécurité | `performance-testing`, `security-testing` | résilience |
| CI et anomalies | `ci-quality-gate`, `failure-analysis`, `flaky-test-triage`, `regression-selection`, `defect-reporting` | |
| Livraison | `release-readiness`, `test-reporting` | |
| Production | | surveillance, incident transformé en test |
| Données et IA | | pipelines de données, applications à base de LLM |
| Langues et messages | | internationalisation, e-mails et notifications |

Trois règles d'ADR antérieures restent, parce qu'elles font la qualité et non la taille :

1. **Le résultat attendu vient de l'exigence, jamais du code testé.** C'est ce qui rend acceptable
   d'ouvrir le niveau unitaire : la skill part de la règle métier. Si seule l'implémentation existe,
   elle le dit et décrit le comportement actuel sans le déclarer correct.
2. **Une exigence absente devient une question**, pas un chiffre inventé.
3. **Le niveau de test se choisit à la conception** (ADR 0008). La liste s'ouvre : composant,
   intégration, contrat, API, interface, mobile, manuel. Une consigne remplace le contrôle.

**L'outil suit le projet de l'utilisateur.** Playwright reste le choix par défaut pour le web quand
rien n'est en place ; une skill n'impose plus de remplacer Cypress, Appium ou pytest.

**Restent exclus :** l'anonymisation de données réelles (D155, on ne sait pas la vérifier), toute
affirmation de conformité réglementaire (D114), et le FinOps.

## Ce que la décision coûte

- L'objection d'août tient toujours : zéro utilisateur et beaucoup de surface non prouvée. La
  réponse est l'étiquette de l'[ADR 0012](0012-proof-by-evaluation.md), pas le silence.
- Plus de skills, c'est aussi plus d'erreurs de choix : 7 des 22 ne se sont pas toujours
  déclenchées à la première mesure.

## Ordre proposé

Approfondir d'abord les 22 existantes, en commençant par celles qui ne se déclenchent pas ou font
moins bien que Claude seul. Les domaines vides viennent ensuite, un par un.

## Alternative écartée

**Dix domaines au maximum, très profonds.** Plus facile à prouver, mais contraire à la demande.
L'ordre proposé en garde l'avantage.

## Ce qui ferait rouvrir

Après deux séries de mesures, un domaine dont aucune skill ne bat Claude seul sort du catalogue.

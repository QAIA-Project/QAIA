# Reprise du savoir des anciennes skills

Étape 2 de l'[ADR 0009](adr/0009-skills-and-agents-only.md), faite le 2027-01-02 (#240). Cette table sert à relire la PR qui
supprimera `qaia-core`, `qaia-playwright` et `qaia-score` : une page sans ligne ici n'a pas été reprise.

**Rien n'est encore supprimé, et rien n'est mesuré.** L'étape 3 (comparer ancien et nouveau sur les mêmes cas) est payante : elle attend
l'accord du fondateur.

Les pages reprises sont réécrites, pas copiées : consignes et pièges gardés, références internes, scores et manifeste enlevés. Les chemins de
droite partent de `agentic/skills/`.

## `generate` (`plugins/qaia-core/skills/generate/`)

| Ancienne page | Où c'est maintenant |
|---|---|
| `references/01-ingesting-a-requirement.md`, `source-fidelity.md`, `connectors/jira.md` | `requirements-review/references/from-source-to-questions.md` |
| `references/02-verifying-the-extraction.md`, `03-understanding-the-need.md`, `ambiguity-passes.md` | La même page |
| `references/01b-ingesting-an-api-spec.md`, `api-steps.md`, `oracles/openapi.md` | `api-testing/references/from-a-specification.md` |
| `references/04-choosing-techniques.md`, `technique-notes.md` | `test-design/SKILL.md`, `techniques.md` et `test-book.md` |
| `references/coverage-expansion.md`, `06-prioritising-by-risk.md`, `git-history-signal.md`, `07-emitting-the-test-book.md`, `emission-lints.md`, `negative-ratio.md` | `test-design/references/test-book.md` |
| Motif « protocole » de `coverage-expansion.md` | `api-testing/references/from-a-specification.md` |
| `references/knowledge-conditions.md` | Règle composée : `from-source-to-questions.md`. Citation des règles de l'équipe : `test-book.md` |
| `references/05-grounded-oracles.md`, `oracles/library.md` | `test-design/references/standards.md` |
| `references/09-exporting.md`, `connectors/xray.md`, `connectors/testrail.md` | `test-design/references/exports.md` |

## `automate` (`plugins/qaia-playwright/skills/automate/`)

| Ancienne page | Où c'est maintenant |
|---|---|
| `SKILL.md`, `references/self-review-lint.md`, `compatibility-selection.md` | `web-ui-testing/references/cases-to-suite.md` |
| `templates/` (GitHub, GitLab, Jenkins) | `ci-quality-gate/references/pipelines.md` : l'essentiel, pas les fichiers complets |

## `probe` (`plugins/qaia-playwright/skills/probe/`)

| Ancienne page | Où c'est maintenant |
|---|---|
| `references/01-probing-a-live-app.md` | `exploratory-testing/references/documented-promises.md` |
| `references/02-replaying-captured-traffic.md` | `api-testing/references/captured-traffic.md` |
| `references/signals.md` | `requirements-review/references/from-source-to-questions.md`, dernière partie |
| `references/defect-report.md`, `evidence-discipline.md`, `tracker-formats.md`, `verified-against-1551.md` | `defect-reporting/SKILL.md`, `evidence.md` et `trackers.md` |

## `judge` (`plugins/qaia-score/skills/judge/`)

| Ancienne page | Où c'est maintenant |
|---|---|
| `SKILL.md`, `references/auditing-a-test-book.md`, `rubric.md`, `scoring-testbook.md`, `scoring-automation.md` | `test-review/references/suites-and-books.md` |
| `references/spec-vs-suite.md` | `api-testing/references/from-a-specification.md`, dernière partie |
| `references/release-gate.md` | `release-readiness/references/evidence-checks.md` |

## Ce qui n'est pas repris, et pourquoi

| Contenu | Raison |
|---|---|
| Scoreurs Python, `structural-pass.md`, notes /100, /20 et /12, seuils chiffrés | Retirés par l'ADR 0009. Les questions que posaient les dimensions sont gardées |
| Manifeste, `OUTPUT-CONTRACT.md`, `08-the-run-manifest.md`, format contrôlé de la version en langage naturel | N'existent que pour être lus par du code |
| Arborescence `.qaia/state/` et ses points d'étape obligatoires | Les agents ont leur `progress.md` ; une skill répond à la taille de la question |
| `decision-trail.md` et les histoires de décisions | Archive du projet, pas un savoir de test |
| Encadrés à recopier mot pour mot | Remplacés par ce qu'ils doivent dire (trois points) |
| Fixtures, exemples et applications piégées | Gardés seulement s'ils servent de cas d'évaluation (ADR 0009) : à trier dans la PR de suppression |

## Corrigé au passage

- IBAN en minuscules ou avec des espaces : une question, plus un refus d'office. Beaucoup de produits le nettoient.
- Heure `24:00` : dépend de l'édition de la norme ISO 8601, donc une question.
- Code 404 pour un objet interdit : seulement quand son existence doit rester cachée, sinon 403.
- Un doute sur l'argent, la santé ou les droits reste ouvert même si une autre story semble y répondre. L'ancien ordre le mettait de côté.
- Export Xray : une ligne tirée d'un plan de scénario porte ses valeurs et le type `Scenario`.
- Un champ `readOnly` obligatoire n'est plus testé comme absent de la requête.

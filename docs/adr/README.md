# Décisions d'architecture

**Revue du 2027-01-01 : proposition, en attente de la validation du fondateur.** Les ADR 0001 à
0008 restent en vigueur et intactes tant que les ADR 0009 à 0013 ne sont pas acceptées.

La trajectoire demandée : des skills, des agents et des commandes, excellents sur tous les domaines
de la QA, sans couche déterministe, et qui peuvent être très longs.

## Ce que deviennent les huit ADR validées

| ADR | Ce qu'elle disait | Verdict proposé | Ce qu'on en garde |
|---|---|---|---|
| [0001](0001-negative-coverage-gate.md) | Une porte bloque si un chemin de refus n'est pas testé | **Modifiée** par [0009](0009-skills-and-agents-only.md) | L'exigence devient une consigne de skill. Le ratio de tests négatifs n'est toujours pas un but. |
| [0002](0002-code-and-optin-tier.md) | Du Python pour noter, les agents à part et après un pilote | **Remplacée** par [0009](0009-skills-and-agents-only.md) et [0013](0013-packaging-and-hosts.md) | Rien ne s'exécute tout seul chez celui qui installe. |
| [0003](0003-mcp-bridge-scoping.md) | Un pont MCP pour Cursor et Copilot | **Remplacée** par [0013](0013-packaging-and-hosts.md) | Le but : servir aussi les autres éditeurs. |
| [0004](0004-test-level-boundary.md) | Jamais sous le niveau système | **Remplacée** par [0010](0010-all-qa-domains.md) | Le résultat attendu vient de l'exigence, jamais du code. |
| [0005](0005-scope-discovery-and-run.md) | Viser Discovery et Run (annulée le jour même) | **Reste annulée**, mais [0010](0010-all-qa-domains.md) reprend son intention | Une exigence déduite est une proposition à arbitrer. |
| [0006](0006-multi-agent-portability.md) | Tourner dans l'agent que l'utilisateur a déjà | **Modifiée** par [0013](0013-packaging-and-hosts.md) : les agents deviennent permis | Tout le reste, dont : ne jamais déclarer un hôte non essayé. |
| [0007](0007-scope-delivery-and-maintenance.md) | Delivery et Maintenance, Playwright seul, pas de FinOps | **Remplacée** par [0010](0010-all-qa-domains.md) | Le doute sur la valeur non prouvée, traité par [0012](0012-proof-by-evaluation.md). |
| [0008](0008-test-level-is-a-design-property.md) | Le niveau de test se décide à la conception, `@e2e` ou `@api` | **Modifiée** par [0010](0010-all-qa-domains.md) | Le principe. La liste s'ouvre, le contrôle automatique part. |

La [refonte du 24 août](../superpowers/specs/2026-08-24-qaia-refonte-design.md) n'est pas une ADR,
mais sa thèse (« le noyau déterministe est le produit ») est l'inverse de cette trajectoire. L'ADR
0009 la remplace aussi.

## Les cinq ADR proposées

| ADR | Décision en une phrase |
|---|---|
| [0009](0009-skills-and-agents-only.md) | Le produit n'est fait que de skills et d'agents : plus aucun score, porte ou contrôle en code. |
| [0010](0010-all-qa-domains.md) | Tous les domaines et tous les niveaux de la QA entrent dans le périmètre. |
| [0011](0011-long-skills-and-agents.md) | Skills et agents peuvent être très longs, découpés pour rester suivis jusqu'au bout. |
| [0012](0012-proof-by-evaluation.md) | Une skill est « prouvée » quand elle fait mieux que Claude seul sur des cas durs. |
| [0013](0013-packaging-and-hosts.md) | Un seul plugin avec skills, commandes et agents, et les mêmes sources pour kagent. |

## Une fois acceptées

Les statuts des huit ADR sont mis à jour, puis les travaux suivent l'ordre de l'ADR 0009. Accepter
ces ADR ne supprime aucun code : chaque suppression a sa propre PR.

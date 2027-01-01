# ADR 0011 — Des skills et des agents très longs, mais suivis jusqu'au bout

- Statut : **Accepté** (fondateur, 2027-01-01)
- Date : 2027-01-01

## Contexte

Les 22 skills d'`agentic/` font 32 ou 33 lignes. Elles disent surtout ce que Claude sait déjà :
0,93 avec, 0,91 sans, en moyenne sur 22 cas durs
([mesure](../../eval/agentic-evals-2027-01-01/REPORT.md)). Le fondateur veut des skills et
des agents « qui peuvent être très très longs ». « Long » est lu ici dans les deux sens : beaucoup
de contenu, et un travail qui dure.

Claude Code pose des limites réelles ([skills](https://code.claude.com/docs/en/skills),
[sous-agents](https://code.claude.com/docs/en/sub-agents), lus le 2027-01-01) :

| Limite | Conséquence |
|---|---|
| `SKILL.md` conseillé sous 500 lignes | Un fichier unique de 3 000 lignes va contre la documentation |
| Après un résumé de conversation, seuls les 5 000 premiers tokens de chaque skill reviennent, 25 000 au total | La fin d'un long fichier disparaît au milieu d'une longue mission |
| Le catalogue de skills prend 1 % du contexte ; au-delà, des descriptions sont retirées | Trop de skills, et Claude ne sait plus laquelle choisir |
| Une skill préchargée dans un agent y entre en entier | Précharger dix longues skills remplit l'agent avant qu'il commence |

## Décision

**Pas de plafond sur la taille d'une skill. Un plafond sur son fichier d'entrée.**

1. **`SKILL.md` : 500 lignes au plus**, avec les règles qui ne doivent jamais être perdues dans les
   5 000 premiers tokens. Il dit quelle page ouvrir, et quand.
2. **`references/` : sans limite.** Méthode détaillée, exemples travaillés, catalogue de défauts
   par domaine, pièges par outil. C'est là que vit la profondeur.
3. **Chaque page apporte ce que Claude seul rate.** Le contenu vient des échecs observés en
   évaluation, pas d'un cours général sur le test.
4. **La description commence par la demande de l'utilisateur**, avec ses mots, et reste courte.
5. **Un agent peut travailler longtemps.** Il écrit un plan et son avancement dans des fichiers
   (`.qaia/runs/<date>-<sujet>/`), pour reprendre après une coupure ou un résumé.
6. **Un agent ne précharge que la skill centrale de son métier.** Il ouvre les autres au besoin.
7. **Un agent long s'arrête pour demander** avant une action irréversible, une cible non autorisée
   ou une dépense, et rend un résultat partiel plutôt que rien.

**Les commandes sont des skills.** Claude Code a fusionné les deux, et déconseille `commands/` pour
un nouveau plugin. Chaque skill s'appelle donc déjà `/plugin:skill`. Les parcours entiers, comme
une campagne complète, sont des skills que seul l'utilisateur lance (`disable-model-invocation:
true`) et qui confient le travail aux agents. Elles n'encombrent pas le catalogue. Une skill dont un
agent a besoin, comme `release-readiness`, ne porte jamais ce réglage : l'agent ne pourrait plus
l'ouvrir.

## Ce que la décision coûte

Une skill longue consomme plus de tokens et de temps. En juillet, un parcours complet coûtait
2,9 fois un prompt direct sans faire mieux. L'ADR 0012 mesure donc le coût avec le gain.

## Alternatives écartées

- **Tout dans un seul `SKILL.md` géant.** Le texte est perdu au premier résumé.
- **Garder 30 lignes par skill.** La mesure montre un apport faible.

## Ce qui ferait rouvrir

Un changement de ces limites, ou une mesure où la version longue ne bat pas la version courte.

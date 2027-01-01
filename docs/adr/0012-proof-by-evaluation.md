# ADR 0012 — Une skill est prouvée quand elle bat Claude seul

- Statut : **Accepté** (fondateur, 2027-01-01)
- Date : 2027-01-01

## Contexte

Sans scoreur ([ADR 0009](0009-skills-and-agents-only.md)), il faut une autre réponse à « est-ce que
ça marche ? ». Elle existe : `claude plugin eval` lance la même demande avec et sans le plugin.

La première mesure est instructive ([rapport](../../eval/agentic-evals-2027-01-01/REPORT.md)) :
apport net pour `test-strategy` (+0,39) et `api-testing` (+0,28), beaucoup de cas où Claude seul
atteint déjà le maximum, et quelques skills en dessous de lui.

## Décision

**La référence n'est ni une note sur 100 ni l'ancienne version : c'est Claude sans la skill.**

1. **Chaque skill et chaque agent a des cas durs**, écrits avant la mesure : défauts cachés, pièges
   contre les fausses alertes, et au moins un cas tiré d'un vrai projet.
2. **Trois étiquettes publiques**, dans le catalogue :

   | Étiquette | Condition |
   |---|---|
   | **Prouvée** | Gain moyen d'au moins 0,10 sur au moins trois cas |
   | **À revoir** | Perte moyenne d'au moins 0,10 sur au moins trois cas |
   | **À l'essai** | Tout le reste : pas mesurée, moins de trois cas, ou écart dans le bruit |

   Une skill que Claude choisit seul doit en plus s'être déclenchée à chaque passage. Sinon la mesure
   ne dit rien d'elle : on corrige sa description et on relance. Un agent, ou une skill que seul
   l'utilisateur lance, est mesuré en l'appelant par son nom.

3. **Une skill « à l'essai » peut être livrée.** C'est ce qui permet d'avancer vite sur tous les
   domaines. Une skill « à revoir » après deux corrections mesurées est retirée. Une skill qui reste
   « à l'essai » après trois cas durs est retirée ou fusionnée : elle n'apporte rien de visible.
4. **Le coût en tokens est publié à côté du gain.**
5. **Le juge n'est pas l'auteur.** Un second modèle juge, et un humain relit un échantillon. Pour
   `test-review` et `release-readiness`, on mesure aussi la stabilité : même entrée, cinq passages,
   part des verdicts identiques.
6. **Chaque lancement payant reste soumis à l'accord du fondateur**, avec un plafond annoncé.

Le lancement reste manuel. Ce n'est pas une porte de CI : une note de juge LLM varie d'un passage à
l'autre.

## Les limites

- Le seuil de 0,10 vient du bruit observé : sur trois passages, un critère raté une fois pèse
  environ 0,06.
- Les cas et les skills ont été écrits par Claude. Seuls des cas venus de l'extérieur corrigent ce
  biais, et le premier utilisateur réel reste la meilleure preuve (zéro à ce jour).
- Aujourd'hui **aucune skill n'est « prouvée »** selon cette règle : il n'y a qu'un cas par skill.

## Conséquence pour le tableau de bord

Les deux nombres suivis deviennent le nombre de skills prouvées et le nombre d'utilisateurs réels.

## Alternatives écartées

- **Mesurer avant toute livraison.** Plus sûr, mais bloque l'élargissement demandé et coûte
  d'emblée.
- **Ne rien mesurer.** Le produit deviendrait invérifiable, y compris pour nous.

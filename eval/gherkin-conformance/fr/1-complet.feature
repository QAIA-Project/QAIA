# language: fr
Fonctionnalité: Emprunt de livres

  Contexte:
    Étant donné que la bibliothèque possède 2 exemplaires de "Germinal"
    Et que l'abonnée "Léa" n'a aucun retard

  Règle: un abonné emprunte 5 livres au plus

    Exemple: le cinquième livre est prêté
      Sachant que "Léa" a déjà 4 livres
      Lorsqu'elle emprunte "Germinal"
      Alors le prêt est enregistré
      Et il reste 1 exemplaire de "Germinal"

    Scénario: le sixième livre est refusé
      Soit une abonnée qui a déjà 5 livres
      Quand elle emprunte "Germinal"
      Alors le prêt est refusé
      Mais ses 5 prêts en cours restent inchangés

  Règle: le retard bloque les prêts

    Plan du scénario: un retard de <jours> jours
      Étant donné un retard de <jours> jours
      Lorsque l'abonnée demande un prêt
      Donc le prêt est <issue>

      Exemples:
        | jours | issue    |
        | 0     | accepté  |
        | 1     | refusé   |

    Scénario: la relance reprend la liste des retards
      Étant données les relances du jour
      Quand la relance part
      Alors le courriel contient :
        | titre      | retard |
        | "Germinal" | 3      |
      Et le modèle utilisé est :
        """
        Scénario: ce texte est une donnée, pas un scénario
        """

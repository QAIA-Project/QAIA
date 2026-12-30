# language: fr
Fonctionnalité: Compte en ligne

  Scénario: mot de passe faux
    Étant donné un compte actif
    Quand l'utilisateur saisit un mauvais mot de passe
    Alors la connexion est refusée

  Scénario: compte supprimé
    Étant donné un compte actif
    Quand l'utilisateur supprime son compte
    Alors le compte n'est plus listé
    Et un message de confirmation apparaît

  Scénario: panier vidé
    Étant donnés des articles au panier
    Quand l'utilisateur vide le panier
    Alors le panier est vide

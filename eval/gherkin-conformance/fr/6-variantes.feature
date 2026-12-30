# language: fr
Fonctionnalité: Remise

  Scénario: sous le seuil
    Étant donné un client fidèle
    Lorsqu'il commande pour 99 euros
    Alors la remise vaut 0 euro

  Scénario: au seuil
    Étant donné un client fidèle
    Lorsqu'il commande pour 100 euros
    Alors la remise vaut 5 euros

# Un chiffre ou des guillemets suffisent-ils à prouver un résultat attendu ? (#148, #149, 2027-01-01)

`structural_score.py` tient pour concret un `Then` qui porte un chiffre ou un texte entre guillemets. Trois
phrases vides de sens passent donc à 100 : `I like 3 kinds of tea`, `step 2 begins`, `"the thing" happens
nicely`. La quatrième de l'issue, `the message is as expected`, est déjà refusée.

## Règle essayée, et rejetée

N'accepter le chiffre ou les guillemets que si la phrase contient aussi, hors guillemets, un verbe qui
affirme : une liste d'une soixantaine de formes (`is`, `has`, `should`, `see`, `contains`, `est`, `doit`…),
complétée en lisant le corpus étranger.

| Matériau | `Then` lus | refusés par la règle | lecture |
|---|---:|---:|---|
| Corpus étranger, 1 042 fichiers de 15 dépôts (**a servi à régler la liste**) | 7 817 | 42 | surtout des actions mises dans un `Then` : `I press "…"`, `I click "…"` |
| Cahiers de ce dépôt, 112 fichiers (**n'ont pas servi**) | 2 149 | 205, soit 143 phrases | presque toutes légitimes |

Exemples refusés à tort dans la seconde ligne : `the system refuses with "Report already submitted"`,
`the outstanding balance increases by 25.00`, `the API responds 201`, `the report moves to "approved"
state`, `il reste 1 exemplaire de "Germinal"`.

La première ligne seule aurait fait croire à une règle précise : elle était bonne sur le matériau qui
l'avait écrite. Allonger la liste ne change pas le fond, car n'importe quel verbe peut affirmer
(*refuses*, *increases*, *porte*, *inclut*) et l'outil ne connaît pas le sens de la phrase.

**Décision** : aucune règle activée. La limite est écrite, avec ses exemples, dans
`plugins/qaia-score/skills/judge/references/structural-pass.md`, et c'est la relecture de `judge` qui doit
voir ces phrases. `selfcheck_structural_score.py` garde les phrases et cinq contre-exemples.

## Scénarios sans action (#149)

Sur les mêmes 1 042 fichiers : **265 scénarios sur 4 050 (6,5 %), dans 105 fichiers**, ont un résultat
attendu et aucun `When`, `Background` compris. Dans 250 d'entre eux il y a un `Given`, qui porte souvent
l'action ou l'état. C'est donc une note, qui ne coûte aucun point. Dans les cahiers de ce dépôt : 5
scénarios sur 1 589, dans 4 fichiers.

## URL entre guillemets (#203)

Le contrôle des valeurs inventées gardait le guillemet ou la parenthèse qui suit une URL, et ne la
retrouvait donc jamais dans l'exigence. Sur le corpus étranger, 46 lectures distinctes changent ; relues une par
une, elles perdent toutes un signe qui n'appartenait pas à l'URL. Sur 34 couples cahier et exigence de
ce dépôt, aucune note ne change : ils ne citent pas d'URL entre guillemets, le cas est donc gardé par
des exemples écrits exprès, dans les deux sens.

## Effet sur les notes

Toutes corrections comprises, 4 fichiers étrangers changent de note, dans les deux profils : ils étaient
facturés comme copies pour des scénarios sans aucun pas. Aucun ne change de porte. Dans ce dépôt, deux
cahiers changent de note et aucun de porte : `examples/oracle-demo/openapi-oracle.feature` passe de 90 à
100 sous le profil `qaia`, parce que ses identifiants à plusieurs segments sont maintenant lus, et
`eval/portability-2026-08-08/B/mistral.feature` passe de 85 à 80 (62 à 59 sous `qaia`), parce que ses
scénarios vides ne se cachent plus derrière leur `Background`.

Rejouer : récupérer les dépôts aux commits de `eval/gherkin-external-2026-08-09/corpus.json`, puis
`python eval/tools/structural_score.py --batch <dossier>`.

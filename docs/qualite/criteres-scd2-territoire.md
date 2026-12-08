# Critères de qualification de DIM_COMMUNE SCD2

Cette qualification fournit des données de test et des oracles indépendants pour la revue avec Ludovic et Stéphane. Elle s’appuie sur les contrats de la [PR #41](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/41), la recette de la [PR #42](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/42) et le socle proposé dans la [PR #44](https://github.com/Steve-Landry-NONO/feux-de-foret-occitanie/pull/44).

| Critère d’acceptation | Cas à vérifier sur l’implémentation |
| --- | --- |
| Grain et clés | Une ligne par version d’une commune de type COM. Identité métier de version `(code_commune, début_validité)` dans ce périmètre. Clé technique unique et stable pour les faits. Préserver une relation de succession typée si besoin de continuité analytique. |
| Validité et courant | Intervalle `[début, fin)`, fin ouverte pour la version courante. `fin > début` si fin présente, aucun chevauchement par code, au plus une version courante et zéro après disparition. Un intervalle ouvert demeure borné par la preuve de couverture utilisable pour les faits. |
| Révision d’attributs | Clore l’ancienne version et ouvrir la nouvelle à la date d’effet. Tester le libellé et le périmètre, y compris si le code est stable. En l’absence de date d’effet fiable, conserver le constat d’instantané et son statut. |
| Changement de code | Clore l’ancien code, ouvrir le nouveau et tracer la relation. Le fait conserve son code source et se raccorde selon date d’événement et preuve disponible. |
| Fusion ou disparition | Clore les versions disparues, versionner la commune survivante si nécessaire et conserver les relations COM et COMD. Vérifier les cardinalités avant toute sélection de cible. |
| Couverture et ambiguïté | Un fait reçoit la clé de la version valide seulement si le candidat est unique et la couverture prouvée. Préserver les faits sans correspondance ou ambigus pour diagnostic et réconciliation, avec code et date. |
| Correction rétroactive | Rejouer le rattachement des faits affectés avant promotion. Refuser une correction qui laisserait des faits existants sans version valide sans décision explicite et trace. |
| Idempotence | Un rejeu identique conserve clés et effectifs. Un contenu différent pour la même identité de version exige un traitement explicite avec réconciliation. |
| Traçabilité | Conserver source, lot, empreinte, millésime, date d’observation et date d’effet lorsqu’elle est établie. Distinguer une borne synthétique, une date observée d’instantané et une date d’effet attestée. |

## Cas Conques-en-Rouergue

Le COG indique `12076 → 12218` au 4 mars 2024. Le test compare la relation réelle au CSV versionné. Les clés techniques et bornes externes de la [fixture](../../tests/fixtures/territoire_scd2/conques.json) sont synthétiques. Le 3 mars, un fait codé 12076 rejoint le premier intervalle. À partir du 4 mars inclus, un fait codé 12218 rejoint le second. Une observation portant encore le code ancien à cette date relève d’un diagnostic et ne doit pas être réécrite automatiquement.

Huit tests de qualification SCD2 ont réussi localement. Ils couvrent les bornes, le chevauchement, le courant multiple, le trou temporel, la fusion, le changement de libellé, le changement de code, le rejeu et les faits rendus orphelins par une correction historique. Ils n’exécutent ni le DDL ni le chargeur PostgreSQL. Deux instantanés annuels et le sous-ensemble de mouvements ne permettent pas de reconstituer une dimension historique exhaustive. L’application de ces oracles au modèle et la recette de bout en bout restent à faire avec leurs responsables.

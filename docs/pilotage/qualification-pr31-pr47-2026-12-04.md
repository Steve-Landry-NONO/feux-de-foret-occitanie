# PIL-FINAL-01 — Qualification des contrôles #31 et #47

4 décembre 2026. Revue de coordination assistée par ChatGPT ; contributions originales de Chantal CAMARA (PR #31 et #47). Base main `3bf1a7e5cdded0be0d9e97790f753fe5701caafb`.

## Décision de périmètre proposée

Intégrer les contrôleurs en lecture seule, leurs tests et les oracles COG/SCD2 indépendamment des preuves dérivées des exports BDIFF dont les droits de publication restent à confirmer. Les sept fichiers repris sont des blobs Git strictement identiques aux contributions originales ; aucun ZIP, événement individuel, rapport JSON dérivé ni document de qualification BDIFF n'est ajouté. Aucun pipeline concurrent. Les PR originales restent ouvertes, sans modification de leurs branches ; conserver leur historique lors de la réconciliation. La PR de coordination exige une revue indépendante par les contributeurs et une CI verte avant fusion.

## Contrôles effectués

- #31 `d08cff6f54308e2862a04b4591b2b6f6c7b3998a` : CI Ubuntu/Windows 2/2 verte. SHA-256 recalculés sur les contenus GitHub du contrôleur, de son test et de la preuve JSON, conformes aux empreintes publiées. Lecture du contrôleur et des tests synthétiques. Pas de nouvelle exécution des ZIP réels par la coordination.
- #47 `0e198e662ac62a98c4d241de057ab3359a74c9da` : CI Ubuntu/Windows 2/2 verte. SHA-256 recalculés du contrôleur et du rapport JSON, conformes. Les cinq empreintes COG déclarées concordent avec le manifeste intégré dans main ; les deux empreintes BDIFF déclarées concordent avec le manifeste historique. La correction des absences aux raccords annuels attendus est présente et testée dans la suite. Les oracles SCD2 ne constituent pas une recette du DDL réel.
- Le rapport COG reste INCOMPLET : originaux INSEE non vérifiés, validité juridique à date non démontrée. Le contrôle BDIFF ne certifie ni provenance TLS ni exhaustivité. Les droits exacts sur les preuves dérivées restent à confirmer (#5). Aucun nouveau résultat métier validé.

## Réserves et suite

Ne pas fusionner les rapports dérivés avant arbitrage documenté des droits et de l'attribution. Corriger la datation du registre #31 et actualiser la description #47 (23 tests ciblés / 104 complets déclarés, non réexécutés par la coordination). La recette PostgreSQL et les tickets #5, #8, #14, #18, #40 restent ouverts. Le présent lot ne clôt aucune de ces obligations.

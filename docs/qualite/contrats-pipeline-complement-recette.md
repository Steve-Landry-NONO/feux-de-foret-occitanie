# Complément aux contrats qualité — recette du 3 décembre 2026

Ce complément précise les critères de la [proposition du 2 décembre](contrats-pipeline.md), à relire avec Stéphane, Ludovic et Steve. Il décrit les conditions de promotion sur les interfaces existantes (#38, #39, PR #43, #44, #47 et #50).

| Porte | Critère d’acceptation |
| --- | --- |
| MDF, grain métier | Un fait par extraction × département × date de validité × échéance. Conserver séparément l’horodatage de référence de l’archive, l’heure d’extraction et la date civile utilisée. MDF-10 reste une hypothèse métier. |
| MDF, traçabilité source | Une ligne par extraction × numéro de ligne source × échéance. Une même ligne source produit J+1 et J+2 avec le même payload d’origine. Un doublon sur l’une de ces clés est rejeté. |
| Identité et couverture | L’identité d’extraction combine source, année, périmètre et SHA du fichier. Le périmètre identifie filtres, territoires et définition de couverture. Une extraction promue doit avoir une couverture explicitement bornée. Les périmètres se chevauchant doivent être rejetés ou résolus avant sélection de la référence. |
| Promotion | Compter les lignes réelles en staging et dans la cible, comparer les clés, SHA du contenu et conflits. Réconcilier avant de promouvoir dans la même transaction. Une erreur laisse la référence précédente en place. Le journal d’échec peut être écrit après rollback, dans une transaction séparée. |
| Rejeu et intégrité | Le rejeu du même lot conserve clés, journal, effectifs et contenu. Une différence provoque un conflit. Les lignes réconciliées doivent être scellées. Un scénario de corruption injectée nécessite un protocole jetable distinct. |
| Faits et territoire | Pour chaque jointure de faits, vérifier N:1 à la date et au grain annoncés, documenter les anti-jointures, préserver les codes sources et réconcilier les effectifs. Bloquer les révisions d’intervalle qui rendraient invisibles des faits déjà chargés. |
| COG et mouvements | Le graphe peut comporter du 1:N ou du N:1. Résoudre explicitement les types, dates et cibles éligibles avant raccord d’un fait. L’instantané annualisé décrit l’observation, la validité juridique à date exige une preuve propre. Les cinq artefacts doivent satisfaire le mapping adopté par l’entrepôt et être réconciliés avant application du lot. |
| Zéro et inconnu | Un zéro recensé suppose une couverture observée, validée et applicable au jour/territoire. Sans couverture BDIFF, le dénominateur Q2 et la ventilation Q3 par présence de feu restent NULL. Q3 météo peut rester calculable sur la cohorte disponible. |

Le mapping des cinq artefacts expose actuellement un écart entre #50 et les migrations 015–017 de #44. La coordination et les responsables du chargeur et de l’entrepôt doivent fixer le contrat commun puis refaire la recette sur une même version des deux composants.

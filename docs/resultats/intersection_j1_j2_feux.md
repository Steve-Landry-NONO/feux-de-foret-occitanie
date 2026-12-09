# Audit de l'intersection BDIFF × Météo des forêts J+1/J+2

**Statut au 03/12/2026 :** script exécuté en CI sur fixtures synthétiques pour valider la mécanique SQL ; résultats réels non reproduits sur la base de recette partagée.  
**Dépendances :** références BDIFF et MDF sélectionnées, couverture source explicite, migrations 001–017 appliquées.

## Objet

Pour chaque année et département, construire la cohorte des journées départementales ayant au moins un feu BDIFF type F, puis mesurer :

- **E** : journées départementales avec feu ;
- **A** : journées de E disposant d'une prévision J+1 ;
- **B** : journées de E disposant d'une prévision J+2 ;
- **A ∩ B** : journées de E disposant simultanément des deux échéances ;
- **A \ B**, **B \ A** et **E \ (A ∪ B)** : journées hors intersection, avec détail date/département.

Les deux horizons sont rapprochés sur les mêmes clés : année, département, date valide et échéance. Le dénominateur de comparaison est la cohorte commune **A ∩ B**, jamais le minimum des effectifs marginaux.

## Exécution

Après chargement autorisé et promotion des extractions :

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/db/reconcile-j1-j2.sql
```

Le script :
1. refuse l'absence de référence BDIFF ou météo ;
2. refuse les doublons météo au grain année × département × date valide × échéance ;
3. produit les effectifs E, A, B, A∩B, J+1 seul, J+2 seul et aucun horizon ;
4. produit le détail des journées BDIFF hors intersection.

Les vues utilisées sont `dw.v_jour_feu_reference` et `dw.v_prevision_danger_reference`, qui ne lisent que les extractions sélectionnées en référence. Le script ne lit pas les tables staging ni des fichiers arbitraires.

## Limites et statut des chiffres

Le modèle conceptuel V1 repris dans la PR #51 mentionne des valeurs historiques d'intersection 2024/2025 ainsi que des effectifs marginaux, non reproduits ici car leur diffusion reste réservée selon #59. Ces valeurs ne sont **pas considérées comme une preuve de recette dans cette PR** : le rapport source et le CSV de détail liés depuis la V1 n'étaient pas présents dans la branche auditée, et le calcul n'a pas encore été rejoué sur la base partagée avec les migrations finales.

Ne pas recopier ces chiffres dans un KPI ou une datavisualisation avant :
- exécution du script sur les extractions MDF/BDIFF autorisées ;
- archivage du résultat SQL et du détail département-jour ;
- confirmation de la cohorte, du calendrier de publication et de la convention `date` / `Reference_time` ;
- revue collective des résultats.

MDF-10 reste un point de validation métier séparé. La présence d'une ligne de prévision ne suffit pas à confirmer la complétude du produit ou la cohorte métier. Q2 reste non calculable si la couverture BDIFF requise est absente ou partielle. Q3 est contrôlé séparément par `scripts/db/reconcile-q3.sql` et ne doit pas transformer une absence BDIFF en zéro.

## Preuves à archiver après exécution

- SHA des extractions BDIFF et MDF sélectionnées ;
- commit des migrations 001–017 ;
- sortie complète de `reconcile-j1-j2.sql` ;
- export CSV du détail E/A/B/A∩B et des non-raccordés ;
- date d'exécution UTC, version du parseur et version de la règle analytique ;
- décision de revue de Chantal et validation de la cohorte par Stéphane/Steve.

Aucune donnée synthétique ne doit être mélangée aux résultats de cette recette.

Le script est appelé depuis `tests/sql/test_warehouse.sql` dans la transaction de test, avant le ROLLBACK. Les sorties de cette exécution sont synthétiques et ne sont pas conservées comme résultats métier. L'exécution sur les extractions autorisées reste obligatoire.

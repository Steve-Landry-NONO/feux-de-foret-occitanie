# Qualification Q3 — 2024, 2025 et extension 2026

**Sources de preuve :** recette indépendante #42 et reprise MDF #52.  
**Statut :** concordance historique rapportée PASS ; extension 2026 présente en SQL ; validation métier MDF-10 et couverture BDIFF non acquises.

## Comptage des combinaisons

| Période | Années | Territoires | Horizons | Seuils | Clés attendues | État |
|---|---:|---:|---:|---:|---:|---|
| Historique | 2024–2025 | 14 | 2 | 3 | 168 | PASS rapporté par la recette indépendante |
| Extension | 2026 | 14 | 2 | 3 | 84 | Présentes en SQL, sans oracle historique 2026 |
| Total | 2024–2026 | 14 | 2 | 3 | 252 | 252 combinaisons dans la recette MDF |

Les 14 territoires sont les 13 départements d'Occitanie et le total régional Occitanie.

## Preuves indépendantes

- La matrice QUA-FINAL-01 (#42) indique 84/84 clés Q3 concordantes pour 2025. Exemple publié : Occitanie, seuil ≥2, 651 journées de surveillance en J+1 et 613 en J+2 sur 1 547 journées éligibles.
- Le complément de recette MDF lié au référentiel #52 rapporte 168 clés historiques concordantes sur 2024–2025 et 84 combinaisons 2026 présentes en SQL.
- Le test MDF #52 porte sur une base PostgreSQL 16.16 jetable et des références MDF candidates. Il ne contient aucun BDIFF promu : sur les 252 combinaisons, les jours BDIFF couverts valent 0 et les dénominateurs Q2 ainsi que les ventilations Q3 avec/sans feu restent NULL.
- Les trois millésimes MDF produisent 4 823 lignes source et 9 646 faits (deux horizons par ligne), avec zéro insertion au rejeu dans l'essai indépendant.

Ces résultats ne prouvent ni MDF-10, ni une exhaustivité BDIFF, ni l'accord métier sur les KPI. Ils ne remplacent pas la recette conjointe dans une base partagée.

## Reproduction

Après chargement MDF autorisé, promotion des références et exécution de la requête d'observation :

```bash
psql -At -F '|' -v ON_ERROR_STOP=1 \
  -f scripts/recette/qua-final-observations.sql > observations.txt

python scripts/recette/comparer-q3-2024-2026.py \
  observations.txt docs/resultats/references/kpi_scenarios_q2_q3_2024_2025.csv
```

Le CSV historique de 168 lignes est maintenant archivé dans `docs/resultats/references/kpi_scenarios_q2_q3_2024_2025.csv` (blob Git source `53b669018a5ee9c5737a3a53449c602982046b13`, commit source `479e5d91296a5994eaed304678504cdc05fb3a17`) avec son manifeste associé. Le comparateur n'utilise que `jours_eligibles` et `jours_surveillance` pour Q3 ; les colonnes BDIFF/Q2 du CSV historique ne sont pas une preuve Q2 actuelle et ne doivent pas être reprises comme résultat définitif. Le script exige les 168 clés et compteurs concordants, puis 84 clés 2026 présentes avec des compteurs météo valides. Il vérifie également que l'absence de couverture BDIFF n'a pas été transformée en zéro feu.

## Décision de publication

- Q3 météo : concordance technique historique documentée ; extension 2026 présente, à faire relire métier après arbitrage MDF-10.
- Q3 avec/sans feu : NULL tant que la couverture BDIFF n'est pas complète.
- Q2 : aucun KPI définitif tant que les droits, la provenance, la cohorte et la couverture BDIFF nécessaire ne sont pas confirmés.
- Les valeurs 159/208 d'intersection feu/météo restent non reproduites en SQL faute de référence BDIFF autorisée.

Le CSV de référence est conservé comme oracle historique, pas comme table de faits ni comme preuve de couverture BDIFF actuelle. Les compteurs Q3 historiques doivent être comparés aux observations SQL d'une base issue du chargeur #52. Le relevé indépendant #52 rapporte cette concordance ; le fichier de sortie SQL brut de cette exécution n'a pas été archivé dans le dépôt, donc la reproduction par le comparateur est encore à exécuter dès qu'un export SQL complet est disponible.

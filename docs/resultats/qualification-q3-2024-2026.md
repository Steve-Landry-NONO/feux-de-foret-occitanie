# Qualification Q3 — oracle météo MDF 2024–2025 et extension 2026

**État au 8 décembre 2026 :** les 168 clés historiques et leurs deux compteurs ont été réconciliés indépendamment par Maeva et Chantal avec les résultats SQL réels (recette QUA-ACCEL-01, PR #61). L'extension 2026 contient 84 clés SQL supplémentaires sans oracle historique.

## Périmètre de l'oracle

Le CSV `docs/resultats/references/kpi_scenarios_q2_q3_2024_2025.csv` est une projection météo MDF seule, issue de la PR #59 au SHA `678cb97cb930a46623d5398fc394fc5dfd950b5d`. Il comporte exactement six colonnes : `annee,territoire,horizon,seuil,jours_eligibles,jours_surveillance`.

- 168 clés : 2 années × 14 territoires (13 départements et Occitanie) × 2 horizons × 3 seuils.
- 3 094 jours-départements éligibles dans l'intersection commune J+1/J+2.
- Sources : archives Météo-France 2024 et 2025, Licence Ouverte 2.0, attribution à conserver.
- SHA-256 annoncé dans le manifeste : `a25727228b12532c2dbcf7b76b57ebbd8a148b6e94e205a477e2ecb2dfd2eed7`.
- Aucun champ BDIFF, compteur feu, taux de couverture incendie ou proxy de coût n'est publié dans cet oracle.

Le manifeste associé est limité aux deux archives MDF, à leurs identifiants de ressource, tailles, SHA-256, date de collecte, attribution et hypothèse de calcul. Il ne référence plus `jours_feu_et_31.csv` ni de fichier BDIFF.

## Recette et extension

La PR #61 rapporte la concordance indépendante des 168 clés Q3 météo avec les résultats SQL réels. Elle rapporte également les 84 combinaisons 2026 supplémentaires. Il n'existe pas de référence historique 2026 ; ces clés sont contrôlées en présence et cohérence, jamais comparées à un oracle inventé.

Le comparateur `scripts/recette/comparer_q3_2024_2026.py` :
- impose exactement les six colonnes de l'oracle ;
- refuse les clés dupliquées, compteurs invalides et valeurs surveillance supérieures aux jours éligibles ;
- vérifie 168 clés historiques et 84 clés 2026 ;
- exige que les champs liés aux feux restent NULL en l'absence de couverture BDIFF.

Un test négatif ajoute une colonne BDIFF et vérifie le rejet du fichier.

## Réserves

- **MDF-10 reste ouvert :** l'équivalence entre le champ `date` des archives et `Reference_time`, ainsi que la convention de jour civil, restent des hypothèses documentées. La concordance reproduit la convention historique ; elle ne constitue pas une validation opérationnelle.
- **BDIFF reste hors périmètre :** droits, provenance et couverture ne sont pas qualifiés pour les exports et agrégats dérivés. Les blobs réservés ne doivent pas être intégrés à main.
- **Q2 et Q3 avec/sans feu :** aucun KPI définitif ; valeurs NULL hors couverture BDIFF qualifiée.
- Les 84 clés 2026 ne possèdent pas d'oracle historique.

## Reproduction

```bash
psql -At -F '|' -v ON_ERROR_STOP=1 \
  -f scripts/recette/qua-final-observations.sql > observations.txt

python scripts/recette/comparer-q3-2024-2026.py \
  observations.txt docs/resultats/references/kpi_scenarios_q2_q3_2024_2025.csv
```

La recette indépendante #61 rapporte le rapprochement effectif. La commande ci-dessus reste la reproduction technique autonome à partir d'un export SQL sauvegardé.
